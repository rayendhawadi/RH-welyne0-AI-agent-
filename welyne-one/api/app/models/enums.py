"""
Enums partagés — notamment la machine à états des candidatures (spec §2.1).
"""
from enum import StrEnum


class ApplicationStatus(StrEnum):
    RECEIVED = "RECEIVED"
    PARSED = "PARSED"
    SCORED = "SCORED"
    SHORTLISTED = "SHORTLISTED"
    POOL = "POOL"
    DECLINE_PENDING = "DECLINE_PENDING"
    DECLINED = "DECLINED"
    PRESCREENING = "PRESCREENING"
    PRESCREENED = "PRESCREENED"
    PRESCREEN_INCOMPLETE = "PRESCREEN_INCOMPLETE"
    INTERVIEW_SCHEDULED = "INTERVIEW_SCHEDULED"
    INTERVIEWED = "INTERVIEWED"
    OFFER = "OFFER"
    HIRED = "HIRED"
    ONBOARDING = "ONBOARDING"
    NEEDS_ATTENTION = "NEEDS_ATTENTION"


# Transitions légales — utilisé par A0 pour rejeter toute transition illégale (spec §2.1, §6/A0)
LEGAL_TRANSITIONS: dict[ApplicationStatus, set[ApplicationStatus]] = {
    ApplicationStatus.RECEIVED: {ApplicationStatus.PARSED, ApplicationStatus.NEEDS_ATTENTION},
    ApplicationStatus.PARSED: {ApplicationStatus.SCORED, ApplicationStatus.NEEDS_ATTENTION},
    ApplicationStatus.SCORED: {
        ApplicationStatus.SHORTLISTED,
        ApplicationStatus.POOL,
        ApplicationStatus.DECLINE_PENDING,
    },
    ApplicationStatus.SHORTLISTED: {ApplicationStatus.PRESCREENING},
    ApplicationStatus.PRESCREENING: {
        ApplicationStatus.PRESCREENED,
        ApplicationStatus.PRESCREEN_INCOMPLETE,
    },
    ApplicationStatus.PRESCREENED: {ApplicationStatus.INTERVIEW_SCHEDULED},
    ApplicationStatus.INTERVIEW_SCHEDULED: {ApplicationStatus.INTERVIEWED},
    ApplicationStatus.INTERVIEWED: {
        ApplicationStatus.OFFER,
        ApplicationStatus.DECLINE_PENDING,
    },
    ApplicationStatus.OFFER: {ApplicationStatus.HIRED, ApplicationStatus.DECLINE_PENDING},
    ApplicationStatus.HIRED: {ApplicationStatus.ONBOARDING},
    ApplicationStatus.DECLINE_PENDING: {ApplicationStatus.DECLINED},  # validation recruteur requise
}


class DocumentKind(StrEnum):
    CV = "cv"
    LETTRE = "lettre"
    DIPLOME = "diplome"
    CIN = "cin"
    RIB = "rib"
    CONTRAT = "contrat"
    AUTRE = "autre"


class MessageChannel(StrEnum):
    WEB = "web"
    EMAIL = "email"
    WHATSAPP = "whatsapp"


class UserRole(StrEnum):
    ADMIN = "admin"
    RECRUTEUR = "recruteur"
    LECTEUR = "lecteur"


class Verdict(StrEnum):
    SHORTLIST = "SHORTLIST"
    POOL = "POOL"
    DECLINE_PENDING = "DECLINE_PENDING"
