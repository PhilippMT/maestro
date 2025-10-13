import unittest
from unittest.mock import patch, MagicMock, AsyncMock
import sys
from pathlib import Path
import json
import asyncio

# Add project root to sys.path for imports
project_root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(project_root))
print(f"Added to sys.path for testing: {project_root}")

from ai_researcher.agentic_layer.tools.github_tool import GitHubTool


class TestGitHubTool(unittest.IsolatedAsyncioTestCase):
    """Test suite for GitHubTool"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.tool = GitHubTool(api_token="test_token_123")
    
    def test_detect_github_url_https(self):
        """Test detection of HTTPS GitHub URLs"""
        test_cases = [
            ("https://github.com/facebook/react", True, "facebook/react"),
            ("http://github.com/microsoft/vscode", True, "microsoft/vscode"),
            ("github.com/google/go", True, "google/go"),
            ("https://github.com/owner/repo.git", True, "owner/repo"),
        ]
        
        for url, expected_is_github, expected_repo in test_cases:
            is_github, repo = GitHubTool.detect_github_url(url)
            self.assertEqual(is_github, expected_is_github, f"Failed for URL: {url}")
            self.assertEqual(repo, expected_repo, f"Failed for URL: {url}")
    
    def test_detect_github_url_at_format(self):
        """Test detection of @github/ format"""
        is_github, repo = GitHubTool.detect_github_url("@github/owner/repo")
        self.assertTrue(is_github)
        self.assertEqual(repo, "owner/repo")
    
    def test_detect_github_url_owner_repo_format(self):
        """Test detection of owner/repo format"""
        is_github, repo = GitHubTool.detect_github_url("owner/repo")
        self.assertTrue(is_github)
        self.assertEqual(repo, "owner/repo")
    
    def test_detect_github_url_invalid(self):
        """Test non-GitHub URLs are not detected"""
        test_cases = [
            "https://gitlab.com/owner/repo",
            "not a url",
            "https://example.com",
        ]
        
        for url in test_cases:
            is_github, repo = GitHubTool.detect_github_url(url)
            self.assertFalse(is_github, f"Should not detect: {url}")
            self.assertIsNone(repo, f"Should return None for: {url}")
    
    @patch('aiohttp.ClientSession')
    async def test_search_repositories_success(self, mock_session_class):
        """Test successful repository search"""
        # Mock response
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.headers = {'X-RateLimit-Remaining': '100'}
        mock_response.json = AsyncMock(return_value={
            "total_count": 2,
            "items": [
                {
                    "full_name": "test/repo1",
                    "description": "Test repository 1",
                    "html_url": "https://github.com/test/repo1",
                    "stargazers_count": 100,
                    "language": "Python",
                    "topics": ["test", "demo"],
                    "updated_at": "2024-01-01T00:00:00Z",
                    "owner": {"login": "test"}
                },
                {
                    "full_name": "test/repo2",
                    "description": "Test repository 2",
                    "html_url": "https://github.com/test/repo2",
                    "stargazers_count": 50,
                    "language": "JavaScript",
                    "topics": ["example"],
                    "updated_at": "2024-01-02T00:00:00Z",
                    "owner": {"login": "test"}
                }
            ]
        })
        
        # Set up mock session
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)
        mock_session.request = AsyncMock(return_value=mock_response)
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)
        
        mock_session_class.return_value = mock_session
        
        # Execute search
        results = await self.tool.search_repositories("test query", max_results=2)
        
        # Assertions
        self.assertIn("results", results)
        self.assertEqual(len(results["results"]), 2)
        self.assertEqual(results["results"][0]["name"], "test/repo1")
        self.assertEqual(results["results"][0]["stars"], 100)
        self.assertEqual(results["total_count"], 2)
    
    @patch('aiohttp.ClientSession')
    async def test_search_code_success(self, mock_session_class):
        """Test successful code search"""
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.headers = {'X-RateLimit-Remaining': '100'}
        mock_response.json = AsyncMock(return_value={
            "total_count": 1,
            "items": [
                {
                    "name": "test.py",
                    "path": "src/test.py",
                    "html_url": "https://github.com/test/repo/blob/main/src/test.py",
                    "sha": "abc123",
                    "repository": {"full_name": "test/repo"}
                }
            ]
        })
        
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)
        mock_session.request = AsyncMock(return_value=mock_response)
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)
        
        mock_session_class.return_value = mock_session
        
        results = await self.tool.search_code("function test", max_results=10)
        
        self.assertIn("results", results)
        self.assertEqual(len(results["results"]), 1)
        self.assertEqual(results["results"][0]["name"], "test.py")
        self.assertEqual(results["results"][0]["path"], "src/test.py")
    
    @patch('aiohttp.ClientSession')
    async def test_get_file_content_success(self, mock_session_class):
        """Test successful file content retrieval"""
        import base64
        file_content = "print('Hello, World!')"
        encoded_content = base64.b64encode(file_content.encode()).decode()
        
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.headers = {'X-RateLimit-Remaining': '100'}
        mock_response.json = AsyncMock(return_value={
            "name": "test.py",
            "path": "test.py",
            "content": encoded_content,
            "encoding": "base64",
            "size": len(file_content),
            "sha": "abc123",
            "html_url": "https://github.com/test/repo/blob/main/test.py",
            "download_url": "https://raw.githubusercontent.com/test/repo/main/test.py"
        })
        
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)
        mock_session.request = AsyncMock(return_value=mock_response)
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)
        
        mock_session_class.return_value = mock_session
        
        results = await self.tool.get_file_content("test/repo", "test.py")
        
        self.assertIn("content", results)
        self.assertEqual(results["content"], file_content)
        self.assertEqual(results["name"], "test.py")
    
    @patch('aiohttp.ClientSession')
    async def test_search_issues_success(self, mock_session_class):
        """Test successful issue search"""
        mock_response = AsyncMock()
        mock_response.status = 200
        mock_response.headers = {'X-RateLimit-Remaining': '100'}
        mock_response.json = AsyncMock(return_value={
            "total_count": 1,
            "items": [
                {
                    "title": "Test issue",
                    "number": 123,
                    "state": "open",
                    "html_url": "https://github.com/test/repo/issues/123",
                    "repository_url": "https://api.github.com/repos/test/repo",
                    "created_at": "2024-01-01T00:00:00Z",
                    "updated_at": "2024-01-02T00:00:00Z",
                    "labels": [{"name": "bug"}],
                    "user": {"login": "testuser"},
                    "body": "This is a test issue"
                }
            ]
        })
        
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)
        mock_session.request = AsyncMock(return_value=mock_response)
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)
        
        mock_session_class.return_value = mock_session
        
        results = await self.tool.search_issues("bug", max_results=10)
        
        self.assertIn("results", results)
        self.assertEqual(len(results["results"]), 1)
        self.assertEqual(results["results"][0]["title"], "Test issue")
        self.assertEqual(results["results"][0]["number"], 123)
        self.assertEqual(results["results"][0]["labels"], ["bug"])
    
    @patch('aiohttp.ClientSession')
    async def test_api_rate_limit_error(self, mock_session_class):
        """Test handling of rate limit errors"""
        mock_response = AsyncMock()
        mock_response.status = 403
        mock_response.headers = {'X-RateLimit-Remaining': '0'}
        mock_response.json = AsyncMock(return_value={
            "message": "API rate limit exceeded"
        })
        
        mock_session = AsyncMock()
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)
        mock_session.request = AsyncMock(return_value=mock_response)
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)
        
        mock_session_class.return_value = mock_session
        
        results = await self.tool.search_repositories("test", max_results=10)
        
        self.assertIn("error", results)
        self.assertIn("forbidden", results["error"].lower())
    
    async def test_execute_with_auto_detection(self):
        """Test execute method with GitHub URL auto-detection"""
        with patch.object(self.tool, 'search_repositories', new_callable=AsyncMock) as mock_search:
            mock_search.return_value = {"results": [], "total_count": 0}
            
            # Test with GitHub URL in query
            await self.tool.execute(
                operation="search_repos",
                query="https://github.com/test/repo"
            )
            
            mock_search.assert_called_once()


if __name__ == '__main__':
    unittest.main()
