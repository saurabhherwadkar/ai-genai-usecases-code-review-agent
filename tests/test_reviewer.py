"""Tests for code reviewer."""
import pytest
from code_review.models.schemas import Finding, Severity
from code_review.analyzer.reviewer import CodeReviewer


class TestScoring:
    def test_perfect_score_no_findings(self) -> None:
        reviewer = CodeReviewer()
        score = reviewer._calculate_score([])
        assert score == 10.0

    def test_deductions_for_findings(self) -> None:
        reviewer = CodeReviewer()
        findings = [
            Finding(file="a.py", dimension="bugs", severity=Severity.HIGH, title="Bug", description="desc"),
            Finding(file="b.py", dimension="security", severity=Severity.MEDIUM, title="Issue", description="desc"),
        ]
        score = reviewer._calculate_score(findings)
        assert score == 7.0  # 10 - 2.0 - 1.0

    def test_critical_finding_heavy_deduction(self) -> None:
        reviewer = CodeReviewer()
        findings = [
            Finding(file="a.py", dimension="security", severity=Severity.CRITICAL, title="Critical", description="desc"),
        ]
        score = reviewer._calculate_score(findings)
        assert score == 7.0  # 10 - 3.0
