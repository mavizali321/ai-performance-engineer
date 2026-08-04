"""Request/response schemas for the analysis endpoint."""

from pydantic import BaseModel, Field


class AnalysisRequest(BaseModel):
    code: str = Field(..., min_length=1, description="Source code to analyze")
    language: str = Field(..., min_length=1, description="Programming language of the code")
    goal: str | None = Field(
        default=None, description="Optional performance goal, e.g. 'reduce memory usage'"
    )


class AnalysisResponse(BaseModel):
    id: str
    bottlenecks: list[str]
    recommendations: list[str]
    report_path: str
