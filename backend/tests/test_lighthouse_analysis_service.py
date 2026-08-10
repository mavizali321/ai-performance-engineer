import json
from pathlib import Path

from backend.app.schemas.lighthouse import LighthouseAnalysisRequest, LighthouseScores
from backend.app.services import lighthouse_analysis_service

_SAMPLE_ISSUE = {
    "title": "Render-blocking resources",
    "category": "Performance",
    "severity": "high",
    "estimated_improvement": "+15 points to Performance if fixed",
    "recommendation": "Defer non-critical CSS/JS.",
}


class _FakeGraph:
    def __init__(self, issues: list[dict]) -> None:
        self._issues = issues

    def invoke(self, _state):
        return {"issues": self._issues}


def test_run_lighthouse_analysis_writes_report(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        lighthouse_analysis_service,
        "get_lighthouse_analysis_graph",
        lambda: _FakeGraph([_SAMPLE_ISSUE]),
    )
    monkeypatch.setattr(lighthouse_analysis_service.get_settings(), "reports_dir", str(tmp_path))

    request = LighthouseAnalysisRequest(
        url="https://example.com",
        scores=LighthouseScores(performance=0.4, accessibility=0.9, seo=1.0, best_practices=0.8),
        audits=[],
    )
    response = lighthouse_analysis_service.run_lighthouse_analysis(request)

    assert response.url == "https://example.com"
    assert len(response.issues) == 1
    assert response.issues[0].severity == "high"
    assert response.issues[0].estimated_improvement == "+15 points to Performance if fixed"

    report_file = Path(response.report_path)
    assert report_file.exists()
    saved = json.loads(report_file.read_text(encoding="utf-8"))
    assert saved["url"] == "https://example.com"
    assert saved["issues"][0]["title"] == "Render-blocking resources"


def test_run_lighthouse_analysis_with_no_issues(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        lighthouse_analysis_service, "get_lighthouse_analysis_graph", lambda: _FakeGraph([])
    )
    monkeypatch.setattr(lighthouse_analysis_service.get_settings(), "reports_dir", str(tmp_path))

    request = LighthouseAnalysisRequest(
        url="https://example.com",
        scores=LighthouseScores(performance=1.0, accessibility=1.0, seo=1.0, best_practices=1.0),
        audits=[],
    )
    response = lighthouse_analysis_service.run_lighthouse_analysis(request)

    assert response.issues == []
