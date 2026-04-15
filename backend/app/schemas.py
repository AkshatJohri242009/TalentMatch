from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class CandidateCreate(BaseModel):
    name: str
    email: Optional[str] = None
    location: str = "Unknown"
    years_experience: float = 0
    education: str = ""
    role_title: str = ""
    skills: List[str] = Field(default_factory=list)
    experience_summary: str = ""


class JobInput(BaseModel):
    title: str
    description: str
    required_skills: List[str] = Field(default_factory=list)
    min_experience: float = 0
    education_level: str = ""


class SearchQuery(BaseModel):
    keyword: Optional[str] = None
    semantic_query: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    min_experience: Optional[float] = None
    location: Optional[str] = None
    top_k: int = 10

    @field_validator("top_k")
    @classmethod
    def validate_top_k(cls, value: int) -> int:
        if value <= 0:
            return 10
        return min(value, 50)


class MatchRequest(BaseModel):
    candidate_id: int
    job: JobInput


class MatchResponse(BaseModel):
    candidate_id: int
    candidate_name: str
    match_percentage: float
    explanation: str
    skill_overlap: List[str]
    experience_summary: str
    last_updated: Optional[datetime] = None
