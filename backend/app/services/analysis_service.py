"""Bridges the FastAPI layer to the LangGraph analysis pipeline."""

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from agents.graph import get_analysis_graph
from backend.app.core.config import get_settings
from backend.app.schemas.analysis import AnalysisRequest, AnalysisResponse
from backend.app.services.source_fetcher import fetch_source

logger = logging.getLogger(__name__)


def run_analysis(request: AnalysisRequest) -> AnalysisResponse:
    code = request.code if request.code is not None else fetch_source(request.url)

    graph = get_analysis_graph()
    result = graph.invoke(
        {
            "code": code,
            "language": request.language,
            "goal": request.goal or "",
        }
    )

    analysis_id = str(uuid.uuid4())
    bottlenecks = result.get("bottlenecks", [])
    recommendations = result.get("recommendations", [])
    report_path = _write_report(analysis_id, request, bottlenecks, recommendations)

    return AnalysisResponse(
        id=analysis_id,
        bottlenecks=bottlenecks,
        recommendations=recommendations,
        report_path=str(report_path),
    )


def _write_report(
    analysis_id: str,
    request: AnalysisRequest,
    bottlenecks: list[str],
    recommendations: list[str],
) -> Path:
    settings = get_settings()
    reports_dir = Path(settings.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    report_path = reports_dir / f"{analysis_id}.json"
    payload = {
        "id": analysis_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "language": request.language,
        "goal": request.goal,
        "source_url": request.url,
        "bottlenecks": bottlenecks,
        "recommendations": recommendations,
    }
    report_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info("Wrote analysis report to %s", report_path)
    return report_path
