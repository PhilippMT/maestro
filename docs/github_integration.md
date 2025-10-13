# GitHub Integration

The Maestro AI Researcher includes a powerful GitHub integration tool that allows agents to search for repositories, code, issues, pull requests, and retrieve file contents directly from GitHub.

## Features

- **Automatic URL Detection**: Automatically detects GitHub URLs in various formats:
  - `https://github.com/owner/repo`
  - `github.com/owner/repo`
  - `@github/owner/repo`
  - `owner/repo` (when context suggests GitHub)

- **Repository Search**: Search for repositories using GitHub's powerful search syntax
- **Code Search**: Search for specific code snippets across all of GitHub
- **File Retrieval**: Download and analyze individual files from repositories
- **Issue Search**: Find and analyze GitHub issues
- **Pull Request Search**: Search for pull requests
- **Repository Information**: Get detailed repository metadata and README content

## Configuration

### GitHub Personal Access Token (Recommended)

While the GitHub tool works without authentication, it's highly recommended to configure a Personal Access Token (PAT) for higher rate limits:

- **Without PAT**: 60 requests per hour
- **With PAT**: 5000 requests per hour

### Setting up a GitHub PAT

1. Go to [GitHub Settings > Personal Access Tokens](https://github.com/settings/tokens)
2. Click "Generate new token" (classic)
3. Select scopes:
   - For public repositories: `public_repo`
   - For private repositories: `repo`
4. Copy the generated token

### Configuration Options

#### Via Environment Variable

Add to your `.env` file:

```bash
GITHUB_API_TOKEN=your_personal_access_token_here
```

#### Via User Settings

Add to your user settings in the database:

```json
{
  "github": {
    "api_token": "your_personal_access_token_here"
  }
}
```

## Usage

The GitHub tool is automatically available to all agents in Maestro. Agents can use it when they need to:

- Research code implementations
- Find example repositories
- Analyze open source projects
- Search for specific code patterns
- Retrieve configuration files or documentation

### Operations

The tool supports the following operations:

#### 1. Search Repositories

```python
{
  "operation": "search_repos",
  "query": "machine learning python",
  "max_results": 10
}
```

Search query supports GitHub's advanced search syntax:
- `language:python` - Filter by programming language
- `stars:>1000` - Filter by star count
- `org:github` - Search within an organization
- `topic:machine-learning` - Filter by topics

#### 2. Search Code

```python
{
  "operation": "search_code",
  "query": "function neural_network repo:tensorflow/tensorflow",
  "max_results": 10
}
```

#### 3. Get File Content

```python
{
  "operation": "get_file",
  "repo": "owner/repo",
  "path": "path/to/file.py",
  "ref": "main"  # Optional: branch, tag, or commit SHA
}
```

#### 4. Search Issues

```python
{
  "operation": "search_issues",
  "query": "bug is:open repo:owner/repo",
  "max_results": 10
}
```

#### 5. Search Pull Requests

```python
{
  "operation": "search_prs",
  "query": "is:open label:enhancement repo:owner/repo",
  "max_results": 10
}
```

#### 6. Get Repository Information

```python
{
  "operation": "get_repo_info",
  "repo": "owner/repo"
}
```

Returns comprehensive repository metadata including:
- Description and homepage
- Star, fork, and watcher counts
- Programming languages and topics
- README content (first 2000 characters)
- License information
- Open issues count

## Examples

### Example 1: Research a GitHub Repository

When an agent needs to understand a repository, it can:

1. First get repository info: `get_repo_info` for `owner/repo`
2. Search for relevant code: `search_code` with `repo:owner/repo function_name`
3. Retrieve specific files: `get_file` to analyze implementation details

### Example 2: Find Similar Projects

To find similar projects:

```python
{
  "operation": "search_repos",
  "query": "react typescript stars:>500 topic:component-library",
  "max_results": 20
}
```

### Example 3: Analyze Issues

To understand common problems in a project:

```python
{
  "operation": "search_issues",
  "query": "is:issue is:open label:bug repo:owner/repo",
  "max_results": 50
}
```

## Rate Limits

The tool respects GitHub's rate limits:

- **Unauthenticated**: 60 requests per hour
- **Authenticated**: 5000 requests per hour
- **Search API**: 30 requests per minute (regardless of authentication)

Rate limit information is logged with each request, and warnings are displayed when limits are running low.

## Error Handling

The tool handles various error scenarios:

- **403 Forbidden**: Rate limit exceeded or authentication issues
- **404 Not Found**: Repository or resource doesn't exist
- **Timeout**: Network connectivity issues
- **Invalid Input**: Missing required parameters

All errors are returned in a structured format with helpful error messages.

## Best Practices

1. **Always configure a PAT** for production use
2. **Use specific queries** to reduce API calls
3. **Cache results** when possible (the tool doesn't cache by default)
4. **Use filters** in search queries to narrow results
5. **Monitor rate limits** through the logs

## Security Considerations

- Never commit your GitHub PAT to version control
- Store PAT securely in environment variables or user settings
- Use minimal scopes required (prefer `public_repo` over `repo` when possible)
- Rotate PATs regularly
- Consider using GitHub Apps for production deployments with multiple users

## Troubleshooting

### Rate Limit Issues

If you're hitting rate limits:
1. Ensure your PAT is configured correctly
2. Check the `X-RateLimit-Remaining` in logs
3. Implement exponential backoff for retries
4. Consider using more specific search queries

### Authentication Failures

If authentication fails:
1. Verify your PAT is valid and not expired
2. Check that the PAT has the required scopes
3. Ensure the PAT is correctly set in environment or user settings

### Search Returns No Results

If searches return no results:
1. Verify the repository exists and is public
2. Check your search query syntax
3. Try broader search terms
4. Ensure you have access to private repositories if searching private repos

## Integration with Other Tools

The GitHub tool works seamlessly with other Maestro tools:

- **Web Search Tool**: Can be used to find GitHub repositories via web search, then use GitHub tool for detailed analysis
- **Web Page Fetcher Tool**: Can fetch rendered GitHub pages, while GitHub tool provides API access
- **Document Search Tool**: Can search through downloaded repository documentation

## Future Enhancements

Planned improvements:

- Repository cloning to local storage
- Support for GitHub GraphQL API
- Batch operations for multiple files
- Webhook integration for real-time updates
- GitHub Actions workflow analysis
- Commit history analysis
- Contributor statistics
