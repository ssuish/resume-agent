import logging
import re

from google.cloud import aiplatform
from google.auth import default as google_auth_default
import json

from vertexai.agent_engines import AdkApp

from app.schemas import AnalyzeResponse
from app.config import Settings
from app.agents.resume_agent.agent import root_agent
from app.agents.resume_agent.prompts import build_dynamic_instruction

logger = logging.getLogger(__name__)


class GapAnalyzer:
    """Agent for performing gap analysis using Google Gemini via Vertex AI."""

    def __init__(self, settings: Settings):
        self.settings = settings
        credentials, project = google_auth_default()
        aiplatform.init(
            project=self.settings.vertex_project_id or project,
            location=self.settings.vertex_location,
            credentials=credentials,
        )

        self.app = AdkApp(agent=root_agent)

    async def analyze(
        self, user_id: str, resume_text: str, jd_text: str
    ) -> AnalyzeResponse:
        prompt = build_dynamic_instruction(resume_text=resume_text, jd_text=jd_text)

        try:
            response_text = ""
            received_agent_response = False

            async for event in self.app.async_stream_query(
                user_id=user_id, message=prompt
            ):
                if event.get("author") != "resume_agent":
                    continue

                content = event.get("content", {})
                parts = content.get("parts", [])

                for part in parts:
                    if isinstance(part, dict) and "text" in part:
                        response_text += part["text"]
                        received_agent_response = True

            if not received_agent_response or not response_text.strip():
                raise RuntimeError("No response received from model")

            cleaned = response_text.strip()
            cleaned = re.sub(
                r"^```json\s*|\s*```$", "", cleaned, flags=re.IGNORECASE
            ).strip()

            if not cleaned.startswith("{"):
                m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
                if m:
                    cleaned = m.group(0)

            analysis_data = json.loads(cleaned)

            return AnalyzeResponse.model_validate(analysis_data)
        except json.JSONDecodeError as e:
            raise RuntimeError("invalid_model_output") from e
        except Exception as e:
            logger.exception("Unhandled analyzer error")
            raise
