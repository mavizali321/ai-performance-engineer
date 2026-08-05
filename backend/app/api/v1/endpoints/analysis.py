import logging

from fastapi import APIRouter, HTTPException

from backend.app.schemas.analysis import AnalysisRequest, AnalysisResponse
from backend.app.services.analysis_service import run_analysis
from backend.app.services.source_fetcher import SourceFetchError

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analysis", response_model=AnalysisResponse)
def analyze_code(request: AnalysisRequest) -> AnalysisResponse:
    try:
        return run_analysis(request)
    except SourceFetchError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        logger.exception("Analysis failed")
        raise HTTPException(status_code=502, detail="Analysis failed. Check server logs.")
