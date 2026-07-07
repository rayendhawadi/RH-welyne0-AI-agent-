"""
JobSpec — sortie structurée de l'agent A1 (création & publication d'offres, spec §6/A1).
"""
from pydantic import BaseModel, Field


class Weights(BaseModel):
    """Pondérations par critère de scoring — éditables par le recruteur (curseurs dans A1)."""

    experience_fit: int = Field(default=30, ge=0, le=100)
    skills_fit: int = Field(default=30, ge=0, le=100)
    education_fit: int = Field(default=20, ge=0, le=100)
    sector_context_fit: int = Field(default=20, ge=0, le=100)


class JobSpec(BaseModel):
    title: str
    missions: list[str] = Field(default_factory=list)
    must_have: list[str] = Field(default_factory=list, description="Indispensables")
    nice_to_have: list[str] = Field(default_factory=list, description="Atouts")
    seniority: str
    languages: list[str] = Field(default_factory=list)
    location: str | None = None
    salary_range: str | None = None
    # Critères éliminatoires — pilotent les filtres durs de A4 (spec §6/A1, §6/A4)
    hard_filters: list[str] = Field(default_factory=list)
    weights: Weights = Field(default_factory=Weights)
