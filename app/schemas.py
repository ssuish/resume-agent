from pydantic import BaseModel, Field
from enum import Enum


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
    status: str
