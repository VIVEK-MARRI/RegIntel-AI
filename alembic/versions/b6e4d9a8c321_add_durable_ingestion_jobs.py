"""add durable ingestion jobs and tenant-scoped document checksums

Revision ID: b6e4d9a8c321
Revises: 5d3f8a1c2b90
Create Date: 2026-12-31
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "b6e4d9a8c321"
down_revision: Union[str, Sequence[str], None] = "5d3f8a1c2b90"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "ingestion_jobs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("document_id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.String(length=128), nullable=False),
        sa.Column("idempotency_key", sa.String(length=128), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "QUEUED",
                "VALIDATING",
                "STORING",
                "PROCESSING",
                "EXTRACTING",
                "OCR",
                "NORMALIZING",
                "CHUNKING",
                "EMBEDDING",
                "INDEXING",
                "VALIDATING_OUTPUT",
                "COMPLETED",
                "FAILED",
                "CANCELLED",
                name="ingestion_job_status",
            ),
            nullable=False,
        ),
        sa.Column("progress_percentage", sa.Integer(), nullable=False),
        sa.Column("attempt_count", sa.Integer(), nullable=False),
        sa.Column("max_attempts", sa.Integer(), nullable=False),
        sa.Column("worker_identity", sa.String(length=255), nullable=True),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("error_description", sa.Text(), nullable=True),
        sa.Column("retry_available", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("heartbeat_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
    )
    op.create_index("ix_ingestion_jobs_document_id", "ingestion_jobs", ["document_id"])
    op.create_index("ix_ingestion_jobs_organization_id", "ingestion_jobs", ["organization_id"])
    op.create_index("ix_ingestion_jobs_status", "ingestion_jobs", ["status"])
    op.create_index("ix_ingestion_jobs_idempotency_key", "ingestion_jobs", ["idempotency_key"])

    bind = op.get_bind()
    if bind.dialect.name == "sqlite":
        with op.batch_alter_table("documents") as batch_op:
            batch_op.alter_column("checksum", existing_type=sa.String(length=64), unique=False)
    else:
        op.drop_constraint("documents_checksum_key", "documents", type_="unique")
    op.create_index("ix_documents_checksum", "documents", ["checksum"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_ingestion_jobs_idempotency_key", table_name="ingestion_jobs")
    op.drop_index("ix_ingestion_jobs_status", table_name="ingestion_jobs")
    op.drop_index("ix_ingestion_jobs_organization_id", table_name="ingestion_jobs")
    op.drop_index("ix_ingestion_jobs_document_id", table_name="ingestion_jobs")
    op.drop_table("ingestion_jobs")
    op.drop_index("ix_documents_checksum", table_name="documents")
    op.create_unique_constraint("documents_checksum_key", "documents", ["checksum"])
