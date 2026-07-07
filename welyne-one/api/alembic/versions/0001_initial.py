"""schema initial — tables coeur du spec §4

Revision ID: 0001
Revises:
Create Date: 2026-07-07

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql as pg

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')

    op.create_table(
        "users",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="lecteur"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "jobs",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("status", sa.String(30), nullable=False, server_default="draft"),
        sa.Column("job_spec", pg.JSONB, nullable=False, server_default="{}"),
        sa.Column("weights", pg.JSONB, nullable=False, server_default="{}"),
        sa.Column("created_by", pg.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "candidates",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(50), nullable=True),
        sa.Column("links", pg.JSONB, nullable=False, server_default="[]"),
        sa.Column("pii_masked_key", sa.String(128), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_candidates_email", "candidates", ["email"])
    op.create_index("ix_candidates_phone", "candidates", ["phone"])
    op.create_index("ix_candidates_pii_masked_key", "candidates", ["pii_masked_key"])

    op.create_table(
        "applications",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("job_id", pg.UUID(as_uuid=True), sa.ForeignKey("jobs.id"), nullable=False),
        sa.Column(
            "candidate_id", pg.UUID(as_uuid=True), sa.ForeignKey("candidates.id"), nullable=False
        ),
        sa.Column("status", sa.String(30), nullable=False, server_default="RECEIVED"),
        sa.Column("source", sa.String(50), nullable=False, server_default="direct"),
        sa.Column("stage_history", pg.JSONB, nullable=False, server_default="[]"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_applications_status", "applications", ["status"])

    op.create_table(
        "documents",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "application_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("applications.id"),
            nullable=False,
        ),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column("storage_path", sa.String(500), nullable=False),
        sa.Column("mime", sa.String(100), nullable=False),
        sa.Column("ocr_used", sa.Boolean, nullable=False, server_default=sa.false()),
        sa.Column("raw_text", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "candidate_profiles",
        sa.Column(
            "application_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("applications.id"),
            primary_key=True,
        ),
        sa.Column("profile", pg.JSONB, nullable=False),
        sa.Column("language", sa.String(5), nullable=False, server_default="fr"),
        sa.Column("parser_version", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "scores",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "application_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("applications.id"),
            nullable=False,
        ),
        sa.Column("total", sa.Integer, nullable=False),
        sa.Column("subscores", pg.JSONB, nullable=False),
        sa.Column("verdict", sa.String(20), nullable=False),
        sa.Column("justification", sa.Text, nullable=False),
        sa.Column("evidence", pg.JSONB, nullable=False, server_default="[]"),
        sa.Column("model", sa.String(100), nullable=False),
        sa.Column("prompt_version", sa.String(50), nullable=False),
        sa.Column("run_seed", sa.Integer, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_scores_application_id", "scores", ["application_id"])

    op.create_table(
        "conversations",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "application_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("applications.id"),
            nullable=False,
        ),
        sa.Column("channel", sa.String(20), nullable=False),
        sa.Column("transcript", pg.JSONB, nullable=False, server_default="[]"),
        sa.Column("extracted", pg.JSONB, nullable=False, server_default="{}"),
        sa.Column("consent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_conversations_application_id", "conversations", ["application_id"])

    op.create_table(
        "interviews",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "application_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("applications.id"),
            nullable=False,
        ),
        sa.Column("slot_start", sa.DateTime(timezone=True), nullable=False),
        sa.Column("slot_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("calendar_ref", sa.String(255), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="proposed"),
    )
    op.create_index("ix_interviews_application_id", "interviews", ["application_id"])

    op.create_table(
        "message_log",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "application_id", pg.UUID(as_uuid=True), sa.ForeignKey("applications.id"), nullable=True
        ),
        sa.Column("to", sa.String(255), nullable=False),
        sa.Column("channel", sa.String(20), nullable=False),
        sa.Column("template_id", sa.String(100), nullable=False),
        sa.Column("rendered_body", sa.Text, nullable=False),
        sa.Column("status", sa.String(30), nullable=False, server_default="queued"),
        sa.Column("validated_by", pg.UUID(as_uuid=True), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_message_log_application_id", "message_log", ["application_id"])

    op.create_table(
        "onboarding_tasks",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "application_id",
            pg.UUID(as_uuid=True),
            sa.ForeignKey("applications.id"),
            nullable=False,
        ),
        sa.Column("task", sa.String(255), nullable=False),
        sa.Column("owner", sa.String(100), nullable=False),
        sa.Column("due_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="pending"),
        sa.Column("doc_path", sa.String(500), nullable=True),
    )
    op.create_index("ix_onboarding_tasks_application_id", "onboarding_tasks", ["application_id"])

    op.create_table(
        "prompt_versions",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("agent", sa.String(10), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("version", sa.String(20), nullable=False),
        sa.Column("template", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_prompt_versions_agent", "prompt_versions", ["agent"])

    op.create_table(
        "audit_log",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("entity", sa.String(50), nullable=False),
        sa.Column("entity_id", pg.UUID(as_uuid=True), nullable=False),
        sa.Column("action", sa.String(100), nullable=False),
        sa.Column("actor", sa.String(100), nullable=False),
        sa.Column("payload", pg.JSONB, nullable=False, server_default="{}"),
        sa.Column("at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_audit_log_entity", "audit_log", ["entity"])
    op.create_index("ix_audit_log_entity_id", "audit_log", ["entity_id"])

    op.create_table(
        "embeddings",
        sa.Column("id", pg.UUID(as_uuid=True), primary_key=True),
        sa.Column("owner_type", sa.String(30), nullable=False),
        sa.Column("owner_id", pg.UUID(as_uuid=True), nullable=False),
        sa.Column("section", sa.String(100), nullable=False),
        sa.Column("vector", Vector(1024), nullable=False),
    )
    op.create_index("ix_embeddings_owner_type", "embeddings", ["owner_type"])
    op.create_index("ix_embeddings_owner_id", "embeddings", ["owner_id"])


def downgrade() -> None:
    op.drop_table("embeddings")
    op.drop_table("audit_log")
    op.drop_table("prompt_versions")
    op.drop_table("onboarding_tasks")
    op.drop_table("message_log")
    op.drop_table("interviews")
    op.drop_table("conversations")
    op.drop_table("scores")
    op.drop_table("candidate_profiles")
    op.drop_table("documents")
    op.drop_table("applications")
    op.drop_table("candidates")
    op.drop_table("jobs")
    op.drop_table("users")
