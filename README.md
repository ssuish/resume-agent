# Resume Agent API

FastAPI service that runs **resume vs. job description gap analysis** through an **Agent Development Kit (ADK)** agent on **Vertex AI** (`GapAnalyzer` → `POST /v1/analyze`).

**Docs:** [Product brief](docs/prd.md) · [HTTP contract](docs/api_contract.md) · OpenAPI at `/openapi.json` or `/docs` when the server is running.

## Prerequisites

- Python 3.13+
- `uv` (recommended) or `pip`
- **GCP:** Application Default Credentials with access to Vertex AI (and Agent Engine as deployed). The analyzer uses `VERTEX_PROJECT_ID` / `VERTEX_LOCATION` when set; otherwise it relies on ADC’s project and a configured location.

## Environment

Create a `.env` in the project root (see `app/config.py` for the full list):

```env
GEMINI_MODEL=gemini-2.5-flash
VERTEX_PROJECT_ID=
VERTEX_LOCATION=
REQUEST_TIMEOUT_SECONDS=30
INPUT_TEXT_CHAR_LIMIT=40000
LOG_LEVEL=INFO
RATE_LIMIT_ENABLED=false
RATE_LIMIT_RPS=1.0
RATE_LIMIT_BURST=3
```

`GEMINI_MODEL` is read by the ADK `Agent` in `app/agents/resume_agent/agent.py`.

## Install & run

```bash
uv sync --extra dev
uvicorn app.main:app --reload
```

or `python main.py` (reload dev server).

## ADK Web (local UI)

From the repo root, with the same `.env` and GCP credentials as the API:

```bash
uv run adk web ./app/agents
```

Open the URL from the terminal (e.g. `http://127.0.0.1:8000`) and choose **`resume_agent`**.

## HTTP API

| Method | Path | Notes |
|--------|------|--------|
| `GET` | `/health` | Liveness (`{"status":"ok"}`) |
| `POST` | `/v1/analyze` | JSON: `user_id`, `resume_text`, `jd_text` → `match_score`, `gaps`, `status`, `match_tier` |

Details, limits, and error codes: [`docs/api_contract.md`](docs/api_contract.md).
