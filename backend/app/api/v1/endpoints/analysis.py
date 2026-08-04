import logging

from fastapi import APIRouter, HTTPException

from backend.app.schemas.analysis import AnalysisRequest, AnalysisResponse
from backend.app.services.analysis_service import run_analysis

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analysis", response_model=AnalysisResponse)
def analyze_code(request: AnalysisRequest) -> AnalysisResponse:
    try:
        return run_analysis(request)
    except Exception:
        logger.exception("Analysis failed")
        raise HTTPException(status_code=502, detail="Analysis failed. Check server logs.")
