# AWS Bedrock Configuration

AWS Bedrock provides access to foundation models from Amazon, Anthropic, AI21 Labs, Cohere, Meta, and Mistral AI in EU regions.

## Overview

MAESTRO supports all AWS Bedrock foundation models available in EU regions:
- **eu-central-1** (Frankfurt)
- **eu-west-1** (Ireland)
- **eu-north-1** (Stockholm)

Models are automatically configured for their respective regions, with support for:
- **Extended Reasoning/Thinking** (Claude 3.5 Sonnet v2)
- **Prompt Caching** (Claude 3+ models)
- **Tool/Function Calling** (Most models)
- **Cross-Region Inference** (CRIS)

## Prerequisites

### AWS Account Setup

1. **AWS Account**: You need an AWS account with access to Amazon Bedrock
2. **Model Access**: Request access to foundation models in AWS Bedrock console
   - Go to AWS Console → Amazon Bedrock → Model Access
   - Request access for models you want to use
   - Access is granted per region

3. **IAM Permissions**: Ensure your IAM user/role has these permissions:
   ```json
   {
     "Version": "2012-10-17",
     "Statement": [
       {
         "Effect": "Allow",
         "Action": [
           "bedrock:InvokeModel",
           "bedrock:InvokeModelWithResponseStream",
           "bedrock:ListFoundationModels"
         ],
         "Resource": "*"
       }
     ]
   }
   ```

### AWS Credentials Configuration

Bedrock uses the standard AWS SDK credentials chain. Choose one method:

#### Option 1: AWS Profile (Recommended)

Create/edit `~/.aws/credentials`:
```ini
[default]
aws_access_key_id = YOUR_ACCESS_KEY
aws_secret_access_key = YOUR_SECRET_KEY

[bedrock-profile]
aws_access_key_id = YOUR_BEDROCK_ACCESS_KEY
aws_secret_access_key = YOUR_BEDROCK_SECRET_KEY
```

Create/edit `~/.aws/config`:
```ini
[default]
region = eu-central-1

[profile bedrock-profile]
region = eu-central-1
```

#### Option 2: Environment Variables

```bash
export AWS_ACCESS_KEY_ID=your_access_key
export AWS_SECRET_ACCESS_KEY=your_secret_key
export AWS_REGION=eu-central-1
export AWS_PROFILE=bedrock-profile  # Optional: specify profile
```

#### Option 3: IAM Role (EKS/ECS/Lambda)

When running on AWS infrastructure, use IAM roles for service accounts:
- **EKS**: Configure IRSA (IAM Roles for Service Accounts)
- **ECS**: Use task IAM roles
- **Lambda**: Use execution role

#### Option 4: STS Assume Role

For temporary credentials:
```bash
export AWS_ROLE_ARN=arn:aws:iam::ACCOUNT_ID:role/BedrockRole
export AWS_WEB_IDENTITY_TOKEN_FILE=/var/run/secrets/eks.amazonaws.com/serviceaccount/token
```

## Configuration in MAESTRO

### Simple Mode

