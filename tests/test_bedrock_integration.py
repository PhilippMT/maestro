"""
Tests for AWS Bedrock integration.

These tests verify the configuration and client setup.
Actual API calls require AWS credentials and are not included.
"""

import pytest
from ai_researcher.bedrock_config import (
    BEDROCK_MODELS,
    BEDROCK_EU_REGIONS,
    get_all_bedrock_models,
    get_bedrock_models_by_region,
    get_bedrock_model_config,
    get_bedrock_model_region,
    supports_reasoning,
    supports_caching,
    supports_tool_use,
    requires_beta_headers,
    get_reasoning_levels
)


class TestBedrockConfiguration:
    """Test Bedrock model configuration."""
    
    def test_models_defined(self):
        """Test that Bedrock models are properly defined."""
        assert len(BEDROCK_MODELS) > 0, "No Bedrock models defined"
        assert len(BEDROCK_MODELS) >= 51, f"Expected at least 51 models, found {len(BEDROCK_MODELS)}"
    
    def test_eu_regions(self):
        """Test that EU regions are defined."""
        assert len(BEDROCK_EU_REGIONS) == 3, "Expected 3 EU regions"
        assert "eu-central-1" in BEDROCK_EU_REGIONS
        assert "eu-west-1" in BEDROCK_EU_REGIONS
        assert "eu-north-1" in BEDROCK_EU_REGIONS
    
    def test_get_all_models(self):
        """Test getting all Bedrock models."""
        models = get_all_bedrock_models()
        assert len(models) == len(BEDROCK_MODELS)
        assert all(hasattr(m, 'model_id') for m in models)
        assert all(hasattr(m, 'provider') for m in models)
        assert all(hasattr(m, 'region') for m in models)
    
    def test_get_models_by_region(self):
        """Test getting models for specific regions."""
        eu_central_models = get_bedrock_models_by_region("eu-central-1")
        assert len(eu_central_models) > 0, "No models found in eu-central-1"
        
        # All returned models should be in the requested region
        assert all(m.region == "eu-central-1" for m in eu_central_models)
    
    def test_amazon_nova_models(self):
        """Test Amazon Nova models are available."""
        models = get_all_bedrock_models()
        nova_models = [m for m in models if m.provider == "Amazon" and "Nova" in m.name]
        assert len(nova_models) >= 4, f"Expected at least 4 Nova models, found {len(nova_models)}"
        
        # Check for specific models
        model_ids = [m.model_id for m in nova_models]
        assert "amazon.nova-micro-v1:0" in model_ids
        assert "amazon.nova-lite-v1:0" in model_ids
        assert "amazon.nova-pro-v1:0" in model_ids
    
    def test_anthropic_claude_models(self):
        """Test Anthropic Claude models are available."""
        models = get_all_bedrock_models()
        claude_models = [m for m in models if m.provider == "Anthropic"]
        assert len(claude_models) >= 8, f"Expected at least 8 Claude models, found {len(claude_models)}"
        
        # Check for Claude 3.5 Sonnet v2 with reasoning (CRIS model)
        claude_sonnet_v2 = get_bedrock_model_config("eu.anthropic.claude-3-5-sonnet-20241022-v2:0")
        assert claude_sonnet_v2 is not None
        assert claude_sonnet_v2.supports_reasoning is True
        assert claude_sonnet_v2.reasoning_levels == ["low", "medium", "high"]
        assert claude_sonnet_v2.max_tokens == 200000  # 200K context window
    
    def test_meta_llama_models(self):
        """Test Meta Llama models are available."""
        models = get_all_bedrock_models()
        llama_models = [m for m in models if m.provider == "Meta"]
        assert len(llama_models) >= 8, f"Expected at least 8 Llama models, found {len(llama_models)}"
        
        # Check for Llama 3.3
        model_ids = [m.model_id for m in llama_models]
        assert "meta.llama3-3-70b-instruct-v1:0" in model_ids
    
    def test_mistral_models(self):
        """Test Mistral AI models are available."""
        models = get_all_bedrock_models()
        mistral_models = [m for m in models if m.provider == "Mistral AI"]
        assert len(mistral_models) >= 5, f"Expected at least 5 Mistral models, found {len(mistral_models)}"
    
    def test_cohere_models(self):
        """Test Cohere models are available."""
        models = get_all_bedrock_models()
        cohere_models = [m for m in models if m.provider == "Cohere"]
        assert len(cohere_models) >= 4, f"Expected at least 4 Cohere models, found {len(cohere_models)}"
    
    def test_ai21_models(self):
        """Test AI21 Labs models are available."""
        models = get_all_bedrock_models()
        ai21_models = [m for m in models if m.provider == "AI21 Labs"]
        assert len(ai21_models) >= 5, f"Expected at least 5 AI21 models, found {len(ai21_models)}"
    
    def test_qwen_models(self):
        """Test Qwen (Alibaba) models are available."""
        models = get_all_bedrock_models()
        qwen_models = [m for m in models if "Qwen" in m.provider]
        assert len(qwen_models) >= 4, f"Expected at least 4 Qwen models, found {len(qwen_models)}"
        
        # Check for specific models
        model_ids = [m.model_id for m in qwen_models]
        assert "qwen.qwen3-235b-a22b-2507-v1:0" in model_ids
        assert "qwen.qwen3-coder-480b-a35b-v1:0" in model_ids
        
        # Check reasoning support on flagship models
        qwen3_235b = get_bedrock_model_config("qwen.qwen3-235b-a22b-2507-v1:0")
        assert qwen3_235b is not None
        assert qwen3_235b.supports_reasoning is True
        assert qwen3_235b.reasoning_levels == ["low", "medium", "high"]
        assert qwen3_235b.max_tokens == 262144  # 256K context window
    
    def test_deepseek_models(self):
        """Test DeepSeek models are available."""
        models = get_all_bedrock_models()
        deepseek_models = [m for m in models if m.provider == "DeepSeek"]
        assert len(deepseek_models) >= 2, f"Expected at least 2 DeepSeek models, found {len(deepseek_models)}"
        
        # Check for specific models
        model_ids = [m.model_id for m in deepseek_models]
        assert "deepseek.deepseek-r1-v1:0" in model_ids
        assert "deepseek.deepseek-v3-1-v1:0" in model_ids
        
        # Check chain-of-thought reasoning support
        deepseek_r1 = get_bedrock_model_config("deepseek.deepseek-r1-v1:0")
        assert deepseek_r1 is not None
        assert deepseek_r1.supports_reasoning is True
        assert deepseek_r1.max_tokens == 163840  # Large context
        
        deepseek_v3 = get_bedrock_model_config("deepseek.deepseek-v3-1-v1:0")
        assert deepseek_v3 is not None
        assert deepseek_v3.supports_reasoning is True
        assert deepseek_v3.max_tokens == 128000  # Large context


