import os

from fastapi.testclient import TestClient

from app.schemas import AnalyzeResponse, HealthResponse

os.environ.setdefault("GEMINI_API_KEY", "test-key")

from app.main import app


def test_app_boots() -> None:
    assert app is not None


def test_health_endpoint() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    HealthResponse.model_validate(response.json())


def test_openapi_health_schema() -> None:
    client = TestClient(app)
    spec = client.get("/openapi.json").json()
    ref = spec["paths"]["/health"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]
    assert ref == {"$ref": "#/components/schemas/HealthResponse"}
    health_schema = spec["components"]["schemas"]["HealthResponse"]
    assert "status" in health_schema["properties"]


def test_analyze_contract_placeholder() -> None:
    client = TestClient(app)
    response = client.post(
        "/v1/analyze",
        json={"resume_text": "Python FastAPI Senior Developer", "jd_text": "Senior Python FastAPI"},
    )
    assert response.status_code == 200
    AnalyzeResponse.model_validate(response.json())
    spec = client.get("/openapi.json").json()
    assert "/v1/analyze" in spec["paths"]

    
