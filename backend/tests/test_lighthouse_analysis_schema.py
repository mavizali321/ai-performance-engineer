import pytest
from pydantic import ValidationError

from backend.app.schemas.lighthouse import LighthouseAnalysisRequest, LighthouseIssue

_SCORES = {"performance": 0.5, "accessibility": 0.9, "seo": 1.0, "best_practices": 0.8}


def test_defaults_audits_to_empty_list() -> None:
    request = LighthouseAnalysisRequest(url="https://example.com", scores=_SCORES)
    assert request.audits == []


def test_ignores_extra_fields_from_lighthouse_response() -> None:
    # A LighthouseResponse body (id, scores, audits, report_path) should be
    # postable here unchanged -- id/report_path are just ignored.
    request = LighthouseAnalysisRequest(
        id="ignored-id",
        report_path="ignored/path.json",
        url="https://example.com",
        scores=_SCORES,
        audits=[],
    )
    assert request.url == "https://example.com"


def test_issue_accepts_expected_fields() -> None:
    issue = LighthouseIssue(
        title="Render-blocking resources",
        category="Performance",
        severity="high",
        estimated_improvement="+15 points to Performance if fixed",
        recommendation="Defer non-critical CSS/JS.",
    )
    assert issue.severity == "high"


def test_issue_rejects_invalid_severity() -> None:
    with pytest.raises(ValidationError):
        LighthouseIssue(
            title="x",
            category="Performance",
            severity="critical",
            estimated_improvement="+5 points",
            recommendation="Fix it.",
        )