class TestBedrockModelFeatures:
    """Test Bedrock model feature detection."""
    
    def test_get_model_config(self):
        """Test retrieving specific model configuration."""
        config = get_bedrock_model_config("eu.anthropic.claude-3-5-sonnet-20241022-v2:0")
        assert config is not None
        assert config.model_id == "eu.anthropic.claude-3-5-sonnet-20241022-v2:0"
        assert config.provider == "Anthropic"
        assert config.region == "eu-central-1"
    
    def test_get_model_region(self):
        """Test getting model region."""
        region = get_bedrock_model_region("eu.anthropic.claude-3-5-sonnet-20241022-v2:0")
        assert region == "eu-central-1"
        
        # Test unknown model
        region = get_bedrock_model_region("unknown-model")
        assert region is None
    
    def test_supports_reasoning(self):
        """Test reasoning support detection."""
        # Claude 3.5 Sonnet v2 CRIS supports reasoning
        assert supports_reasoning("eu.anthropic.claude-3-5-sonnet-20241022-v2:0") is True
        
        # Regular Claude 3.5 Sonnet CRIS does not
        assert supports_reasoning("eu.anthropic.claude-3-5-sonnet-20240620-v1:0") is False
        
        # Nova Micro does not
        assert supports_reasoning("amazon.nova-micro-v1:0") is False
        
        # Qwen3 235B supports reasoning
        assert supports_reasoning("qwen.qwen3-235b-a22b-2507-v1:0") is True
        
        # DeepSeek R1 supports reasoning
        assert supports_reasoning("deepseek.deepseek-r1-v1:0") is True
        
        # DeepSeek V3.1 supports reasoning
        assert supports_reasoning("deepseek.deepseek-v3-1-v1:0") is True
    
    def test_supports_caching(self):
        """Test caching support detection."""
        # Claude 3.5 models CRIS support caching
        assert supports_caching("eu.anthropic.claude-3-5-sonnet-20241022-v2:0") is True
        assert supports_caching("eu.anthropic.claude-3-5-haiku-20241022-v1:0") is True
        
        # Claude 3 models CRIS support caching
        assert supports_caching("eu.anthropic.claude-3-opus-20240229-v1:0") is True
        
        # Amazon Nova does not support caching
        assert supports_caching("amazon.nova-micro-v1:0") is False
    
    def test_supports_tool_use(self):
        """Test tool use support detection."""
        # Claude 3.5 CRIS supports tools
        assert supports_tool_use("eu.anthropic.claude-3-5-sonnet-20241022-v2:0") is True
        
        # Nova Micro supports tools
        assert supports_tool_use("amazon.nova-micro-v1:0") is True
        
        # Llama 3.3 supports tools
        assert supports_tool_use("meta.llama3-3-70b-instruct-v1:0") is True
        
        # Llama 2 does not support tools
        assert supports_tool_use("meta.llama2-70b-chat-v1") is False
    
    def test_requires_beta_headers(self):
        """Test beta headers requirement detection."""
        # Claude 3.5 Sonnet v2 CRIS requires beta headers for interleaved thinking
        assert requires_beta_headers("eu.anthropic.claude-3-5-sonnet-20241022-v2:0") is True
        
        # Other models do not
        assert requires_beta_headers("eu.anthropic.claude-3-5-haiku-20241022-v1:0") is False
        assert requires_beta_headers("amazon.nova-micro-v1:0") is False
    
    def test_get_reasoning_levels(self):
        """Test getting reasoning levels."""
        # Claude 3.5 Sonnet v2 CRIS has reasoning levels
        levels = get_reasoning_levels("eu.anthropic.claude-3-5-sonnet-20241022-v2:0")
        assert levels == ["low", "medium", "high"]
        
        # Other models return None
        levels = get_reasoning_levels("amazon.nova-micro-v1:0")
        assert levels is None


