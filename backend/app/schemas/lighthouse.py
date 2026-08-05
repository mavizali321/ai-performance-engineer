"""Request/response schemas for the Lighthouse audit endpoint."""

from pydantic import BaseModel, Field


class LighthouseRequest(BaseModel):
    url: str = Field(..., min_length=1, description="URL to audit with Lighthouse")


class LighthouseScores(BaseModel):
    performance: float | None = None
    accessibility: float | None = None
    seo: float | None = None
    best_practices: float | None = None


class LighthouseResponse(BaseModel):
    id: str
    url: str
    scores: LighthouseScores
    report_path: str
