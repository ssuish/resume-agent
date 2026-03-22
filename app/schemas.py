from pydantic import BaseModel, Field
from enum import StrEnum

class Status(StrEnum):
    STRONG_MATCH = "strong_match"
    MODERATE_MATCH = "moderate_match"
    WEAK_MATCH = "weak_match"
    INSUFFICIENT_DATA = "insufficient_data"

class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=1)
    jd_text: str = Field(..., min_length=1)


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
    status: Status
