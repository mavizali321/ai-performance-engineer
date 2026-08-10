"""Bridges the FastAPI layer to the Lighthouse report analysis pipeline."""

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from agents.lighthouse_graph import get_lighthouse_analysis_graph
from backend.app.core.config import get_settings
from backend.app.schemas.lighthouse import (
    LighthouseAnalysisRequest,
    LighthouseAnalysisResponse,
    LighthouseIssue,
)

logger = logging.getLogger(__name__)


def run_lighthouse_analysis(request: LighthouseAnalysisRequest) -> LighthouseAnalysisResponse:
    graph = get_lighthouse_analysis_graph()
    result = graph.invoke(
        {
            "url": request.url,
            "scores": request.scores.model_dump(),
            "audits": [audit.model_dump() for audit in request.audits],
        }
    )

    issues = [LighthouseIssue(**issue) for issue in result.get("issues", [])]
    analysis_id = str(uuid.uuid4())
    report_path = _write_report(analysis_id, request, issues)

    return LighthouseAnalysisResponse(
        id=analysis_id,
        url=request.url,
        issues=issues,
        report_path=str(report_path),
    )


def _write_report(
    analysis_id: str, request: LighthouseAnalysisRequest, issues: list[LighthouseIssue]
) -> Path:
    settings = get_settings()
    reports_dir = Path(settings.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    report_path = reports_dir / f"lighthouse-analysis-{analysis_id}.json"
    report_payload = {
        "id": analysis_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "url": request.url,
        "scores": request.scores.model_dump(),
        "issues": [issue.model_dump() for issue in issues],
    }
    report_path.write_text(json.dumps(report_payload, indent=2), encoding="utf-8")
    logger.info("Wrote lighthouse analysis report to %s", report_path)
    return report_path
