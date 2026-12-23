
from pydantic import BaseModel, Field


class ResumeAnalysis(BaseModel):
    candidate_name: str | None = None

    score: int = Field(ge=0, le=100)

    matched_skills: list[str] = Field(
        default_factory=list
    )

    missing_skills: list[str] = Field(
        default_factory=list
    )

    reasoning: str


class AnalysisResponse(BaseModel):
    candidate_name: str | None = None
    score: int
    matched_skills: list[str]
    missing_skills: list[str]
    reasoning: str
    token_usage: dict
    estimated_cost_usd: float
    request_id: str
