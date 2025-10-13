"""
GitHub Tool

This tool provides integration with GitHub's REST API to search for repositories,
code, issues, pull requests, and retrieve file contents. It automatically detects
GitHub URLs and provides agentic search capabilities.

Supported URL formats:
- https://github.com/owner/repo
- github.com/owner/repo
- @github/owner/repo
- owner/repo (when context suggests GitHub)
"""

import logging
import re
import asyncio
import aiohttp
import queue
from typing import Dict, Any, Optional, List, Callable, Tuple
from pydantic import BaseModel, Field
from datetime import datetime
import json
import base64

logger = logging.getLogger(__name__)


# Define input schemas for different GitHub operations
class GitHubSearchReposInput(BaseModel):
    query: str = Field(..., description="Search query for repositories (e.g., 'machine learning', 'org:github language:python')")
    max_results: Optional[int] = Field(10, description="Maximum number of results to return (default: 10, max: 100)")


class GitHubSearchCodeInput(BaseModel):
    query: str = Field(..., description="Search query for code (e.g., 'function name repo:owner/repo')")
    max_results: Optional[int] = Field(10, description="Maximum number of results to return (default: 10, max: 100)")


class GitHubGetFileInput(BaseModel):
    repo: str = Field(..., description="Repository in format 'owner/repo'")
    path: str = Field(..., description="Path to the file in the repository")
    ref: Optional[str] = Field(None, description="Git reference (branch, tag, or commit SHA). Defaults to repository's default branch")


class GitHubSearchIssuesInput(BaseModel):
    query: str = Field(..., description="Search query for issues (e.g., 'bug is:open repo:owner/repo')")
    max_results: Optional[int] = Field(10, description="Maximum number of results to return (default: 10, max: 100)")


class GitHubSearchPullRequestsInput(BaseModel):
    query: str = Field(..., description="Search query for pull requests (e.g., 'is:pr is:open repo:owner/repo')")
    max_results: Optional[int] = Field(10, description="Maximum number of results to return (default: 10, max: 100)")


class GitHubGetRepoInfoInput(BaseModel):
    repo: str = Field(..., description="Repository in format 'owner/repo'")


