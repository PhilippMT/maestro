"""
AWS Bedrock client wrapper for integration with ModelDispatcher.

Handles:
- AWS credentials chain (environment, profile, STS, pod identity)
- Region-specific client management
- Converse API integration
- Model-specific configurations (reasoning, caching, tools)
"""

import boto3
import json
import logging
from typing import Dict, List, Optional, Any, AsyncIterator
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
import asyncio
from concurrent.futures import ThreadPoolExecutor

from .bedrock_config import (
    get_bedrock_model_region,
    get_bedrock_model_config,
    supports_reasoning,
    supports_caching,
    supports_tool_use,
    requires_beta_headers,
    get_reasoning_levels
)

logger = logging.getLogger(__name__)


class BedrockClient:
    """
    Wrapper for AWS Bedrock Runtime client.
    Manages credentials, regions, and model-specific configurations.
    """
    
    def __init__(
        self,
        aws_profile_name: Optional[str] = None,
        aws_access_key_id: Optional[str] = None,
        aws_secret_access_key: Optional[str] = None,
        aws_session_token: Optional[str] = None,
        region_name: Optional[str] = None,
        timeout: int = 300
    ):
        """
        Initialize Bedrock client with AWS credentials.
        
        Uses the AWS SDK credentials chain:
        1. Explicit credentials passed to this constructor
        2. Environment variables (AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY)
        3. AWS profile from ~/.aws/credentials
        4. IAM role (EC2, ECS, Lambda)
        5. STS assume role with web identity (EKS pod identity)
        
        Args:
            aws_profile_name: AWS profile name from ~/.aws/credentials
            aws_access_key_id: AWS access key ID
            aws_secret_access_key: AWS secret access key
            aws_session_token: AWS session token for temporary credentials
            region_name: Default AWS region (can be overridden per model)
            timeout: Request timeout in seconds
        """
        self.aws_profile_name = aws_profile_name
        self.region_name = region_name or 'eu-central-1'
        self.timeout = timeout
        
        # Store credentials
        self.credentials = {}
        if aws_access_key_id:
            self.credentials['aws_access_key_id'] = aws_access_key_id
        if aws_secret_access_key:
            self.credentials['aws_secret_access_key'] = aws_secret_access_key
        if aws_session_token:
            self.credentials['aws_session_token'] = aws_session_token
        
        # Cache of region-specific clients
        self._clients: Dict[str, Any] = {}
        
        # Thread pool for running sync boto3 calls
        self._executor = ThreadPoolExecutor(max_workers=10)
        
        logger.info(f"BedrockClient initialized with profile={aws_profile_name}, default_region={self.region_name}")
    
    def _get_session(self) -> boto3.Session:
        """Get boto3 session with configured credentials."""
        session_kwargs = {}
        
        if self.aws_profile_name:
            session_kwargs['profile_name'] = self.aws_profile_name
        
        # If explicit credentials provided, use them
        if self.credentials:
            session_kwargs.update(self.credentials)
        
        return boto3.Session(**session_kwargs)
    
    def _get_client(self, region: str):
        """Get or create a bedrock-runtime client for a specific region."""
        if region not in self._clients:
            session = self._get_session()
            
            # Configure client with timeout
            config = Config(
                read_timeout=self.timeout,
                connect_timeout=30,
                retries={'max_attempts': 3, 'mode': 'adaptive'}
            )
            
            try:
                self._clients[region] = session.client(
                    'bedrock-runtime',
                    region_name=region,
                    config=config
                )
                logger.info(f"Created Bedrock client for region: {region}")
            except Exception as e:
                logger.error(f"Failed to create Bedrock client for region {region}: {e}")
                raise
        
        return self._clients[region]
    
    def _convert_messages_to_bedrock_format(
        self,
        messages: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Convert OpenAI-style messages to Bedrock Converse API format.
        
        OpenAI format:
        [{"role": "user", "content": "Hello"}]
        
        Bedrock format:
        [{"role": "user", "content": [{"text": "Hello"}]}]
        """
        bedrock_messages = []
        
        for msg in messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            
            # Skip system messages - they're handled separately in Bedrock
            if role == 'system':
                continue
            
            # Convert assistant to assistant role
            if role == 'assistant':
                bedrock_role = 'assistant'
            else:
                bedrock_role = 'user'
            
            # Convert content to Bedrock format
            if isinstance(content, str):
                bedrock_content = [{"text": content}]
            elif isinstance(content, list):
                # Already in structured format
                bedrock_content = content
            else:
                bedrock_content = [{"text": str(content)}]
            
            bedrock_messages.append({
                "role": bedrock_role,
                "content": bedrock_content
            })
        
        return bedrock_messages
    
    def _extract_system_message(self, messages: List[Dict[str, Any]]) -> Optional[str]:
        """Extract system message from messages list."""
        for msg in messages:
            if msg.get('role') == 'system':
                content = msg.get('content', '')
                if isinstance(content, str):
                    return content
                elif isinstance(content, list) and len(content) > 0:
                    # Extract text from structured content
                    return content[0].get('text', '')
        return None
    
    def _convert_tools_to_bedrock_format(
        self,
        tools: Optional[List[Dict[str, Any]]]
    ) -> Optional[List[Dict[str, Any]]]:
        """
        Convert OpenAI-style tools to Bedrock tool format.
        
        OpenAI format:
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get weather",
                "parameters": {...}
            }
        }
        
        Bedrock format:
        {
            "toolSpec": {
                "name": "get_weather",
                "description": "Get weather",
                "inputSchema": {"json": {...}}
            }
        }
        """
        if not tools:
            return None
        
        bedrock_tools = []
        for tool in tools:
            if tool.get('type') == 'function':
                func = tool.get('function', {})
                bedrock_tools.append({
                    "toolSpec": {
                        "name": func.get('name', ''),
                        "description": func.get('description', ''),
                        "inputSchema": {
                            "json": func.get('parameters', {})
                        }
                    }
                })
        
        return bedrock_tools if bedrock_tools else None
    
    def _build_inference_config(
        self,
        model_id: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        thinking_level: Optional[str] = None
    ) -> Dict[str, Any]:
        """Build inference configuration for the model."""
        model_config = get_bedrock_model_config(model_id)
        
        inference_config = {}
        
        # Set max tokens
        if max_tokens:
            inference_config['maxTokens'] = max_tokens
        elif model_config:
            inference_config['maxTokens'] = model_config.max_tokens
        else:
            inference_config['maxTokens'] = 4096
        
        # Set temperature
        if temperature is not None:
            inference_config['temperature'] = temperature
        elif model_config:
            inference_config['temperature'] = model_config.default_temperature
        
        # Set top_p if provided
        if top_p is not None:
            inference_config['topP'] = top_p
        
        return inference_config
    
    def _build_additional_model_fields(
        self,
        model_id: str,
        thinking_level: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """Build additional model-specific request fields."""
        additional_fields = {}
        
        # Add extended thinking/reasoning for models that support it
        if supports_reasoning(model_id) and thinking_level:
            # Get model config to determine appropriate token budgets
            model_config = get_bedrock_model_config(model_id)
            
            # Map thinking levels to token budgets based on model type
            if model_config and 'deepseek' in model_id.lower():
                # DeepSeek models have very large context windows
                thinking_budget_map = {
                    'low': 10000,
                    'medium': 32000,
                    'high': 64000
                }
            elif model_config and 'qwen' in model_id.lower():
                # Qwen models have large context windows
                thinking_budget_map = {
                    'low': 5000,
                    'medium': 16000,
                    'high': 32000
                }
            else:
                # Claude and other models - default budgets
                thinking_budget_map = {
                    'low': 1000,
                    'medium': 5000,
                    'high': 10000
                }
            
            budget = thinking_budget_map.get(thinking_level, thinking_budget_map['medium'])
            additional_fields['thinking'] = {
                'type': 'enabled',
                'budget': budget
            }
            
            logger.info(f"Enabled extended thinking for {model_id} with budget {budget}")
        
        return additional_fields if additional_fields else None
    
    def _build_additional_model_fields_with_caching(
        self,
        model_id: str,
        messages: List[Dict[str, Any]],
        system_prompts: Optional[List[Dict[str, Any]]] = None
    ) -> Optional[Dict[str, Any]]:
        """Build additional fields including prompt caching for supported models."""
        if not supports_caching(model_id):
            return None
        
        additional_fields = {}
        
        # Add prompt caching for system prompts and long contexts
        # Cache the system prompt if it's long enough (minimum 2048 tokens for Claude)
        if system_prompts and len(system_prompts) > 0:
            # Add cache_control to system prompt
            cached_system = []
            for i, prompt in enumerate(system_prompts):
                if i == len(system_prompts) - 1:  # Last system prompt
                    # Add cache control
                    prompt_copy = prompt.copy()
                    prompt_copy['cache_control'] = {'type': 'ephemeral'}
                    cached_system.append(prompt_copy)
                else:
                    cached_system.append(prompt)
            
            additional_fields['system'] = cached_system
            logger.info(f"Enabled prompt caching for {model_id}")
        
        return additional_fields if additional_fields else None
    
    async def converse(
        self,
        model_id: str,
        messages: List[Dict[str, Any]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_choice: Optional[Any] = None,
        thinking_level: Optional[str] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Call Bedrock Converse API.
        
        Args:
            model_id: Bedrock model ID
            messages: List of messages in OpenAI format
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            tools: List of tools/functions in OpenAI format
            tool_choice: Tool choice configuration
            thinking_level: Reasoning level (low/medium/high) for models that support it
            stream: Whether to stream the response
        
        Returns:
            Response from Bedrock API
        """
        # Get region for this model
        region = get_bedrock_model_region(model_id)
        if not region:
            raise ValueError(f"Unknown model: {model_id}")
        
        # Get client for this region
        client = self._get_client(region)
        
        # Convert messages to Bedrock format
        system_message = self._extract_system_message(messages)
        bedrock_messages = self._convert_messages_to_bedrock_format(messages)
        
        # Build request parameters
        request_params = {
            'modelId': model_id,
            'messages': bedrock_messages
        }
        
        # Add system message if present
        if system_message:
            request_params['system'] = [{"text": system_message}]
        
        # Add inference configuration
        inference_config = self._build_inference_config(
            model_id, max_tokens, temperature, top_p, thinking_level
        )
        request_params['inferenceConfig'] = inference_config
        
        # Convert and add tools if provided
        if tools and supports_tool_use(model_id):
            bedrock_tools = self._convert_tools_to_bedrock_format(tools)
            if bedrock_tools:
                request_params['toolConfig'] = {'tools': bedrock_tools}
        
        # Add additional model-specific fields
        additional_fields = self._build_additional_model_fields(model_id, thinking_level)
        if additional_fields:
            request_params['additionalModelRequestFields'] = additional_fields
        
        # Add beta headers if required (for interleaved thinking)
        if requires_beta_headers(model_id):
            # Note: Beta headers are typically handled at HTTP level
            # For boto3, this might require custom request handling
            logger.info(f"Model {model_id} requires beta headers for advanced features")
        
        try:
            if stream:
                # Use converse_stream for streaming
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    self._executor,
                    lambda: client.converse_stream(**request_params)
                )
            else:
                # Use converse for non-streaming
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    self._executor,
                    lambda: client.converse(**request_params)
                )
            
            return response
            
        except (BotoCoreError, ClientError) as e:
            logger.error(f"Bedrock API error: {e}")
            raise
    
    async def converse_stream(
        self,
        model_id: str,
        messages: List[Dict[str, Any]],
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        thinking_level: Optional[str] = None
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        Stream response from Bedrock Converse API.
        
        Yields chunks of the response as they arrive.
        """
        # Get region for this model
        region = get_bedrock_model_region(model_id)
        if not region:
            raise ValueError(f"Unknown model: {model_id}")
        
        # Get client for this region
        client = self._get_client(region)
        
        # Convert messages to Bedrock format
        system_message = self._extract_system_message(messages)
        bedrock_messages = self._convert_messages_to_bedrock_format(messages)
        
        # Build request parameters
        request_params = {
            'modelId': model_id,
            'messages': bedrock_messages
        }
        
        # Add system message if present
        if system_message:
            request_params['system'] = [{"text": system_message}]
        
        # Add inference configuration
        inference_config = self._build_inference_config(
            model_id, max_tokens, temperature, top_p, thinking_level
        )
        request_params['inferenceConfig'] = inference_config
        
        # Convert and add tools if provided
        if tools and supports_tool_use(model_id):
            bedrock_tools = self._convert_tools_to_bedrock_format(tools)
            if bedrock_tools:
                request_params['toolConfig'] = {'tools': bedrock_tools}
        
        # Add additional model-specific fields
        additional_fields = self._build_additional_model_fields(model_id, thinking_level)
        if additional_fields:
            request_params['additionalModelRequestFields'] = additional_fields
        
        try:
            # Call converse_stream in thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                self._executor,
                lambda: client.converse_stream(**request_params)
            )
            
            # Process event stream
            event_stream = response.get('stream')
            if event_stream:
                for event in event_stream:
                    yield event
        
        except (BotoCoreError, ClientError) as e:
            logger.error(f"Bedrock streaming error: {e}")
            raise
    
    def close(self):
        """Clean up resources."""
        self._executor.shutdown(wait=False)
        logger.info("BedrockClient closed")
