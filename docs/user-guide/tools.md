# Research Tools

MAESTRO provides a comprehensive suite of tools that AI agents can use to gather information and analyze data during research missions.

## Available Tools

### Web Search Tool
Performs web searches using configurable providers (Tavily, LinkUp, Jina, SearXNG) to find up-to-date information from the internet.

**Use Cases:**
- Finding recent news and articles
- Discovering web resources
- General information gathering

### GitHub Tool ⭐ NEW
Searches GitHub repositories, code, issues, and pull requests. Automatically detects GitHub URLs and provides comprehensive repository analysis.

**Use Cases:**
- Researching code implementations
- Finding open source projects
- Analyzing GitHub repositories
- Retrieving specific code files
- Searching for issues and pull requests

**GitHub URL Detection:**
The tool automatically detects various GitHub URL formats:
- `https://github.com/owner/repo`
- `@github/owner/repo`
- `owner/repo`

**Operations:**
- `search_repos` - Search for repositories
- `search_code` - Search for code across GitHub
- `get_file` - Retrieve file contents from a repository
- `search_issues` - Find issues in repositories
- `search_prs` - Search for pull requests
- `get_repo_info` - Get comprehensive repository information

[Learn more about GitHub Integration](../github_integration.md)

### Document Search Tool
Searches through uploaded documents using the RAG (Retrieval-Augmented Generation) pipeline with dual embeddings for superior accuracy.

**Use Cases:**
- Finding relevant information in uploaded PDFs
- Cross-referencing internal documents
- Analyzing research papers

### Web Page Fetcher Tool
Fetches and extracts content from web pages, including support for specialized sources like arXiv papers.

**Use Cases:**
- Extracting article content
- Downloading research papers
- Processing web-based documentation

### Python Executor Tool
Executes Python code for complex calculations and data processing.

**Use Cases:**
- Mathematical computations
- Data analysis
- Generating visualizations

### File Reader Tool
Reads and processes various file formats from the local filesystem.

**Use Cases:**
- Analyzing configuration files
- Processing data files
- Reading code files

## Tool Configuration

### GitHub Tool Setup

To use the GitHub tool with higher rate limits, configure a Personal Access Token:

1. Generate a token at [GitHub Settings](https://github.com/settings/tokens)
2. Add to your `.env` file:
   ```bash
   GITHUB_API_TOKEN=your_token_here
   ```

Without authentication: 60 requests/hour
With authentication: 5000 requests/hour

[Complete GitHub Setup Guide](../github_integration.md#configuration)

### Web Search Tool Setup

Configure your preferred search provider in `.env`:
```bash
WEB_SEARCH_PROVIDER=tavily  # or linkup, jina, searxng
TAVILY_API_KEY=your_key_here
```

## How Agents Use Tools

During a research mission, AI agents automatically select and use appropriate tools based on the research needs:

1. **Planning Phase**: Agents determine which tools are needed
2. **Execution Phase**: Tools are called with specific parameters
3. **Analysis Phase**: Results are integrated into the research findings

### Example Workflow

When researching "How does React handle state management?":

1. **Web Search**: Find general articles about React state management
2. **GitHub Search**: Search for `state management repo:facebook/react`
3. **Get File**: Retrieve specific state management implementation files
4. **Document Search**: Look for related information in uploaded documents
5. **Web Fetch**: Extract content from official React documentation

## Tool Selection Guidelines

Agents are guided to select tools based on:

- **Recency requirements**: Web search for recent information
- **Technical details**: GitHub for code implementations
- **Academic content**: Document search for research papers
- **Specific resources**: File reader for known local files

## Rate Limits and Quotas

### GitHub Tool
- Unauthenticated: 60 requests/hour
- Authenticated: 5000 requests/hour
- Search API: 30 requests/minute

### Web Search Tools
- Varies by provider
- Typically 2 concurrent requests
- Check provider documentation

## Best Practices

1. **Configure API Keys**: Set up authentication for better rate limits
2. **Use Specific Queries**: More specific queries return better results
3. **Combine Tools**: Use multiple tools for comprehensive research
4. **Monitor Logs**: Check logs for tool usage and errors
5. **Cache Results**: Tools may cache results to reduce API calls

## Troubleshooting

### GitHub Tool Issues

**Rate Limit Exceeded**
- Solution: Configure a GitHub Personal Access Token
- Check: Look for "403 Forbidden" in logs

**Repository Not Found**
- Check: Repository name is correct
- Verify: Repository is public or you have access

**Authentication Failed**
- Verify: Token is valid and not expired
- Check: Token has required scopes

### Web Search Issues

**API Key Not Configured**
- Solution: Add API key to `.env` file
- Restart: Backend service after configuration

**No Results Returned**
- Try: More specific search queries
- Check: Provider status and quotas

## Additional Resources

- [GitHub Integration Guide](../github_integration.md)
- [Research Parameters](research/parameters.md)
- [Settings Configuration](settings/overview.md)