class GitHubTool:
    """
    Tool for interacting with GitHub API to search and retrieve information.
    Automatically detects GitHub URLs and provides comprehensive search capabilities.
    """
    
    # GitHub URL patterns
    GITHUB_PATTERNS = [
        r'(?:https?://)?github\.com/([a-zA-Z0-9_-]+)/([a-zA-Z0-9_.-]+)',  # https://github.com/owner/repo
        r'@github/([a-zA-Z0-9_-]+)/([a-zA-Z0-9_.-]+)',  # @github/owner/repo
        r'^([a-zA-Z0-9_-]+)/([a-zA-Z0-9_.-]+)$',  # owner/repo (when explicit)
    ]
    
    def __init__(self, api_token: Optional[str] = None):
        """
        Initialize the GitHub tool.
        
        Args:
            api_token: GitHub Personal Access Token for authentication (optional but recommended)
        """
        self.name = "github_search"
        self.description = (
            "Searches GitHub repositories, code, issues, and pull requests. "
            "Can retrieve file contents and repository information. "
            "Automatically detects GitHub URLs like 'https://github.com/owner/repo', '@github/owner/repo', or 'owner/repo'."
        )
        self.api_token = api_token
        self.base_url = "https://api.github.com"
        
        # Set up headers
        self.headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "Maestro-AI-Researcher/1.0"
        }
        
        if self.api_token:
            self.headers["Authorization"] = f"Bearer {self.api_token}"
            logger.info("GitHub tool initialized with API token")
        else:
            logger.warning("GitHub tool initialized without API token - rate limits will be lower")
    
    @classmethod
    def detect_github_url(cls, text: str) -> Tuple[bool, Optional[str]]:
        """
        Detect if text contains a GitHub URL and extract the repository path.
        
        Args:
            text: Text that might contain a GitHub URL
            
        Returns:
            Tuple of (is_github_url, repo_path) where repo_path is in format 'owner/repo'
        """
        for pattern in cls.GITHUB_PATTERNS:
            match = re.search(pattern, text)
            if match:
                if len(match.groups()) == 2:
                    owner, repo = match.groups()
                    # Clean up repo name (remove .git suffix if present)
                    repo = repo.rstrip('.git')
                    return True, f"{owner}/{repo}"
        return False, None
    
    async def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        timeout: int = 30
    ) -> Dict[str, Any]:
        """
        Make an authenticated request to the GitHub API.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint (relative to base_url)
            params: Query parameters
            timeout: Request timeout in seconds
            
        Returns:
            JSON response as dictionary
        """
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        
        try:
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.request(
                    method=method,
                    url=url,
                    params=params,
                    timeout=aiohttp.ClientTimeout(total=timeout)
                ) as response:
                    # Check rate limits
                    remaining = response.headers.get('X-RateLimit-Remaining')
                    if remaining is not None:
                        logger.debug(f"GitHub API rate limit remaining: {remaining}")
                        if int(remaining) < 10:
                            logger.warning(f"GitHub API rate limit running low: {remaining} requests remaining")
                    
                    if response.status == 200:
                        return await response.json()
                    elif response.status == 403:
                        error_data = await response.json()
                        error_msg = error_data.get('message', 'Rate limit exceeded or forbidden')
                        logger.error(f"GitHub API error 403: {error_msg}")
                        return {
                            "error": f"GitHub API forbidden: {error_msg}",
                            "status": 403
                        }
                    elif response.status == 404:
                        logger.warning(f"GitHub API 404: {url}")
                        return {
                            "error": "Resource not found",
                            "status": 404
                        }
                    else:
                        error_msg = await response.text()
                        logger.error(f"GitHub API error {response.status}: {error_msg}")
                        return {
                            "error": f"GitHub API error: {response.status}",
                            "status": response.status
                        }
        except asyncio.TimeoutError:
            logger.error(f"GitHub API request timeout: {url}")
            return {"error": "Request timeout"}
        except Exception as e:
            logger.error(f"GitHub API request failed: {e}", exc_info=True)
            return {"error": f"Request failed: {str(e)}"}
    
    async def search_repositories(
        self,
        query: str,
        max_results: int = 10,
        update_callback: Optional[Callable] = None,
        log_queue: Optional[queue.Queue] = None,
        mission_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search for GitHub repositories.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            update_callback: Optional callback for updates
            log_queue: Optional queue for logging
            mission_id: Optional mission ID
            
        Returns:
            Dictionary with search results
        """
        logger.info(f"Searching GitHub repositories: {query}")
        
        # Adjust per_page for API (max 100)
        per_page = min(max_results, 100)
        
        params = {
            "q": query,
            "per_page": per_page,
            "sort": "stars",
            "order": "desc"
        }
        
        response = await self._make_request("GET", "/search/repositories", params=params)
        
        if "error" in response:
            return response
        
        results = []
        for item in response.get("items", [])[:max_results]:
            results.append({
                "name": item.get("full_name"),
                "description": item.get("description"),
                "url": item.get("html_url"),
                "stars": item.get("stargazers_count"),
                "language": item.get("language"),
                "topics": item.get("topics", []),
                "updated_at": item.get("updated_at"),
                "owner": item.get("owner", {}).get("login")
            })
        
        logger.info(f"Found {len(results)} repositories for query: {query}")
        return {
            "results": results,
            "total_count": response.get("total_count", 0),
            "query": query
        }
    
    async def search_code(
        self,
        query: str,
        max_results: int = 10,
        update_callback: Optional[Callable] = None,
        log_queue: Optional[queue.Queue] = None,
        mission_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search for code on GitHub.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            update_callback: Optional callback for updates
            log_queue: Optional queue for logging
            mission_id: Optional mission ID
            
        Returns:
            Dictionary with search results
        """
        logger.info(f"Searching GitHub code: {query}")
        
        per_page = min(max_results, 100)
        
        params = {
            "q": query,
            "per_page": per_page
        }
        
        response = await self._make_request("GET", "/search/code", params=params)
        
        if "error" in response:
            return response
        
        results = []
        for item in response.get("items", [])[:max_results]:
            results.append({
                "name": item.get("name"),
                "path": item.get("path"),
                "repository": item.get("repository", {}).get("full_name"),
                "url": item.get("html_url"),
                "sha": item.get("sha")
            })
        
        logger.info(f"Found {len(results)} code results for query: {query}")
        return {
            "results": results,
            "total_count": response.get("total_count", 0),
            "query": query
        }
    
    async def get_file_content(
        self,
        repo: str,
        path: str,
        ref: Optional[str] = None,
        update_callback: Optional[Callable] = None,
        log_queue: Optional[queue.Queue] = None,
        mission_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get the content of a file from a GitHub repository.
        
        Args:
            repo: Repository in format 'owner/repo'
            path: Path to file in repository
            ref: Git reference (branch, tag, or commit)
            update_callback: Optional callback for updates
            log_queue: Optional queue for logging
            mission_id: Optional mission ID
            
        Returns:
            Dictionary with file content
        """
        logger.info(f"Fetching file from GitHub: {repo}/{path}")
        
        endpoint = f"/repos/{repo}/contents/{path}"
        params = {}
        if ref:
            params["ref"] = ref
        
        response = await self._make_request("GET", endpoint, params=params)
        
        if "error" in response:
            return response
        
        # Decode content if it's base64 encoded
        content = response.get("content")
        encoding = response.get("encoding")
        
        decoded_content = None
        if content and encoding == "base64":
            try:
                decoded_content = base64.b64decode(content).decode("utf-8")
            except Exception as e:
                logger.error(f"Failed to decode file content: {e}")
                return {"error": f"Failed to decode content: {str(e)}"}
        
        return {
            "content": decoded_content,
            "name": response.get("name"),
            "path": response.get("path"),
            "size": response.get("size"),
            "sha": response.get("sha"),
            "url": response.get("html_url"),
            "download_url": response.get("download_url")
        }
    
    async def search_issues(
        self,
        query: str,
        max_results: int = 10,
        update_callback: Optional[Callable] = None,
        log_queue: Optional[queue.Queue] = None,
        mission_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search for issues on GitHub.
        
        Args:
            query: Search query (will automatically add 'is:issue' filter)
            max_results: Maximum number of results
            update_callback: Optional callback for updates
            log_queue: Optional queue for logging
            mission_id: Optional mission ID
            
        Returns:
            Dictionary with search results
        """
        # Ensure 'is:issue' is in the query
        if "is:issue" not in query.lower() and "is:pr" not in query.lower():
            query = f"{query} is:issue"
        
        logger.info(f"Searching GitHub issues: {query}")
        
        per_page = min(max_results, 100)
        
        params = {
            "q": query,
            "per_page": per_page,
            "sort": "updated",
            "order": "desc"
        }
        
        response = await self._make_request("GET", "/search/issues", params=params)
        
        if "error" in response:
            return response
        
        results = []
        for item in response.get("items", [])[:max_results]:
            results.append({
                "title": item.get("title"),
                "number": item.get("number"),
                "state": item.get("state"),
                "url": item.get("html_url"),
                "repository": item.get("repository_url", "").split("/repos/")[-1] if item.get("repository_url") else None,
                "created_at": item.get("created_at"),
                "updated_at": item.get("updated_at"),
                "labels": [label.get("name") for label in item.get("labels", [])],
                "user": item.get("user", {}).get("login"),
                "body": item.get("body", "")[:500]  # Limit body to 500 chars
            })
        
        logger.info(f"Found {len(results)} issues for query: {query}")
        return {
            "results": results,
            "total_count": response.get("total_count", 0),
            "query": query
        }
    
    async def search_pull_requests(
        self,
        query: str,
        max_results: int = 10,
        update_callback: Optional[Callable] = None,
        log_queue: Optional[queue.Queue] = None,
        mission_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Search for pull requests on GitHub.
        
        Args:
            query: Search query (will automatically add 'is:pr' filter)
            max_results: Maximum number of results
            update_callback: Optional callback for updates
            log_queue: Optional queue for logging
            mission_id: Optional mission ID
            
        Returns:
            Dictionary with search results
        """
        # Ensure 'is:pr' is in the query
        if "is:pr" not in query.lower() and "is:issue" not in query.lower():
            query = f"{query} is:pr"
        
        logger.info(f"Searching GitHub pull requests: {query}")
        
        per_page = min(max_results, 100)
        
        params = {
            "q": query,
            "per_page": per_page,
            "sort": "updated",
            "order": "desc"
        }
        
        response = await self._make_request("GET", "/search/issues", params=params)
        
        if "error" in response:
            return response
        
        results = []
        for item in response.get("items", [])[:max_results]:
            if item.get("pull_request"):  # Ensure it's a PR
                results.append({
                    "title": item.get("title"),
                    "number": item.get("number"),
                    "state": item.get("state"),
                    "url": item.get("html_url"),
                    "repository": item.get("repository_url", "").split("/repos/")[-1] if item.get("repository_url") else None,
                    "created_at": item.get("created_at"),
                    "updated_at": item.get("updated_at"),
                    "labels": [label.get("name") for label in item.get("labels", [])],
                    "user": item.get("user", {}).get("login"),
                    "body": item.get("body", "")[:500]  # Limit body to 500 chars
                })
        
        logger.info(f"Found {len(results)} pull requests for query: {query}")
        return {
            "results": results,
            "total_count": response.get("total_count", 0),
            "query": query
        }
    
    async def get_repository_info(
        self,
        repo: str,
        update_callback: Optional[Callable] = None,
        log_queue: Optional[queue.Queue] = None,
        mission_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get detailed information about a GitHub repository.
        
        Args:
            repo: Repository in format 'owner/repo'
            update_callback: Optional callback for updates
            log_queue: Optional queue for logging
            mission_id: Optional mission ID
            
        Returns:
            Dictionary with repository information
        """
        logger.info(f"Fetching repository info: {repo}")
        
        endpoint = f"/repos/{repo}"
        response = await self._make_request("GET", endpoint)
        
        if "error" in response:
            return response
        
        # Also fetch README if available
        readme_endpoint = f"/repos/{repo}/readme"
        readme_response = await self._make_request("GET", readme_endpoint)
        
        readme_content = None
        if "error" not in readme_response:
            content = readme_response.get("content")
            if content:
                try:
                    readme_content = base64.b64decode(content).decode("utf-8")
                except Exception as e:
                    logger.warning(f"Failed to decode README: {e}")
        
        return {
            "name": response.get("full_name"),
            "description": response.get("description"),
            "url": response.get("html_url"),
            "homepage": response.get("homepage"),
            "stars": response.get("stargazers_count"),
            "watchers": response.get("watchers_count"),
            "forks": response.get("forks_count"),
            "language": response.get("language"),
            "topics": response.get("topics", []),
            "created_at": response.get("created_at"),
            "updated_at": response.get("updated_at"),
            "default_branch": response.get("default_branch"),
            "open_issues": response.get("open_issues_count"),
            "license": response.get("license", {}).get("name") if response.get("license") else None,
            "readme": readme_content[:2000] if readme_content else None  # Limit README to 2000 chars
        }
    
    async def execute(
        self,
        operation: str,
        query: Optional[str] = None,
        repo: Optional[str] = None,
        path: Optional[str] = None,
        ref: Optional[str] = None,
        max_results: int = 10,
        update_callback: Optional[Callable] = None,
        log_queue: Optional[queue.Queue] = None,
        mission_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute a GitHub operation. This is the main entry point for the tool.
        
        Args:
            operation: Type of operation ('search_repos', 'search_code', 'get_file', 'search_issues', 'search_prs', 'get_repo_info')
            query: Search query (for search operations)
            repo: Repository path (for file/repo operations)
            path: File path (for get_file operation)
            ref: Git reference (for get_file operation)
            max_results: Maximum results for search operations
            update_callback: Optional callback for updates
            log_queue: Optional queue for logging
            mission_id: Optional mission ID
            
        Returns:
            Dictionary with operation results
        """
        # Auto-detect GitHub URLs in query or repo parameters
        if query:
            is_github, detected_repo = self.detect_github_url(query)
            if is_github and detected_repo and not repo:
                repo = detected_repo
                # Adjust query to be repo-specific
                if operation == "search_code":
                    query = f"repo:{repo}"
        
        if operation == "search_repos":
            return await self.search_repositories(query, max_results, update_callback, log_queue, mission_id)
        elif operation == "search_code":
            return await self.search_code(query, max_results, update_callback, log_queue, mission_id)
        elif operation == "get_file":
            if not repo or not path:
                return {"error": "Both 'repo' and 'path' are required for get_file operation"}
            return await self.get_file_content(repo, path, ref, update_callback, log_queue, mission_id)
        elif operation == "search_issues":
            return await self.search_issues(query, max_results, update_callback, log_queue, mission_id)
        elif operation == "search_prs":
            return await self.search_pull_requests(query, max_results, update_callback, log_queue, mission_id)
        elif operation == "get_repo_info":
            if not repo:
                return {"error": "'repo' is required for get_repo_info operation"}
            return await self.get_repository_info(repo, update_callback, log_queue, mission_id)
        else:
            return {"error": f"Unknown operation: {operation}"}
