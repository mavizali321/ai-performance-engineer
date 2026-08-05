import json
from pathlib import Path

from backend.app.schemas.lighthouse import LighthouseRequest
from backend.app.services import lighthouse_service


def test_run_lighthouse_maps_scores_and_writes_report(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(
        lighthouse_service,
        "run_lighthouse_audit",
        lambda url: {
            "url": url,
            "fetchTime": "2026-01-01T00:00:00.000Z",
            "scores": {
                "performance": 0.91,
                "accessibility": 0.88,
                "seo": 1.0,
                "bestPractices": 0.96,
            },
        },
    )
    monkeypatch.setattr(lighthouse_service.get_settings(), "reports_dir", str(tmp_path))

    response = lighthouse_service.run_lighthouse(LighthouseRequest(url="https://example.com"))

    assert response.url == "https://example.com"
    assert response.scores.performance == 0.91
    assert response.scores.accessibility == 0.88
    assert response.scores.seo == 1.0
    assert response.scores.best_practices == 0.96

    report_file = Path(response.report_path)
    assert report_file.exists()
    saved = json.loads(report_file.read_text(encoding="utf-8"))
    assert saved["url"] == "https://example.com"
    assert saved["scores"]["performance"] == 0.91
