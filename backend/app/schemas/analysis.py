"""Request/response schemas for the analysis endpoint."""

from pydantic import BaseModel, Field, model_validator


class AnalysisRequest(BaseModel):
    code: str | None = Field(default=None, min_length=1, description="Inline source code to analyze")
    url: str | None = Field(
        default=None, description="URL to fetch source code from, as an alternative to `code`"
    )
    language: str = Field(..., min_length=1, description="Programming language of the code")
    goal: str | None = Field(
        default=None, description="Optional performance goal, e.g. 'reduce memory usage'"
    )

    @model_validator(mode="after")
    def _require_exactly_one_source(self) -> "AnalysisRequest":
        if bool(self.code) == bool(self.url):
            raise ValueError("Provide exactly one of `code` or `url`")
        return self


class AnalysisResponse(BaseModel):
    id: str
    bottlenecks: list[str]
    recommendations: list[str]
    report_path: str
