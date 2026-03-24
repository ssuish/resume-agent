from fastapi import APIRouter, Depends, HTTPException, status

from app.agent.gap_analyzer import GapAnalyzer
from app.config import Settings, get_settings
from app.schemas import AnalyzeRequest, AnalyzeResponse

router = APIRouter(prefix="/v1/analyze", tags=["analyze"])
analyzer = GapAnalyzer(get_settings())


@router.post("", response_model=AnalyzeResponse)
async def analyze(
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

    return await analyzer.analyze(user_id=payload.user_id, resume_text=payload.resume_text, jd_text=payload.jd_text)
