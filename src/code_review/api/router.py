"""FastAPI router for code review endpoints."""
from fastapi import APIRouter, HTTPException
from code_review.analyzer import CodeReviewer
from code_review.github_client import GitHubClient
from code_review.models.schemas import ReviewRequest, ReviewResult
from code_review.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/review", tags=["code-review"])
_reviewer = CodeReviewer()
_github = GitHubClient()


@router.post("/", response_model=ReviewResult)
async def review_code(request: ReviewRequest) -> ReviewResult:
    """Review code diff or PR."""
    # If PR specified, fetch diff from GitHub
    if request.pr_number and request.repo and not request.diff:
        request.diff = await _github.get_pr_diff(request.repo, request.pr_number)
    if not request.diff:
        raise HTTPException(status_code=400, detail="Either diff or repo+pr_number required")
    return await _reviewer.review(request)


@router.post("/pr/{repo:path}/{pr_number}", response_model=ReviewResult)
async def review_pr(repo: str, pr_number: int) -> ReviewResult:
    """Review a GitHub PR by repo and number."""
    diff = await _github.get_pr_diff(repo, pr_number)
    request = ReviewRequest(repo=repo, pr_number=pr_number, diff=diff)
    return await _reviewer.review(request)


@router.get("/health")
async def health() -> dict:
    return {"status": "healthy", "service": "code-review-agent"}
