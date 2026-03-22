from app.schemas import AnalyzeResponse, Gaps, MatchTier, OutcomeStatus


class GapAnalyzer:
    """Placeholder service; ADK integration is implemented next."""

    def analyze(self, resume_text: str, jd_text: str) -> AnalyzeResponse:
        _ = (resume_text, jd_text)

        return AnalyzeResponse(
            match_score=0,
            gaps=Gaps(),
            status=OutcomeStatus.SUCCESS,
            match_tier=MatchTier.INSUFFICIENT_DATA,
        )
