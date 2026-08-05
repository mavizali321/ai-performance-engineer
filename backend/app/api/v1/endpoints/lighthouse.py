import logging

from fastapi import APIRouter, HTTPException

from backend.app.schemas.lighthouse import LighthouseRequest, LighthouseResponse
from backend.app.services.lighthouse_service import run_lighthouse
from services.lighthouse_runner import LighthouseError
from services.url_safety import UnsafeUrlError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/lighthouse", response_model=LighthouseResponse)
def audit_url(request: LighthouseRequest) -> LighthouseResponse:
    try:
        return run_lighthouse(request)
    except UnsafeUrlError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except LighthouseError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception:
        logger.exception("Lighthouse audit failed")
        raise HTTPException(status_code=502, detail="Lighthouse audit failed. Check server logs.")
