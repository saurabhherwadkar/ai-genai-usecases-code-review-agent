# AI GenAI Code Review Agent

Automated PR review agent with multi-dimensional LLM analysis (bugs, security, performance, readability), GitHub API integration, confidence scoring, and human escalation.

## Key Learning Objectives

- Understand how to architect a multi-dimensional code analysis system that evaluates diffs for bugs, security vulnerabilities, performance issues, and readability concerns in parallel
- Learn to integrate large language models (LLMs) into automated review pipelines using the Anthropic SDK with structured prompt engineering for each analysis dimension
- Build a production-grade GitHub API client that fetches pull request diffs and posts inline review comments at specific file locations
- Implement confidence scoring mechanisms that assign 0-1 ratings to each finding so low-confidence noise is suppressed and high-confidence issues are surfaced
- Design a composite quality scoring system (0-10) with severity-based deductions that drives automated approve/reject decisions
- Apply human escalation patterns where reviews below a configurable quality threshold are flagged for manual inspection instead of auto-merging
- Develop a FastAPI-based REST service with versioned endpoints, health checks, and async request handling for code review workloads
- Practice Pydantic schema modeling for structured LLM outputs including findings, severity levels, and review result aggregation
- Gain experience with Docker containerization and docker-compose orchestration for deploying an AI-powered microservice
- Write comprehensive test suites using pytest with async support, mocking external APIs, and measuring code coverage for an LLM-integrated application

## Table of Contents
1. [Overview](#overview)
2. [Project Structure](#project-structure)
3. [Deployment](#deployment)
4. [API Reference](#api-reference)
5. [Testing](#testing)

---

## End-to-End Flow

```mermaid
graph TD
    A[PR Created] --> B[Fetch Diff from GitHub]
    B --> C[Multi-Dimensional Analysis]
    C --> D1[Bugs Analyzer]
    C --> D2[Security Analyzer]
    C --> D3[Performance Analyzer]
    C --> D4[Readability Analyzer]
    D1 & D2 & D3 & D4 --> E[Findings with Confidence]
    E --> F[Quality Score 0-10]
    F --> G{Score < Threshold?}
    G -->|Yes| H[Flag for Human Review]
    G -->|No| I[Auto-Approve]
    E --> J[Post Inline Comments to PR]
    F --> K[Post Summary Comment]
```

---

## Overview

| Component | Description |
|-----------|-------------|
| Code Reviewer | Multi-dimensional LLM analysis (bugs/security/perf/readability) |
| GitHub Client | Fetch PR diffs, post inline comments and summaries |
| Confidence Scoring | Each finding rated 0-1, escalation above threshold |
| Quality Score | 0-10 composite score with severity-based deductions |

---

## Project Structure

```
ai-genai-usecases-code-review-agent/
├── src/code_review/
│   ├── analyzer/reviewer.py       # Multi-dimensional LLM reviewer
│   ├── github_client/client.py    # GitHub API integration
│   ├── models/schemas.py          # Finding, ReviewResult schemas
│   ├── api/router.py
│   └── main.py
├── tests/
├── config/
├── pyproject.toml, Dockerfile, docker-compose.yml
```

---

## Deployment

```bash
poetry install && cp .env.example .env
poetry run python -m uvicorn code_review.main:app --reload --port 8000
poetry run pytest
docker-compose up --build
```

---

## API Reference

| Endpoint | Description |
|----------|-------------|
| POST /api/v1/review/ | Review code diff or PR |
| POST /api/v1/review/pr/{repo}/{pr_number} | Review specific GitHub PR |
| GET /api/v1/review/health | Health check |

---

## Testing

```bash
poetry run pytest --cov=src/code_review --cov-report=term-missing
```