1. Go to **Settings** → **AI Configuration**
2. Select **AWS Bedrock** as provider
3. *Optional*: Enter AWS Profile name (leave empty for default credentials chain)
4. *Optional*: Specify AWS Region (defaults to model's region)
5. Click **Load Available Models** to fetch available models
6. Select models for Fast, Mid, Intelligent, and Verifier tiers

### Advanced Mode

1. Enable **Advanced Configuration**
2. For each model type (Fast/Mid/Intelligent/Verifier):
   - **Provider**: Select "AWS Bedrock"
   - **AWS Profile**: Enter profile name or leave empty
   - **AWS Region**: Enter region or leave empty (uses model's region)
   - **Model Name**: Select from available models
   - **Thinking Level**: For Claude 3.5 Sonnet v2, choose low/medium/high

## Available Models

### Amazon Nova Models

**Amazon Nova Micro** (`amazon.nova-micro-v1:0`)
- Region: eu-central-1, eu-west-1, eu-north-1
- Best for: Fast, lightweight tasks
- Max tokens: 5,000
- Tool support: ✓

**Amazon Nova Lite** (`amazon.nova-lite-v1:0`)
- Region: eu-central-1, eu-west-1, eu-north-1
- Supports: Text, Image, Video inputs
- Max tokens: 5,000
- Tool support: ✓

**Amazon Nova Pro** (`amazon.nova-pro-v1:0`)
- Region: eu-central-1, eu-west-1, eu-north-1
- Supports: Text, Image, Video inputs
- Max tokens: 5,000
- Tool support: ✓

### Anthropic Claude Models

**Claude 3.5 Sonnet v2** (`anthropic.claude-3-5-sonnet-20241022-v2:0`)
- Region: eu-central-1
- **Extended Thinking**: ✓ (low/medium/high)
- **Prompt Caching**: ✓
- **Tool Calling**: ✓
- Max tokens: 8,192

**Claude 3.5 Sonnet** (`anthropic.claude-3-5-sonnet-20240620-v1:0`)
- Region: eu-central-1
- Prompt Caching: ✓
- Tool Calling: ✓
- Max tokens: 8,192

**Claude 3.5 Haiku** (`anthropic.claude-3-5-haiku-20241022-v1:0`)
- Region: eu-central-1
- Fast and efficient
- Prompt Caching: ✓
- Tool Calling: ✓
- Max tokens: 8,192

**Claude 3 Opus** (`anthropic.claude-3-opus-20240229-v1:0`)
- Region: eu-central-1
- Most capable Claude 3 model
- Prompt Caching: ✓
- Tool Calling: ✓

**Claude 3 Sonnet/Haiku** - Also available in eu-central-1

### Meta Llama Models

**Llama 3.3 70B Instruct** (`meta.llama3-3-70b-instruct-v1:0`)
- Region: eu-central-1
- Tool Calling: ✓
- Max tokens: 8,192

**Llama 3.2 Models** (90B, 11B, 3B, 1B)
- Region: eu-central-1
- 11B version supports vision
- Tool Calling: ✓

**Llama 3.1 Models** (70B, 8B)
- Region: eu-central-1
- Tool Calling: ✓

### Mistral AI Models

**Mistral Large 2** (`mistral.mistral-large-2407-v1:0`)
- Region: eu-central-1
- Tool Calling: ✓
- Max tokens: 8,191

**Mistral Small** (`mistral.mistral-small-2402-v1:0`)
- Region: eu-central-1
- Tool Calling: ✓

**Mixtral 8x7B** (`mistral.mixtral-8x7b-instruct-v0:1`)
- Region: eu-central-1
- Mixture of Experts

### Cohere Models

**Command R+** (`cohere.command-r-plus-v1:0`)
- Region: eu-central-1
- Tool Calling: ✓
- Max tokens: 4,096

**Command R** (`cohere.command-r-v1:0`)
- Region: eu-central-1
- Tool Calling: ✓

### AI21 Labs Models

**Jamba 1.5 Large** (`ai21.jamba-1-5-large-v1:0`)
- Region: eu-central-1
- Tool Calling: ✓
- Max tokens: 4,096

**Jamba 1.5 Mini** (`ai21.jamba-1-5-mini-v1:0`)
- Region: eu-central-1
- Tool Calling: ✓

## Advanced Features

### Extended Thinking (Claude 3.5 Sonnet v2)

Claude 3.5 Sonnet v2 supports extended thinking/reasoning:

```yaml
thinking_level: medium  # low, medium, or high
```

- **Low**: 1,000 thinking tokens
- **Medium**: 5,000 thinking tokens
- **High**: 10,000 thinking tokens

The model uses these tokens to "think through" complex problems before responding.

### Prompt Caching

Claude 3+ models support prompt caching to reduce costs and latency:
- System prompts longer than 2,048 tokens are automatically cached
- Cache TTL: 5 minutes
- Cache hits are significantly cheaper than full inference

MAESTRO automatically enables caching for supported models.

### Tool/Function Calling

Most models support native tool calling:
- Automatically converts OpenAI-style tool definitions
- Native API integration for better performance
- Supports multiple tool calls per request

### Cross-Region Inference (CRIS)

Models can be called from any region using CRIS:
- Improves availability
- Handles traffic bursts
- Reduces latency

Models are configured with their primary region but can failover automatically.

## Best Practices

### Model Selection

**Fast Tier**: Use for quick tasks
- Amazon Nova Micro
- Claude 3.5 Haiku
- Llama 3.2 3B

**Mid Tier**: Balanced performance
- Amazon Nova Lite
- Claude 3.5 Haiku
- Llama 3.2 11B
- Mistral Small

**Intelligent Tier**: Complex reasoning
- Claude 3.5 Sonnet v2 (with extended thinking)
- Claude 3.5 Sonnet
- Claude 3 Opus
- Llama 3.3 70B
- Mistral Large 2

**Verifier Tier**: Quality checks
- Claude 3.5 Haiku (fast and accurate)
- Claude 3.5 Sonnet

### Cost Optimization

1. **Use Prompt Caching**: Reuse system prompts across requests
2. **Choose Right Size**: Don't use Opus when Haiku suffices
3. **Enable Thinking Judiciously**: Only use high thinking levels when needed
4. **Monitor Usage**: Check AWS Bedrock console for usage metrics

### Security

1. **Use IAM Roles**: Prefer IAM roles over access keys when possible
2. **Least Privilege**: Grant only necessary Bedrock permissions
3. **Rotate Credentials**: Regularly rotate access keys if using them
4. **Enable CloudTrail**: Monitor Bedrock API calls

## Troubleshooting

### "Bedrock integration not available"

**Cause**: boto3 not installed

**Solution**:
```bash
pip install boto3 botocore
```

### "Unable to locate credentials"

**Cause**: No AWS credentials found

**Solution**: Configure credentials using one of the methods above

### "Model access denied"

**Cause**: Model access not granted in Bedrock console

**Solution**:
1. Go to AWS Console → Amazon Bedrock → Model Access
2. Request access for the model
3. Wait for approval (usually instant for most models)

### "Region not supported"

**Cause**: Model not available in selected region

**Solution**: Models are region-specific. MAESTRO automatically uses the correct region for each model.

## Examples

### Environment Setup

```bash
# .env file
AWS_PROFILE=bedrock-profile
AWS_REGION=eu-central-1
```

### Docker Compose

```yaml
services:
  backend:
    environment:
      - AWS_PROFILE=bedrock-profile
      - AWS_REGION=eu-central-1
    volumes:
      - ~/.aws:/root/.aws:ro  # Mount AWS credentials
```

### Kubernetes (EKS with IRSA)

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: maestro-backend
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::ACCOUNT_ID:role/BedrockRole
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: maestro-backend
spec:
  template:
    spec:
      serviceAccountName: maestro-backend
```

## Additional Resources

- [AWS Bedrock Documentation](https://docs.aws.amazon.com/bedrock/)
- [Anthropic on Bedrock](https://docs.anthropic.com/claude/docs/amazon-bedrock)
- [AWS CLI Configuration](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-files.html)
- [IAM Roles for Service Accounts](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html)
