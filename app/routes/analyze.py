from fastapi import APIRouter

from app.agent.gap_analyzer import GapAnalyzer
from app.schemas import AnalyzeRequest, AnalyzeResponse

router = APIRouter(prefix="/analyze", tags=["analyze"])
analyzer = GapAnalyzer()


@router.post("", response_model=AnalyzeResponse)
def analyze(payload: AnalyzeRequest) -> AnalyzeResponse:
    return analyzer.analyze(payload.resume_text, payload.jd_text)
