"""ADK root agent for resume gap analysis.

Loaded by `adk web ./app/agents` (expects `root_agent` in each agent subfolder).
"""

import os

from dotenv import load_dotenv
from google.adk.agents import Agent

load_dotenv()

from .prompts import SYSTEM_INSTRUCTION

_DEFAULT_MODEL = "gemini-2.5-flash"

root_agent = Agent(
    model=os.environ.get("GEMINI_MODEL", _DEFAULT_MODEL),
    name="resume_agent",
    description=(
        "An agent that performs gap analysis between a resume and a job description."
    ),
    instruction=SYSTEM_INSTRUCTION,
)
