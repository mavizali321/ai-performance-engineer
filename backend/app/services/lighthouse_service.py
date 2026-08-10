"""Bridges the FastAPI layer to the Lighthouse audit runner."""

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path

from backend.app.core.config import get_settings
from backend.app.schemas.lighthouse import (
    LighthouseAudit,
    LighthouseRequest,
    LighthouseResponse,
    LighthouseScores,
)
from services.lighthouse_runner import run_lighthouse_audit

logger = logging.getLogger(__name__)


def run_lighthouse(request: LighthouseRequest) -> LighthouseResponse:
    payload = run_lighthouse_audit(request.url)
    raw_scores = payload.get("scores", {})

    scores = LighthouseScores(
        performance=raw_scores.get("performance"),
        accessibility=raw_scores.get("accessibility"),
        seo=raw_scores.get("seo"),
        best_practices=raw_scores.get("bestPractices"),
    )
    audits = _map_audits(payload.get("audits", []))

    audit_id = str(uuid.uuid4())
    audited_url = payload.get("url") or request.url
    report_path = _write_report(audit_id, audited_url, payload, scores, audits)

    return LighthouseResponse(
        id=audit_id,
        url=audited_url,
        scores=scores,
        audits=audits,
        report_path=str(report_path),
    )


def _map_audits(raw_audits: list[dict]) -> list[LighthouseAudit]:
    return [
        LighthouseAudit(
            id=audit["id"],
            category=audit["category"],
            title=audit["title"],
            description=audit["description"],
            score=audit["score"],
            display_value=audit.get("displayValue"),
        )
        for audit in raw_audits
    ]


def _write_report(
    audit_id: str,
    url: str,
    payload: dict,
    scores: LighthouseScores,
    audits: list[LighthouseAudit],
) -> Path:
    settings = get_settings()
    reports_dir = Path(settings.reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    report_path = reports_dir / f"lighthouse-{audit_id}.json"
    report_payload = {
        "id": audit_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "url": url,
        "scores": scores.model_dump(),
        "audits": [audit.model_dump() for audit in audits],
        "raw": payload,
    }
    report_path.write_text(json.dumps(report_payload, indent=2), encoding="utf-8")
    logger.info("Wrote lighthouse report to %s", report_path)
    return report_path
