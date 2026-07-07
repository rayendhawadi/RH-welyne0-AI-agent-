"""
Importer tous les modèles ici pour que Alembic (autogenerate) et
Base.metadata les voient tous.
"""
from app.models.core import Application, Candidate, Job, User  # noqa: F401
from app.models.document import CandidateProfile, Document  # noqa: F401
from app.models.engagement import (  # noqa: F401
    Conversation,
    Interview,
    MessageLog,
    OnboardingTask,
)
from app.models.score import Score  # noqa: F401
from app.models.system import AuditLog, Embedding, PromptVersion  # noqa: F401
