from functools import lru_cache

import anyio
from fastapi import APIRouter, Depends, HTTPException, status
from google.api_core import exceptions as google_exceptions

from app.agents.resume_agent.gap_analyzer import GapAnalyzer
from app.config import Settings, get_settings
from app.schemas import AnalyzeRequest, AnalyzeResponse

router = APIRouter(prefix="/v1/analyze", tags=["analyze"])


@lru_cache
def get_analyzer() -> GapAnalyzer:
    return GapAnalyzer(get_settings())


@router.post("", response_model=AnalyzeResponse)
async def analyze(
    payload: AnalyzeRequest,
    settings: Settings = Depends(get_settings),
    analyzer: GapAnalyzer = Depends(get_analyzer),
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

    try:
        with anyio.fail_after(settings.request_timeout_seconds):
            return await analyzer.analyze(
                user_id=payload.user_id,
                resume_text=payload.resume_text,
                jd_text=payload.jd_text,
            )
    except TimeoutError:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="request_timeout",
        )
    except google_exceptions.ResourceExhausted:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="provider_quota_exhausted",
        )
    except google_exceptions.ServiceUnavailable:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="provider_unavailable",
        )
    except google_exceptions.GoogleAPICallError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="provider_error",
        )
    except RuntimeError as e:
        code = str(e)
        if code == "invalid_model_output":
            raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=code)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="internal_error")
    except Exception:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="internal_error")
