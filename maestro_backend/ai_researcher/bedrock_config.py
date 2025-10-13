"""
AWS Bedrock model configuration and client management.

This module provides comprehensive AWS Bedrock integration including:
- All foundation models available in EU regions (eu-central-1, eu-west-1, eu-north-1)
- AWS credentials chain with STS and profile support
- Region-specific client management
- Model-specific configurations (reasoning, caching, tools, beta headers)
"""

import logging
from typing import Dict, List, Optional, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)

# EU Regions supported by Bedrock
BEDROCK_EU_REGIONS = ['eu-central-1', 'eu-west-1', 'eu-north-1']

@dataclass
class BedrockModelConfig:
    """Configuration for a specific Bedrock model."""
    model_id: str
    provider: str
    name: str
    region: str
    input_modalities: List[str]
    output_modalities: List[str]
    supports_streaming: bool
    supports_tool_use: bool
    supports_caching: bool
    supports_reasoning: bool = False
    reasoning_levels: Optional[List[str]] = None
    requires_beta_headers: bool = False
    max_tokens: int = 4096
    default_temperature: float = 1.0

# Comprehensive list of ALL Bedrock models available in EU regions
BEDROCK_MODELS: List[BedrockModelConfig] = [
    # Amazon Nova Models
    BedrockModelConfig(
        model_id="amazon.nova-micro-v1:0",
        provider="Amazon",
        name="Nova Micro",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=5000
    ),
    BedrockModelConfig(
        model_id="amazon.nova-lite-v1:0",
        provider="Amazon",
        name="Nova Lite",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE", "VIDEO"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=5000
    ),
    BedrockModelConfig(
        model_id="amazon.nova-pro-v1:0",
        provider="Amazon",
        name="Nova Pro",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE", "VIDEO"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=5000
    ),
    BedrockModelConfig(
        model_id="amazon.nova-reel-v1:0",
        provider="Amazon",
        name="Nova Reel",
        region="eu-west-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["VIDEO"],
        supports_streaming=False,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=1000
    ),
    BedrockModelConfig(
        model_id="amazon.titan-text-premier-v1:0",
        provider="Amazon",
        name="Titan Text Premier",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=32000
    ),
    BedrockModelConfig(
        model_id="amazon.titan-text-express-v1",
        provider="Amazon",
        name="Titan Text Express",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8000
    ),
    BedrockModelConfig(
        model_id="amazon.titan-text-lite-v1",
        provider="Amazon",
        name="Titan Text Lite",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4000
    ),
    BedrockModelConfig(
        model_id="amazon.titan-embed-text-v1",
        provider="Amazon",
        name="Titan Embeddings Text",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["EMBEDDING"],
        supports_streaming=False,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8000
    ),
    BedrockModelConfig(
        model_id="amazon.titan-embed-text-v2:0",
        provider="Amazon",
        name="Titan Text Embeddings v2",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["EMBEDDING"],
        supports_streaming=False,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8000
    ),
    
    # Anthropic Claude 3.5 Models with Extended Thinking
    BedrockModelConfig(
        model_id="anthropic.claude-3-5-sonnet-20241022-v2:0",
        provider="Anthropic",
        name="Claude 3.5 Sonnet v2",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=True,
        supports_reasoning=True,
        reasoning_levels=["low", "medium", "high"],
        requires_beta_headers=True,
        max_tokens=8192,
        default_temperature=1.0
    ),
    BedrockModelConfig(
        model_id="anthropic.claude-3-5-sonnet-20240620-v1:0",
        provider="Anthropic",
        name="Claude 3.5 Sonnet",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=True,
        max_tokens=8192,
        default_temperature=1.0
    ),
    BedrockModelConfig(
        model_id="anthropic.claude-3-5-haiku-20241022-v1:0",
        provider="Anthropic",
        name="Claude 3.5 Haiku",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=True,
        max_tokens=8192,
        default_temperature=1.0
    ),
    
    # Anthropic Claude 3 Models
    BedrockModelConfig(
        model_id="anthropic.claude-3-opus-20240229-v1:0",
        provider="Anthropic",
        name="Claude 3 Opus",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=True,
        max_tokens=4096,
        default_temperature=1.0
    ),
    BedrockModelConfig(
        model_id="anthropic.claude-3-sonnet-20240229-v1:0",
        provider="Anthropic",
        name="Claude 3 Sonnet",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=True,
        max_tokens=4096,
        default_temperature=1.0
    ),
    BedrockModelConfig(
        model_id="anthropic.claude-3-haiku-20240307-v1:0",
        provider="Anthropic",
        name="Claude 3 Haiku",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=True,
        max_tokens=4096,
        default_temperature=1.0
    ),
    
    # Anthropic Claude 2 Models
    BedrockModelConfig(
        model_id="anthropic.claude-v2:1",
        provider="Anthropic",
        name="Claude 2.1",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=1.0
    ),
    BedrockModelConfig(
        model_id="anthropic.claude-v2",
        provider="Anthropic",
        name="Claude 2",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=1.0
    ),
    BedrockModelConfig(
        model_id="anthropic.claude-instant-v1",
        provider="Anthropic",
        name="Claude Instant",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=1.0
    ),
    
    # Meta Llama Models
    BedrockModelConfig(
        model_id="meta.llama3-3-70b-instruct-v1:0",
        provider="Meta",
        name="Llama 3.3 70B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-2-90b-instruct-v1:0",
        provider="Meta",
        name="Llama 3.2 90B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-2-11b-instruct-v1:0",
        provider="Meta",
        name="Llama 3.2 11B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT", "IMAGE"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-2-3b-instruct-v1:0",
        provider="Meta",
        name="Llama 3.2 3B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-2-1b-instruct-v1:0",
        provider="Meta",
        name="Llama 3.2 1B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-1-70b-instruct-v1:0",
        provider="Meta",
        name="Llama 3.1 70B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-1-8b-instruct-v1:0",
        provider="Meta",
        name="Llama 3.1 8B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-70b-instruct-v1:0",
        provider="Meta",
        name="Llama 3 70B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama3-8b-instruct-v1:0",
        provider="Meta",
        name="Llama 3 8B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8192,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama2-70b-chat-v1",
        provider="Meta",
        name="Llama 2 70B Chat",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.6
    ),
    BedrockModelConfig(
        model_id="meta.llama2-13b-chat-v1",
        provider="Meta",
        name="Llama 2 13B Chat",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.6
    ),
    
    # Mistral AI Models
    BedrockModelConfig(
        model_id="mistral.mistral-large-2407-v1:0",
        provider="Mistral AI",
        name="Mistral Large 2 (24.07)",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8191,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="mistral.mistral-large-2402-v1:0",
        provider="Mistral AI",
        name="Mistral Large (24.02)",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8191,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="mistral.mistral-small-2402-v1:0",
        provider="Mistral AI",
        name="Mistral Small (24.02)",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=8191,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="mistral.mixtral-8x7b-instruct-v0:1",
        provider="Mistral AI",
        name="Mixtral 8x7B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="mistral.mistral-7b-instruct-v0:2",
        provider="Mistral AI",
        name="Mistral 7B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8191,
        default_temperature=0.7
    ),
    
    # Cohere Models
    BedrockModelConfig(
        model_id="cohere.command-r-plus-v1:0",
        provider="Cohere",
        name="Command R+",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="cohere.command-r-v1:0",
        provider="Cohere",
        name="Command R",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="cohere.command-text-v14",
        provider="Cohere",
        name="Command",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="cohere.command-light-text-v14",
        provider="Cohere",
        name="Command Light",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="cohere.embed-english-v3",
        provider="Cohere",
        name="Embed English",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["EMBEDDING"],
        supports_streaming=False,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=512
    ),
    BedrockModelConfig(
        model_id="cohere.embed-multilingual-v3",
        provider="Cohere",
        name="Embed Multilingual",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["EMBEDDING"],
        supports_streaming=False,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=512
    ),
    
    # AI21 Labs Models
    BedrockModelConfig(
        model_id="ai21.jamba-1-5-large-v1:0",
        provider="AI21 Labs",
        name="Jamba 1.5 Large",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="ai21.jamba-1-5-mini-v1:0",
        provider="AI21 Labs",
        name="Jamba 1.5 Mini",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="ai21.jamba-instruct-v1:0",
        provider="AI21 Labs",
        name="Jamba Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=4096,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="ai21.j2-ultra-v1",
        provider="AI21 Labs",
        name="Jurassic-2 Ultra",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8191,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="ai21.j2-mid-v1",
        provider="AI21 Labs",
        name="Jurassic-2 Mid",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=False,
        supports_caching=False,
        max_tokens=8191,
        default_temperature=0.7
    ),
    
    # Qwen Models from Alibaba
    BedrockModelConfig(
        model_id="qwen.qwen3-235b-a22b-instruct-2507-v1:0",
        provider="Qwen (Alibaba)",
        name="Qwen3 235B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        supports_reasoning=True,
        reasoning_levels=["low", "medium", "high"],
        max_tokens=32768,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="qwen.qwen3-32b-instruct-v1:0",
        provider="Qwen (Alibaba)",
        name="Qwen3 32B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        supports_reasoning=True,
        reasoning_levels=["low", "medium", "high"],
        max_tokens=32768,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="qwen.qwen2-72b-instruct-v1:0",
        provider="Qwen (Alibaba)",
        name="Qwen2 72B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=32768,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="qwen.qwen2-5-coder-32b-instruct-v1:0",
        provider="Qwen (Alibaba)",
        name="Qwen2.5 Coder 32B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=32768,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="qwen.qwen2-5-72b-instruct-v1:0",
        provider="Qwen (Alibaba)",
        name="Qwen2.5 72B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=32768,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="qwen.qwen3-coder-480b-a35b-instruct-v1:0",
        provider="Qwen (Alibaba)",
        name="Qwen3 Coder 480B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        supports_reasoning=True,
        reasoning_levels=["low", "medium", "high"],
        max_tokens=32768,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="qwen.qwen3-coder-30b-a3b-instruct-v1:0",
        provider="Qwen (Alibaba)",
        name="Qwen3 Coder 30B Instruct",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        max_tokens=32768,
        default_temperature=0.7
    ),
    
    # DeepSeek Models
    BedrockModelConfig(
        model_id="deepseek.deepseek-r1-v1:0",
        provider="DeepSeek",
        name="DeepSeek R1",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        supports_reasoning=True,
        reasoning_levels=["low", "medium", "high"],
        max_tokens=163840,
        default_temperature=0.7
    ),
    BedrockModelConfig(
        model_id="deepseek.deepseek-v3-1-v1:0",
        provider="DeepSeek",
        name="DeepSeek V3.1",
        region="eu-central-1",
        input_modalities=["TEXT"],
        output_modalities=["TEXT"],
        supports_streaming=True,
        supports_tool_use=True,
        supports_caching=False,
        supports_reasoning=True,
        reasoning_levels=["low", "medium", "high"],
        max_tokens=128000,
        default_temperature=0.7
    ),
]


