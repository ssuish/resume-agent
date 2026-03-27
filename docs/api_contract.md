# Resume Agent API contract

**App:** `app.main` — **Resume Agent API** `0.1.0`.

**Source of truth:** `/openapi.json` and `/docs` on a running instance. If this file disagrees with code, prefer `app/schemas.py` and route handlers until docs are updated.

**Versioning:** Analyze lives at **`POST /v1/analyze`**. OpenAPI `0.1.0` is the release bundle, not the URL prefix.

**Auth (MVP):** HTTPS, no app-level API keys. Optional per-instance rate limiting via env; stricter controls at gateway if public.

---

## Configuration

| Variable | Role | Default |
|----------|------|---------|
| `GEMINI_MODEL` | Model id for the ADK `Agent` (`app/agents/resume_agent/agent.py`). | `gemini-2.5-flash` |
| `VERTEX_PROJECT_ID` | Vertex project override for `aiplatform.init`. | empty (use ADC project) |
| `VERTEX_LOCATION` | Vertex region (required for Agent Engine). | empty (must be set for real calls if not implied by your setup) |
| `REQUEST_TIMEOUT_SECONDS` | End-to-end deadline for `POST /v1/analyze` (includes streaming). | `30` |
| `INPUT_TEXT_CHAR_LIMIT` | Max `len()` per `resume_text` and `jd_text`. | `40000` |
| `LOG_LEVEL` | Logging level. | `INFO` |
| `RATE_LIMIT_ENABLED` | In-memory token bucket per client IP (excluding `/health`). | `false` |
| `RATE_LIMIT_RPS` | Refill rate (tokens/s) when enabled. | `1.0` |
| `RATE_LIMIT_BURST` | Burst size when enabled. | `3` |

**Credentials:** The gap analyzer uses **Google Application Default Credentials** and Vertex AI / Agent Engine, not a `GEMINI_API_KEY` field in app settings. Local dev typically uses `gcloud auth application-default login` (or a service account) plus a valid Vertex location.

---

## `GET /health`

Liveness only; does not check Gemini/Vertex.

**200** — `{"status":"ok"}` (`HealthResponse`).

---

## `POST /v1/analyze`

Runs gap analysis (ADK agent on Vertex) and returns match score, gaps, outcome, and tier.

### Request body

| Field | Type | Rules |
|-------|------|--------|
| `user_id` | string | Required, non-empty (`min_length=1`). Passed to the agent stream. |
| `resume_text` | string | Required, non-empty; max `INPUT_TEXT_CHAR_LIMIT` → **400** if exceeded. |
| `jd_text` | string | Same as `resume_text`. |

Extra JSON keys are ignored (Pydantic default).

### Success — **200 OK**

Body: `AnalyzeResponse`.

| Field | Notes |
|-------|--------|
| `match_score` | int, 0–100 |
| `gaps` | `technical_skills`, `experience`, `soft_skills`, `education`, `certification` — each a `string[]` |
| `status` | `success` on all **200** responses today (`error` reserved) |
| `match_tier` | `strong_match` \| `moderate_match` \| `weak_match` \| `insufficient_data` |

On **200**, `status` is always `success`, including when `match_tier` is `insufficient_data`.

### Errors

| Status | When | Body |
|--------|------|------|
| **400** | Field over char limit | `{"detail": "<message>"}` |
| **422** | Invalid JSON, missing fields, empty strings, wrong types | FastAPI validation `detail` |
| **429** | Rate limit (when enabled) | `{"detail":"rate_limited"}` |
| **500** | Unhandled internal error | `{"detail":"internal_error"}` |
| **502** | Model output not valid JSON / schema | `{"detail":"invalid_model_output"}` |
| **503** | Quota, unavailable, or other Google API error | `{"detail":"provider_quota_exhausted"}`, `provider_unavailable`, or `provider_error` |
| **504** | App timeout | `{"detail":"request_timeout"}` |

Other failures may appear as **500** without the exact shapes above.

---

## Implementation notes

| Topic | Status |
|-------|--------|
| Validation, `response_model`, timeouts | Implemented |
| Max HTTP body size | Configure at proxy / platform |
| `/health` vs dependency checks | `/health` does not probe Vertex |
| Model output must match `AnalyzeResponse` | Enforced in analyzer; bad output → **502** |

Request logs include path, method, status — **not** resume/JD bodies. Treat input text as sensitive. Responses echo `x-request-id` for correlation.

---

## Cloud Run (demo)

To limit cost for an unauthenticated demo: low `max-instances`, `min-instances=0`, timeout slightly above `REQUEST_TIMEOUT_SECONDS`, conservative Vertex quotas, billing alerts.
