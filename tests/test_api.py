# python
import importlib
import logging
import os
import sys
from typing import Any
from unittest.mock import AsyncMock

import anyio
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.config import get_settings
from app.schemas import AnalyzeResponse, Gaps, HealthResponse, MatchTier, OutcomeStatus
os.environ.setdefault("GEMINI_API_KEY", "test-key")


@pytest.fixture
def main_module(monkeypatch: pytest.MonkeyPatch) -> Any:
    from app.agents.resume_agent import gap_analyzer as gap_module

    def _fake_init(self: Any, settings: Any) -> None:
        self.settings = settings

    async def _fake_analyze(
        self: Any, user_id: str, resume_text: str, jd_text: str
    ) -> AnalyzeResponse:
        return AnalyzeResponse(
            match_score=0,
            gaps=Gaps(),
            status=OutcomeStatus.SUCCESS,
            match_tier=MatchTier.INSUFFICIENT_DATA,
        )

    monkeypatch.setattr(gap_module.GapAnalyzer, "__init__", _fake_init)
    monkeypatch.setattr(gap_module.GapAnalyzer, "analyze", _fake_analyze)

    sys.modules.pop("app.routes.v1.analyze", None)
    sys.modules.pop("app.main", None)

    import app
    if hasattr(app, "main"):
        delattr(app, "main")

    imported_main = importlib.import_module("app.main")
    return imported_main


def test_create_app_returns_fastapi_instance(main_module: Any) -> None:
    from app.main import create_app

    app = create_app()
    assert app is not None


def test_health_endpoint_contract(main_module: Any) -> None:
    from app.main import create_app

    client = TestClient(create_app())
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    HealthResponse.model_validate(response.json())


def test_request_logging_middleware_emits_start_and_finish(
    main_module: Any, caplog: pytest.LogCaptureFixture
) -> None:
    from app.main import create_app

    caplog.set_level(logging.INFO, logger="app.request")
    client = TestClient(create_app())

    response = client.get("/health")
    assert response.status_code == 200

    messages = [record.getMessage() for record in caplog.records]
    assert any("request_started" in message for message in messages)
    assert any("request_finished" in message for message in messages)


def test_runtime_error_handler_returns_json_500(main_module: Any) -> None:
    from app.main import create_app

    app = create_app()

    @app.get("/boom")
    def boom() -> None:
        raise RuntimeError("forced failure")

    client = TestClient(app)
    response = client.get("/boom")

    assert response.status_code == 500
    assert response.json() == {"detail": "internal_error"}


def test_openapi_includes_health_and_analyze_paths(main_module: Any) -> None:
    from app.main import create_app

    client = TestClient(create_app())
    spec = client.get("/openapi.json").json()

    assert "/health" in spec["paths"]
    assert "/v1/analyze" in spec["paths"]

    health_ref = spec["paths"]["/health"]["get"]["responses"]["200"]["content"][
        "application/json"
    ]["schema"]
    assert health_ref == {"$ref": "#/components/schemas/HealthResponse"}


def test_analyze_rejects_resume_text_over_limit(main_module: Any) -> None:
    from app.main import create_app

    limit = get_settings().input_text_char_limit
    client = TestClient(create_app())

    response = client.post(
        "/v1/analyze",
        json={
            "user_id": "u1",
            "resume_text": "a" * (limit + 1),
            "jd_text": "short jd",
        },
    )

    assert response.status_code == 422
    assert any(
        f"resume_text exceeds maximum length of {limit}" in issue["msg"]
        for issue in response.json()["detail"]
    )


def test_analyze_rejects_jd_text_over_limit(main_module: Any) -> None:
    from app.main import create_app

    limit = get_settings().input_text_char_limit
    client = TestClient(create_app())

    response = client.post(
        "/v1/analyze",
        json={
            "user_id": "u1",
            "resume_text": "short resume",
            "jd_text": "b" * (limit + 1),
        },
    )

    assert response.status_code == 422
    assert any(
        f"jd_text exceeds maximum length of {limit}" in issue["msg"]
        for issue in response.json()["detail"]
    )


def test_analyze_response_status_is_success_only() -> None:
    AnalyzeResponse(
        match_score=80,
        gaps=Gaps(),
        status=OutcomeStatus.SUCCESS,
        match_tier=MatchTier.MODERATE_MATCH,
    )

    with pytest.raises(ValidationError):
        AnalyzeResponse(
            match_score=80,
            gaps=Gaps(),
            status=OutcomeStatus.ERROR,
            match_tier=MatchTier.MODERATE_MATCH,
        )


def test_analyze_happy_path_delegates_to_analyzer(
    main_module: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.main import create_app
    from app.routes.v1 import analyze as analyze_route

    expected = AnalyzeResponse(
        match_score=85,
        gaps=Gaps(),
        status=OutcomeStatus.SUCCESS,
        match_tier=MatchTier.STRONG_MATCH,
    )
    mock_analyze = AsyncMock(return_value=expected)
    monkeypatch.setattr(analyze_route.get_analyzer(), "analyze", mock_analyze)

    client = TestClient(create_app())
    payload = {"user_id": "user-123", "resume_text": "Python FastAPI", "jd_text": "Python"}

    response = client.post("/v1/analyze", json=payload)

    assert response.status_code == 200
    AnalyzeResponse.model_validate(response.json())
    mock_analyze.assert_awaited_once_with(
        user_id="user-123", resume_text="Python FastAPI", jd_text="Python"
    )


def test_analyze_times_out_returns_504(main_module: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    from app.main import create_app
    from app.routes.v1 import analyze as analyze_route

    # Keep test fast: set a low timeout for this run.
    get_settings().request_timeout_seconds = 0

    async def _slow_analyze(*args: Any, **kwargs: Any) -> AnalyzeResponse:
        await anyio.sleep(1)
        return AnalyzeResponse(
            match_score=100,
            gaps=Gaps(),
            status=OutcomeStatus.SUCCESS,
            match_tier=MatchTier.STRONG_MATCH,
        )

    monkeypatch.setattr(analyze_route.get_analyzer(), "analyze", _slow_analyze)

    client = TestClient(create_app())
    payload = {"user_id": "user-123", "resume_text": "Python", "jd_text": "Python"}
    response = client.post("/v1/analyze", json=payload)

    assert response.status_code == 504
    assert response.json() == {"detail": "request_timeout"}