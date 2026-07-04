"""GitHub API client for fetching PRs and posting review comments."""

import httpx
from code_review.config.settings import get_settings
from code_review.utils.logger import get_logger

logger = get_logger(__name__)


class GitHubClient:
    """Interacts with GitHub API for PR data and review comments."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._headers = {
            "Authorization": f"token {self._settings.github_token}",
            "Accept": "application/vnd.github.v3+json",
        }
        self._base = self._settings.github.api_base

    async def get_pr_diff(self, repo: str, pr_number: int) -> str:
        """Fetch PR diff from GitHub."""
        url = f"{self._base}/repos/{repo}/pulls/{pr_number}"
        headers = {**self._headers, "Accept": "application/vnd.github.v3.diff"}
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
        logger.info("pr_diff_fetched", repo=repo, pr=pr_number, size=len(response.text))
        return response.text

    async def get_pr_files(self, repo: str, pr_number: int) -> list[dict]:
        """Get list of changed files in a PR."""
        url = f"{self._base}/repos/{repo}/pulls/{pr_number}/files"
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(url, headers=self._headers)
            response.raise_for_status()
        return response.json()

    async def post_review_comment(self, repo: str, pr_number: int, body: str, commit_id: str, path: str, line: int) -> dict:
        """Post an inline review comment on a PR."""
        url = f"{self._base}/repos/{repo}/pulls/{pr_number}/comments"
        payload = {"body": body, "commit_id": commit_id, "path": path, "line": line}
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(url, headers=self._headers, json=payload)
            response.raise_for_status()
        logger.info("review_comment_posted", repo=repo, pr=pr_number, path=path, line=line)
        return response.json()

    async def post_review_summary(self, repo: str, pr_number: int, body: str) -> dict:
        """Post a summary comment on the PR."""
        url = f"{self._base}/repos/{repo}/issues/{pr_number}/comments"
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(url, headers=self._headers, json={"body": body})
            response.raise_for_status()
        return response.json()
