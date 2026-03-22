# Resume Agent API contract

**Service:** FastAPI app (`app.main`), title `Resume Agent API`, version `0.1.0`.

**Authoritative machine-readable spec:** OpenAPI is generated at `/openapi.json` (and interactive `/docs`). This document summarizes behavior and known gaps; where they differ, the running app and `app/schemas.py` win until this file is updated.

**Content type:** JSON unless noted. `POST /analyze` expects `Content-Type: application/json`.

**Authentication (MVP):** The API is intended to be called over **HTTPS** with **no application-level API keys or IAM headers**. Rate limiting and abuse protection, if needed, are expected at the platform or API gateway.

---

## Configuration (environment)

| Variable | Role | Default |
|----------|------|---------|
| `GEMINI_API_KEY` | Required for app startup (except when `PYTEST_CURRENT_TEST` is set). | empty |
| `GEMINI_MODEL` | Model id for future analyzer integration. | `gemini-2.5-flash` |
| `REQUEST_TIMEOUT_SECONDS` | Declared in settings; **not yet wired** to outbound calls. | `30` |
| `INPUT_TEXT_CHAR_LIMIT` | Max length per `resume_text` and `jd_text` (Python `len` on Unicode strings). | `40000` |
| `LOG_LEVEL` | Logging verbosity. | `INFO` |

---

## `GET /health`

**Purpose:** Liveness. Does not verify downstream dependencies (e.g. Gemini).

**Response:** `200 OK`

```json
{ "status": "ok" }
```

**OpenAPI note:** The handler returns an untyped `dict`; the generated schema may be looser than this example.

---

## `POST /analyze`

**Purpose:** Analyze resume text against a job description and return match score, structured gaps, request outcome, and match tier.

### Request body

| Field | Type | Constraints |
|-------|------|-------------|
| `resume_text` | string | Required. `min_length` 1 (non-empty). Max length `INPUT_TEXT_CHAR_LIMIT` (enforced in route → **400** if exceeded). |
| `jd_text` | string | Same as `resume_text`. |

Unknown top-level JSON keys are **ignored** (Pydantic default); the API does not reject extra properties.

### Success response

**`200 OK`** — body matches `AnalyzeResponse`.

**Semantics:** For **`200 OK`**, `status` is always **`success`**, including when `match_tier` is `insufficient_data` (inputs too sparse to map requirements to claims, but the response is still a valid analysis). Failures such as timeouts, provider errors, or internal bugs are expressed with **HTTP 4xx/5xx** only; clients must not rely on a `200` body with `status: "error"` in the MVP contract. The schema allows `error` for forward compatibility but the service does not return it on success responses today.

| Field | Type | Constraints |
|-------|------|-------------|
| `match_score` | integer | `0`–`100` inclusive |
| `gaps` | object | See below |
| `status` | string (enum) | `success` or `error` (`success` on all **`200 OK`** responses today) |
| `match_tier` | string (enum) | One of: `strong_match`, `moderate_match`, `weak_match`, `insufficient_data` |

**`gaps` object:**

| Field | Type | Notes |
|-------|------|--------|
| `technical_skills` | array of strings | Default empty array |
| `experience` | array of strings | Default empty array |
| `soft_skills` | array of strings | Default empty array |
| `education` | array of strings | Default empty array |
| `certification` | array of strings | Default empty array |

### Error responses

| Status | When | Body shape |
|--------|------|------------|
| **400** | Either text field longer than `INPUT_TEXT_CHAR_LIMIT`. | FastAPI default: `{"detail": "<message>"}` (string or structured for `HTTPException`). |
| **422** | Invalid JSON, missing fields, wrong types, or empty strings for required strings. | FastAPI/Pydantic validation error `detail` (typically a list of error objects). |
| **500** | Unhandled `RuntimeError` (global handler). | `{"detail": "<message>"}` |

Other server or framework errors may appear as **500** without this exact shape.

---

## Behavior coverage

### Implemented today

| Concern | Behavior |
|---------|----------|
| Request field presence, types, non-empty strings | Pydantic → **422** |
| Per-field character limit | Route → **400** with explanatory `detail` |
| Success JSON shape for analyze | `response_model=AnalyzeResponse` |
| Startup without API key (non-test) | `RuntimeError` during lifespan → process does not serve |
| Basic liveness | **`GET /health`** |

### Not implemented but critical (before production / real LLM integration)

| Concern | Status |
|---------|--------|
| Outbound timeout for model/API calls | `REQUEST_TIMEOUT_SECONDS` exists but is not applied to HTTP or Gemini yet. |
| Provider errors (quota, auth, 5xx, network) | No dedicated mapping; placeholder analyzer does not call Gemini. |
| Guaranteed conformance of model output to `AnalyzeResponse` | Required once the analyzer returns LLM output; invalid structured output must not yield a misleading **200**. |
| Maximum total HTTP request body size | Not enforced in application code; configure at reverse proxy or platform. |

### Not implemented; importance depends on product

| Concern | Notes |
|---------|--------|
| Whitespace-only strings (e.g. `"   "`) | Pass `min_length=1` today. |
| Reject unknown JSON fields | Would require Pydantic `extra="forbid"` (or equivalent). |
| Readiness vs liveness | `/health` does not check Gemini connectivity. |
| Rate limiting | Not in app; use gateway if exposed publicly. |

---

## Operational notes

- Request logging records path, method, and status code only—not request bodies (avoid logging resume/JD content).
- Treat resume and job description text as **sensitive** in clients, logs, and support tooling.