class TestBedrockClient:
    """Test BedrockClient initialization (without AWS credentials)."""
    
    def test_import_bedrock_client(self):
        """Test that BedrockClient can be imported."""
        from ai_researcher.bedrock_client import BedrockClient
        assert BedrockClient is not None
    
    def test_bedrock_client_init(self):
        """Test BedrockClient initialization with mock config."""
        from ai_researcher.bedrock_client import BedrockClient
        
        # Should not raise an error even without credentials
        # (actual AWS calls would fail, but initialization should work)
        client = BedrockClient(
            aws_profile_name="test-profile",
            region_name="eu-central-1"
        )
        
        assert client.aws_profile_name == "test-profile"
        assert client.region_name == "eu-central-1"
        assert client._clients == {}


class TestBedrockIntegration:
    """Test Bedrock integration with MAESTRO components."""
    
    def test_config_provider_config(self):
        """Test that Bedrock is in PROVIDER_CONFIG."""
        from ai_researcher import config
        
        assert "bedrock" in config.PROVIDER_CONFIG
        bedrock_config = config.PROVIDER_CONFIG["bedrock"]
        
        # Check default model assignments
        assert "fast_model" in bedrock_config
        assert "mid_model" in bedrock_config
        assert "intelligent_model" in bedrock_config
        assert "verifier_model" in bedrock_config
        
        # Check that default models are Claude/Nova
        assert bedrock_config["fast_model"] == "amazon.nova-micro-v1:0"
        assert "claude" in bedrock_config["intelligent_model"].lower()
    
    def test_schema_advanced_model_config(self):
        """Test that schema supports Bedrock fields."""
        from api.schemas import AdvancedModelConfig
        
        # Create config with Bedrock fields
        config = AdvancedModelConfig(
            provider="bedrock",
            model_name="anthropic.claude-3-5-sonnet-20241022-v2:0",
            thinking_level="medium",
            aws_profile_name="bedrock-profile",
            aws_region="eu-central-1"
        )
        
        assert config.provider == "bedrock"
        assert config.aws_profile_name == "bedrock-profile"
        assert config.aws_region == "eu-central-1"
        assert config.thinking_level == "medium"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
