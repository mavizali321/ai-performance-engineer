"""Request/response schemas for the Lighthouse audit and analysis endpoints."""

from typing import Literal

from pydantic import BaseModel, Field


class LighthouseRequest(BaseModel):
    url: str = Field(..., min_length=1, description="URL to audit with Lighthouse")


class LighthouseScores(BaseModel):
    performance: float | None = None
    accessibility: float | None = None
    seo: float | None = None
    best_practices: float | None = None


class LighthouseAudit(BaseModel):
    """A single failing Lighthouse audit, as extracted by run-lighthouse.mjs."""

    id: str
    category: str
    title: str
    description: str
    score: float
    display_value: str | None = None


class LighthouseResponse(BaseModel):
    id: str
    url: str
    scores: LighthouseScores
    audits: list[LighthouseAudit] = Field(default_factory=list)
    report_path: str


class LighthouseIssue(BaseModel):
    """A single prioritized recommendation produced by the AI analysis agent."""

    title: str
    category: str
    severity: Literal["high", "medium", "low"]
    estimated_improvement: str = Field(
        ..., description='e.g. "+15 points to Performance if fixed"'
    )
    recommendation: str


class LighthouseAnalysisRequest(BaseModel):
    """Shaped so a `LighthouseResponse` body can be posted here unchanged —
    `id` and `report_path` are simply ignored if present."""

    url: str = Field(..., min_length=1)
    scores: LighthouseScores
    audits: list[LighthouseAudit] = Field(default_factory=list)


class LighthouseAnalysisResponse(BaseModel):
    id: str
    url: str
    issues: list[LighthouseIssue]
    report_path: str
