"""
Multi-dimensional code reviewer using LLM analysis.

Analyzes code changes across bugs, security, performance, and readability
dimensions, producing findings with confidence scores.
"""

import json
import anthropic

from code_review.config.settings import get_settings
from code_review.models.schemas import Finding, ReviewRequest, ReviewResult, Severity
from code_review.utils.logger import get_logger

logger = get_logger(__name__)

DIMENSION_PROMPTS = {
    "bugs": "Find bugs, logic errors, null pointer issues, race conditions, edge cases, and incorrect implementations.",
    "security": "Find security vulnerabilities: injection, XSS, SSRF, auth bypass, secrets exposure, path traversal.",
    "performance": "Find performance issues: N+1 queries, unnecessary allocations, blocking calls, missing indexes, O(n^2) loops.",
    "readability": "Find readability issues: unclear naming, missing error handling, overly complex logic, dead code.",
}


class CodeReviewer:
    """Multi-dimensional LLM-powered code reviewer."""

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client = anthropic.AsyncAnthropic(api_key=self._settings.anthropic_api_key, timeout=120)

    async def review(self, request: ReviewRequest) -> ReviewResult:
        """
        Perform multi-dimensional review on code diff.

        Args:
            request: ReviewRequest with diff and dimensions.

        Returns:
            ReviewResult with findings across all dimensions.
        """
        diff = request.diff
        all_findings: list[Finding] = []

        for dimension in request.dimensions:
            if dimension not in DIMENSION_PROMPTS:
                continue
            findings = await self._analyze_dimension(diff, dimension)
            all_findings.extend(findings)

        # Calculate overall score (10 - deductions for findings)
        score = self._calculate_score(all_findings)
        requires_human = any(f.confidence >= self._settings.review.escalation_threshold for f in all_findings if f.severity in (Severity.CRITICAL, Severity.HIGH))

        # Generate summary
        summary = await self._generate_summary(all_findings, score)

        logger.info("review_complete", findings=len(all_findings), score=score)

        return ReviewResult(
            repo=request.repo, pr_number=request.pr_number,
            findings=all_findings, summary=summary,
            overall_score=score, files_reviewed=diff.count("diff --git"),
            requires_human_review=requires_human,
        )

    async def _analyze_dimension(self, diff: str, dimension: str) -> list[Finding]:
        """Analyze code diff for a specific dimension."""
        prompt = (
            f"Review this code diff for {dimension} issues.\n"
            f"{DIMENSION_PROMPTS[dimension]}\n\n"
            f"Diff:\n```\n{diff[:8000]}\n```\n\n"
            f"Respond as JSON array of findings:\n"
            f'[{{"file":"path","line":N,"severity":"critical|high|medium|low","title":"short","description":"detail","suggestion":"fix","confidence":0.8}}]\n'
            f"Return empty array [] if no issues found."
        )

        response = await self._client.messages.create(
            model=self._settings.llm.model, max_tokens=2048, temperature=self._settings.llm.temperature,
            messages=[{"role": "user", "content": prompt}],
        )

        content = response.content[0].text if response.content else "[]"
        return self._parse_findings(content, dimension)

    def _parse_findings(self, content: str, dimension: str) -> list[Finding]:
        """Parse LLM response into Finding objects."""
        clean = content.strip()
        if clean.startswith("```"):
            lines = clean.split("\n")
            clean = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
        try:
            items = json.loads(clean)
            if not isinstance(items, list):
                return []
            findings = []
            for item in items:
                findings.append(Finding(
                    file=item.get("file", "unknown"),
                    line=item.get("line"),
                    dimension=dimension,
                    severity=Severity(item.get("severity", "medium")),
                    title=item.get("title", ""),
                    description=item.get("description", ""),
                    suggestion=item.get("suggestion", ""),
                    confidence=item.get("confidence", 0.8),
                ))
            return findings
        except (json.JSONDecodeError, ValueError):
            logger.warning("finding_parse_failed", dimension=dimension)
            return []

    def _calculate_score(self, findings: list[Finding]) -> float:
        """Calculate quality score based on findings."""
        deductions = {"critical": 3.0, "high": 2.0, "medium": 1.0, "low": 0.3, "info": 0.0}
        total_deduction = sum(deductions.get(f.severity.value, 0) for f in findings)
        return max(0.0, round(10.0 - total_deduction, 1))

    async def _generate_summary(self, findings: list[Finding], score: float) -> str:
        """Generate a human-readable review summary."""
        if not findings:
            return f"No issues found. Quality score: {score}/10."
        by_severity = {}
        for f in findings:
            by_severity.setdefault(f.severity.value, []).append(f.title)
        parts = [f"Quality score: {score}/10. Found {len(findings)} issue(s):"]
        for sev in ["critical", "high", "medium", "low"]:
            if sev in by_severity:
                parts.append(f"  {sev.upper()}: {len(by_severity[sev])}")
        return "\n".join(parts)
