# GitHub Tool Usage Examples

This document provides practical examples of using the GitHub tool in Maestro AI Researcher.

## Automatic GitHub URL Detection

The tool automatically detects GitHub URLs in various formats:

- `https://github.com/owner/repo`
- `@github/owner/repo`  
- `owner/repo`

## Basic Examples

### Example 1: Search for Repositories

```python
{
  "operation": "search_repos",
  "query": "machine learning stars:>5000 language:python",
  "max_results": 10
}
```

### Example 2: Get Repository Information

When an agent encounters a GitHub URL like `https://github.com/github/github-mcp-server`:

```python
{
  "operation": "get_repo_info",
  "repo": "github/github-mcp-server"
}
```

### Example 3: Search for Code

```python
{
  "operation": "search_code",
  "query": "function authenticate repo:owner/repo",
  "max_results": 5
}
```

### Example 4: Get File Contents

```python
{
  "operation": "get_file",
  "repo": "PhilippMT/maestro",
  "path": "README.md"
}
```

## Advanced Usage

See the full [GitHub Integration Documentation](../github_integration.md) for complete details.
