"""Pydantic schemas for code review."""
from enum import Enum
from pydantic import BaseModel, Field


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Finding(BaseModel):
    """A single review finding."""
    file: str = Field(description="File path")
    line: int | None = Field(default=None, description="Line number")
    dimension: str = Field(description="Review dimension (bugs/security/performance/readability)")
    severity: Severity = Field(description="Finding severity")
    title: str = Field(description="Short finding title")
    description: str = Field(description="Detailed explanation")
    suggestion: str = Field(default="", description="Suggested fix")
    confidence: float = Field(default=0.8, description="Confidence 0-1")


class ReviewRequest(BaseModel):
    """Request to review code or a PR."""
    repo: str = Field(default="", description="owner/repo")
    pr_number: int | None = Field(default=None, description="PR number to review")
    diff: str = Field(default="", description="Code diff to review (alternative to PR)")
    dimensions: list[str] = Field(default_factory=lambda: ["bugs", "security", "performance", "readability"])


class ReviewResult(BaseModel):
    """Complete code review result."""
    repo: str = Field(default="")
    pr_number: int | None = Field(default=None)
    findings: list[Finding] = Field(default_factory=list)
    summary: str = Field(default="")
    overall_score: float = Field(default=0.0, description="Overall quality 0-10")
    files_reviewed: int = Field(default=0)
    requires_human_review: bool = Field(default=False)
