"""
ScoreCard — Annexe B de la spec. Sortie du juge LLM de l'agent A4, validée avant stockage.
"""
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class SubScores(BaseModel):
    experience_fit: int = Field(ge=0, le=30)
    skills_fit: int = Field(ge=0, le=30)
    education_fit: int = Field(ge=0, le=20)
    sector_context_fit: int = Field(ge=0, le=20)


class Evidence(BaseModel):
    subscore: str
    quote: str
    page: int


class ScoreCard(BaseModel):
    subscores: SubScores
    total: int = Field(ge=0, le=100)
    verdict: Literal["SHORTLIST", "POOL", "DECLINE_PENDING"]
    hard_filter_failures: list[str] = Field(default_factory=list)
    justification: str = Field(description="4-6 phrases, professionnel, cite les preuves")
    evidence: list[Evidence] = Field(default_factory=list)
    model: str
    prompt_version: str
    run_seed: int

    @field_validator("total")
    @classmethod
    def total_matches_subscores(cls, v: int, info) -> int:
        # Garde-fou de cohérence — le total doit être la somme des sous-scores (spec Annexe B).
        subscores = info.data.get("subscores")
        if subscores is not None:
            expected = (
                subscores.experience_fit
                + subscores.skills_fit
                + subscores.education_fit
                + subscores.sector_context_fit
            )
            if v != expected:
                raise ValueError(f"total ({v}) != somme des sous-scores ({expected})")
        return v
