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
The agent must accept two string inputs (`resume_text`, `jd_text`) and return a structured analysis.

| Feature | Description |
| :--- | :--- |
| **Input Processing** | Accept unstructured text via POST request. No complex PDF/Docx parsing (out of scope). |
| **Skill Identification** | Identify hard skills (languages, frameworks, tools) mentioned in the JD but missing in the resume. |
| **Seniority Check** | Compare years of experience or title levels (e.g., JD asks for "Senior," Resume shows "Junior"). |
| **Match Scoring** | Provide a calculated match percentage (0-100%) based on the gap. |

### **3.2 Response Format**
The endpoint **must** return a valid JSON object.

* **`status`** — Outcome of the analysis for this request. On **`200 OK`**, this is always **`success`** (including when inputs are too sparse to score meaningfully; see `match_tier`).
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
2.  **Functionality:** Sending a POST request with resume and JD text returns a 200 OK with the Gap Analysis JSON.
3.  **Code Quality:** Repository contains a `Dockerfile`, `requirements.txt`, and clear `README.md`.
4.  **Speed:** Average response time under 10 seconds.