# Resume Analysis Agent

## **1. Project Overview**
* **Goal:** Deploy a stateless AI agent that performs a targeted Gap Analysis between a candidate's resume and a job description (JD).
* **Primary Task:** Identifying technical and experience discrepancies to aid interview prep.
* **Timeline:** 1 Week (Development to Production).
* **Platform:** Google Cloud Run.

---

## **2. User Stories**
* **As a candidate,** I want to paste my resume and a target JD into an endpoint so that I can see exactly where my profile falls short.
* **As an interviewer,** I want a structured JSON response of these gaps so I can focus my questions on the candidate's weak areas.

---

## **3. Functional Requirements**

### **3.1 Core Task: Gap Analysis**
The agent must accept two string inputs and return a structured analysis.

**HTTP (MVP):** `POST` with `Content-Type: application/json` and a body containing:

| Field | Description |
| :--- | :--- |
| `resume_text` | Required. Candidate resume as plain text. |
| `jd_text` | Required. Target job description as plain text. |

Validation and size limits match the deployed API (see `docs/api_contract.md` / OpenAPI).

| Feature | Description |
| :--- | :--- |
| **Input Processing** | Accept unstructured text via POST request. No complex PDF/Docx parsing (out of scope). |
| **Skill Identification** | Identify hard skills (languages, frameworks, tools) mentioned in the JD but missing in the resume. |
| **Seniority Check** | Compare years of experience or title levels (e.g., JD asks for "Senior," Resume shows "Junior"). |
| **Match Scoring** | Provide a calculated match percentage (0-100%) based on the gap. |

### **3.2 Response Format**
On **`200 OK`**, the endpoint **must** return a JSON object whose top-level keys match the API schema (same order as in OpenAPI / `AnalyzeResponse`):

* **`match_score`** — Integer **0–100** inclusive.
* **`gaps`** — Object with **exactly** these array keys (each value is a list of strings; use `[]` when none): `technical_skills`, `experience`, `soft_skills`, `education`, `certification`.
* **`status`** — Request outcome. On **`200 OK`**, this is always **`success`** (including when inputs are too sparse to score meaningfully; see `match_tier`). The API schema also allows **`error`** for forward compatibility; MVP responses use **`success`** on success HTTP responses only—failures use non-2xx HTTP status codes.
* **`match_tier`** — Qualitative match level: `strong_match`, `moderate_match`, `weak_match`, or `insufficient_data`.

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

---

## **4. Technical Stack**
* **Framework:** **Agent Development Kit (ADK)** for agent logic and orchestration.
* **Model:** **Gemini 2.5 Flash** (Optimized for speed and long-context text analysis).
* **Backend:** **FastAPI** (Python) to wrap the ADK agent for HTTP access.
* **Deployment:** **Docker** containerized image hosted on **Google Cloud Run**.
* **Secrets:** Google Cloud Secret Manager for the Gemini API Key.

---

## **5. Production-Ready Standards**
* **Statelessness:** No database required. Every request is a fresh inference.
* **Observability:** Implement basic structured logging (using `google-cloud-logging`) to track request latency and model errors.
* **Timeout Handling:** Cloud Run timeout set to **60s** to account for Gemini's processing time on long resumes.
* **Security:** Ensure the endpoint is accessible via HTTPS (default on Cloud Run).

---

## **6. Extensibility (Phase 2)**
*These are documented but not part of the MVP for the 7-day sprint.*
* **Strong/Weak Signals:** Identify "green flags" and "red flags" from the text.
* **Critical Questions:** Generate 3 high-impact questions the candidate should prepare for.
* **Round-Specific Suggestions:** Categorize advice into Initial, Technical, and Final rounds.

---

## **7. Acceptance Criteria**
1.  **Deployment:** Accessible via a public `.a.run.app` URL.
2.  **Functionality:** Sending a `POST` with JSON `resume_text` and `jd_text` returns **200 OK** with the gap-analysis JSON (`match_score`, `gaps`, `status`, `match_tier` per §3.2).
3.  **Code Quality:** Repository contains a `Dockerfile`, `requirements.txt`, and clear `README.md`.
4.  **Speed:** Average response time under 10 seconds.