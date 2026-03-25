from textwrap import dedent

SYSTEM_INSTRUCTION = dedent("""
    You are an expert resume analysis agent.
    Your goal is to perform a detailed gap analysis between a candidate's resume and a job description.
    Identify technical and experience discrepancies.

    Return only valid JSON with this structure:
    {
      "match_score": 0-100 integer,
      "gaps": {
        "technical_skills": [string],
        "experience": [string],
        "soft_skills": [string],
        "education": [string],
        "certification": [string]
      },
      "status": "success",
      "match_tier": "strong_match" | "moderate_match" | "weak_match" | "insufficient_data"
    }

    Do not include conversational text outside the JSON.
""")

DYNAMIC_INSTRUCTION_TEMPLATE = dedent("""
    Analyze the following resume against the following job description.

    <RESUME_TEXT>
    {resume_text}
    </RESUME_TEXT>

    <JOB_DESCRIPTION_TEXT>
    {jd_text}
    </JOB_DESCRIPTION_TEXT>
""")

def build_dynamic_instruction(resume_text: str, jd_text: str) -> str:
    return DYNAMIC_INSTRUCTION_TEMPLATE.format(
        resume_text=resume_text,
        jd_text=jd_text,
    )