"""
CandidateProfile — Annexe A de la spec. Toute sortie LLM de l'agent A3 doit valider
ce schéma ; en cas d'échec : une tentative de réparation, puis rejet (spec §3).
"""
from typing import Literal

from pydantic import BaseModel, Field


class EvidenceSpan(BaseModel):
    page: int
    text: str


class Experience(BaseModel):
    title: str
    company: str
    start: str = Field(description="Format AAAA-MM")
    end: str = Field(description="Format AAAA-MM ou 'present'")
    duration_months: int
    description: str
    evidence_span: EvidenceSpan


class Education(BaseModel):
    degree: str
    field: str
    institution: str
    year: int | None = None


class Skill(BaseModel):
    raw: str
    normalized: str | None = None
    level: Literal["basic", "good", "expert"] | None = None


class Language(BaseModel):
    lang: str
    level: str


class Identity(BaseModel):
    full_name: str
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    links: list[str] = Field(default_factory=list)


class CandidateProfile(BaseModel):
    identity: Identity
    experiences: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    skills: list[Skill] = Field(default_factory=list)
    languages: list[Language] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    # Calculé en code (pas par le LLM) — voir worker/graphs/a3_parsing.py
    total_experience_months: int = 0
    detected_language: Literal["fr", "en", "ar"]
    parser_version: str
