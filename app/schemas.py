from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field, ValidationInfo, field_validator

from app.config import get_settings


class OutcomeStatus(StrEnum):
    SUCCESS = "success"
    ERROR = "error"


class MatchTier(StrEnum):
    STRONG_MATCH = "strong_match"
    MODERATE_MATCH = "moderate_match"
    WEAK_MATCH = "weak_match"
    INSUFFICIENT_DATA = "insufficient_data"


class AnalyzeRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    resume_text: str = Field(..., min_length=1)
    jd_text: str = Field(..., min_length=1)

    @field_validator("resume_text", "jd_text")
    @classmethod
    def validate_text_length(cls, value: str, info: ValidationInfo) -> str:
        limit = get_settings().input_text_char_limit
        if len(value) > limit:
            raise ValueError(f"{info.field_name} exceeds maximum length of {limit}")
        return value


class Gaps(BaseModel):
    technical_skills: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)

    # Optional sections
    soft_skills: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    certification: list[str] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    match_score: int = Field(..., ge=0, le=100)
    gaps: Gaps
    status: Literal[OutcomeStatus.SUCCESS]
    match_tier: MatchTier


class HealthResponse(BaseModel):
    status: str = Field(..., pattern="^ok$")

