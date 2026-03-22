from app.agent.gap_analyzer import GapAnalyzer


def test_gap_analyzer_returns_placeholder_response() -> None:
    analyzer = GapAnalyzer()
    result = analyzer.analyze("resume", "job description")

    assert result.match_score == 0
    assert result.status == "not_implemented"
    assert result.gaps.technical_skills == []
    assert result.gaps.experience == []
    assert result.gaps.soft_skills == []
