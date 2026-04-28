# Resume Analysis Agent — Project Brief (MVP)

## Overview

Resume Analysis Agent is a small API service that compares a candidate resume with a target job description and returns structured gap insights for interview preparation.

- Deployment target: Google Cloud Run
- Runtime shape: stateless HTTP API
- Primary API: `POST /v1/analyze`

## Problem

Candidates and interviewers often need a fast way to identify where a profile does not meet a role's expectations. Manual comparison is slow and inconsistent.

This project provides a simple machine-assisted analysis that highlights missing areas in skills and experience.

## Users

- Candidate: understand weaknesses before applying or interviewing
- Interviewer: guide discussion toward likely risk areas

## MVP scope

The MVP includes one core analysis flow:

- Accept plain-text `resume_text` and `jd_text` plus `user_id`
- Generate:
  - `match_score` (0 to 100)
  - `match_tier` (`strong_match`, `moderate_match`, `weak_match`, `insufficient_data`)
  - `gaps` grouped into:
    - `technical_skills`
    - `experience`
    - `soft_skills`
    - `education`
    - `certification`
- Return `status` as `success` for successful responses

Detailed request/response shape, validation, and error handling live in [`api_contract.md`](api_contract.md).

## Technical baseline

- API framework: FastAPI
- Analysis engine: ADK agent on Vertex AI Agent Engine
- Default model: `gemini-2.5-flash` (configurable via `GEMINI_MODEL`)

## Non-goals (MVP)

- File parsing for PDF/DOCX uploads
- Historical storage or user profile persistence
- Interview question generation and coaching workflows

## Success criteria

1. Service is reachable over HTTPS in Cloud Run.
2. `POST /v1/analyze` returns the expected analysis fields for valid input.
3. Local run and environment setup are documented in [`README.md`](../README.md).
4. API behavior is documented in [`api_contract.md`](api_contract.md) and matches implementation.
