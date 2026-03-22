from fastapi import APIRouter, Depends, HTTPException, status

from app.agent.gap_analyzer import GapAnalyzer
from app.config import Settings, get_settings
from app.schemas import AnalyzeRequest, AnalyzeResponse

# Mounted in app.main with prefix="/v1" → POST /v1/analyze
router = APIRouter(prefix="/analyze", tags=["analyze"])
analyzer = GapAnalyzer()


@router.post("", response_model=AnalyzeResponse)
def analyze(
    payload: AnalyzeRequest, settings: Settings = Depends(get_settings)
) -> AnalyzeResponse:
    if len(payload.resume_text) > settings.input_text_char_limit:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"resume_text exceeds maximum length of {settings.input_text_char_limit}",
        )

    if len(payload.jd_text) > settings.input_text_char_limit:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"jd_text exceeds maximum length of {settings.input_text_char_limit}",
        )

    return analyzer.analyze(payload.resume_text, payload.jd_text)
