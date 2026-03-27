# Resume Analysis Agent — PRD (MVP)

## 1. Overview

| | |
| :--- | :--- |
| **Goal** | Stateless API that compares a candidate resume to a target job description (JD) and returns structured **gaps** for interview prep. |
| **Deploy** | Google Cloud Run |
| **Sprint** | ~1 week to production-ready MVP |

## 2. User stories

- **Candidate:** Paste resume + JD into the API and see where the profile falls short technically and in experience.
- **Interviewer:** Get structured JSON gaps to steer questions toward weak areas.

## 3. Functional requirements

### 3.1 Gap analysis

**Endpoint:** `POST /v1/analyze` with `Content-Type: application/json`.

| Field | Required | Description |
| :--- | :---: | :--- |
| `user_id` | Yes | Stable id for the ADK session stream (non-empty string). |
| `resume_text` | Yes | Resume as plain text. |
| `jd_text` | Yes | Job description as plain text. |

No PDF/DOCX parsing in MVP. Validation and size limits match [`api_contract.md`](api_contract.md) and OpenAPI.

**Behavior:** Infer JD skills/seniority vs. resume; return a **match score (0–100)**, **tier**, and **gaps** grouped by category (technical skills, experience, soft skills, education, certification).

### 3.2 Success response (`200 OK`)

Top-level keys (see OpenAPI / `AnalyzeResponse`):

| Key | Description |
| :--- | :--- |
| `match_score` | Integer 0–100 |
| `gaps` | Object with arrays: `technical_skills`, `experience`, `soft_skills`, `education`, `certification` (use `[]` when none) |
| `status` | On **200**, **`success`** (schema allows `error` for future use) |
| `match_tier` | `strong_match` \| `moderate_match` \| `weak_match` \| `insufficient_data` |

Example:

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

## 4. Stack

- **Agent:** ADK (`root_agent` in `app/agents/resume_agent/`), invoked via Vertex AI Agent Engine.
- **Model:** Gemini (default `gemini-2.5-flash`, overridable via `GEMINI_MODEL`).
- **API:** FastAPI.
- **Deploy:** Container on Cloud Run; secrets via Secret Manager where applicable.

## 5. Production expectations

- **Stateless:** No DB; each request is an isolated analysis path (ADK may stream internally).
- **Observability:** Structured logging (e.g. Cloud Logging) for latency and errors.
- **Timeout:** Platform timeout above the app’s `REQUEST_TIMEOUT_SECONDS` (e.g. 60s on Cloud Run for long inputs).
- **Transport:** HTTPS (default on Cloud Run).

## 6. Phase 2 (out of MVP)

Strong/weak signals, suggested interview questions, round-specific tips.

## 7. Acceptance criteria

1. **Deploy:** Service reachable on a public HTTPS URL (e.g. `*.run.app`).
2. **API:** `POST /v1/analyze` with valid JSON including `user_id`, `resume_text`, and `jd_text` returns **200** with `match_score`, `gaps`, `status`, `match_tier` per §3.2.
3. **Repo:** Runnable locally with documented env and commands in the root `README.md`; dependencies declared in `pyproject.toml` (lockfile where used).
4. **Performance:** Typical responses within product targets (for example, under about 10 seconds on average under normal load).
