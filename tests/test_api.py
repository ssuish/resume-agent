import os

from fastapi.testclient import TestClient

os.environ.setdefault("GEMINI_API_KEY", "test-key")

from app.main import app


def test_app_boots() -> None:
    assert app is not None


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_contract_placeholder() -> None:
    client = TestClient(app)
    response = client.post(
        "/analyze",
        json={"resume_text": "Python FastAPI", "jd_text": "Senior Python FastAPI"},
    )
    assert response.status_code == 200
    payload = response.json()

    assert set(payload.keys()) == {"match_score", "gaps", "status"}
    assert set(payload["gaps"].keys()) == {"technical_skills", "experience", "soft_skills"}