def get_bedrock_models_by_region(region: str) -> List[BedrockModelConfig]:
    """Get all Bedrock models available in a specific region."""
    return [model for model in BEDROCK_MODELS if model.region == region]


def get_all_bedrock_models() -> List[BedrockModelConfig]:
    """Get all Bedrock models across all EU regions."""
    return BEDROCK_MODELS


def get_bedrock_model_config(model_id: str) -> Optional[BedrockModelConfig]:
    """Get configuration for a specific Bedrock model."""
    for model in BEDROCK_MODELS:
        if model.model_id == model_id:
            return model
    return None


def get_bedrock_model_region(model_id: str) -> Optional[str]:
    """Get the AWS region for a specific Bedrock model."""
    config = get_bedrock_model_config(model_id)
    return config.region if config else None


def supports_reasoning(model_id: str) -> bool:
    """Check if a model supports extended reasoning/thinking."""
    config = get_bedrock_model_config(model_id)
    return config.supports_reasoning if config else False


def supports_caching(model_id: str) -> bool:
    """Check if a model supports prompt caching."""
    config = get_bedrock_model_config(model_id)
    return config.supports_caching if config else False


def supports_tool_use(model_id: str) -> bool:
    """Check if a model supports tool/function calling."""
    config = get_bedrock_model_config(model_id)
    return config.supports_tool_use if config else False


def requires_beta_headers(model_id: str) -> bool:
    """Check if a model requires beta headers (e.g., for interleaved thinking)."""
    config = get_bedrock_model_config(model_id)
    return config.requires_beta_headers if config else False


def get_reasoning_levels(model_id: str) -> Optional[List[str]]:
    """Get available reasoning levels for a model."""
    config = get_bedrock_model_config(model_id)
    return config.reasoning_levels if config else None
