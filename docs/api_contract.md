# Resume Agent API Contract

Simple HTTP contract for the MVP service.

- App: `app.main`
- Base endpoints: `/health`, `/v1/analyze`
- Source of truth: running OpenAPI at `/openapi.json` and `/docs`
- If docs drift, follow implementation in `app/routes/v1/analyze.py` and `app/schemas.py`

## Auth and transport (MVP)

- HTTPS required
- No app-level API key in MVP
- Optional in-memory rate limiting can be enabled by environment variables

## Required runtime configuration

- `VERTEX_LOCATION`: Vertex region for real analyze calls
- `INPUT_TEXT_CHAR_LIMIT`: max characters for `resume_text` and `jd_text` (default `40000`)
- `REQUEST_TIMEOUT_SECONDS`: request timeout for `/v1/analyze` (default `30`)
- `GEMINI_MODEL`: model id used by the agent (default `gemini-2.5-flash`)

The service uses Google Application Default Credentials for Vertex calls.

## `GET /health`

Liveness check only. It does not verify Vertex/Gemini availability.

### Success response

`200 OK`

```json
{
  "status": "ok"
}
```

## `POST /v1/analyze`

Analyze resume text against job description text.

### Request body

```json
{
  "user_id": "candidate-123",
  "resume_text": "Resume text goes here",
  "jd_text": "Job description text goes here"
}
```

Rules:

- `user_id`: required, non-empty string
- `resume_text`: required, non-empty string, max length `INPUT_TEXT_CHAR_LIMIT`
- `jd_text`: required, non-empty string, max length `INPUT_TEXT_CHAR_LIMIT`

### Success response

`200 OK`

```json
{
  "match_score": 75,
  "gaps": {
    "technical_skills": ["AWS CDK", "PostgreSQL indexing"],
    "experience": ["Missing 2 years of lead experience"],
    "soft_skills": ["Stakeholder management"],
    "education": [],
    "certification": []
  },
  "status": "success",
  "match_tier": "moderate_match"
}
```

Response fields:

- `match_score`: integer from 0 to 100
- `gaps`: object of string arrays (`technical_skills`, `experience`, `soft_skills`, `education`, `certification`)
- `status`: always `success` on `200`
- `match_tier`: `strong_match` | `moderate_match` | `weak_match` | `insufficient_data`

### Error responses

- `422`: validation error (missing fields, wrong types, empty strings, over char limit)
- `429`: rate limited when limiter is enabled (`{"detail":"rate_limited"}`)
- `500`: internal error (`{"detail":"internal_error"}`)
- `502`: invalid model output (`{"detail":"invalid_model_output"}`)
- `503`: provider errors
  - `{"detail":"provider_quota_exhausted"}`
  - `{"detail":"provider_unavailable"}`
  - `{"detail":"provider_error"}`
- `504`: timeout (`{"detail":"request_timeout"}`)

## Notes

- Request logs should avoid raw resume/JD content.
- Set platform timeout (for example in Cloud Run) above `REQUEST_TIMEOUT_SECONDS`.
