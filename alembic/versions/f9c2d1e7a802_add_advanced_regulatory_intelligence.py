"""add advanced regulatory intelligence records

Revision ID: f9c2d1e7a802
Revises: e8b5c4d2f901
Create Date: 2026-12-31
"""

from typing import Sequence, Union
import sqlalchemy as sa
from alembic import op


revision: str = "f9c2d1e7a802"
down_revision: Union[str, Sequence[str], None] = "e8b5c4d2f901"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "regulatory_change_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.String(length=128), nullable=False),
        sa.Column("regulator", sa.String(length=128), nullable=False),
        sa.Column("jurisdiction", sa.String(length=128), nullable=True),
        sa.Column("original_document_id", sa.Uuid(), nullable=True),
        sa.Column("new_document_id", sa.Uuid(), nullable=True),
        sa.Column("diff_id", sa.String(length=128), nullable=True),
        sa.Column("change_category", sa.String(length=64), nullable=False),
        sa.Column("affected_provisions", sa.JSON(), nullable=False),
        sa.Column("impact_summary", sa.Text(), nullable=True),
        sa.Column("evidence_ids", sa.JSON(), nullable=False),
        sa.Column("status", sa.Enum("DETECTED", "VERIFIED", "HUMAN_REVIEW", "REJECTED", name="regulatory_change_status"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_regulatory_change_records_organization_id", "regulatory_change_records", ["organization_id"])
    op.create_index("ix_regulatory_change_records_status", "regulatory_change_records", ["status"])

    op.create_table(
        "compliance_assessments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.String(length=128), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("source_document_ids", sa.JSON(), nullable=False),
        sa.Column("status", sa.Enum("DRAFT", "IN_PROGRESS", "COMPLETED", "FAILED", "HUMAN_REVIEW", name="compliance_assessment_status"), nullable=False),
        sa.Column("findings", sa.JSON(), nullable=False),
        sa.Column("evidence_ids", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_compliance_assessments_organization_id", "compliance_assessments", ["organization_id"])
    op.create_index("ix_compliance_assessments_status", "compliance_assessments", ["status"])

    op.create_table(
        "remediation_actions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.String(length=128), nullable=False),
        sa.Column("finding_id", sa.String(length=128), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("assigned_department", sa.String(length=128), nullable=True),
        sa.Column("responsible_owner", sa.String(length=128), nullable=True),
        sa.Column("priority", sa.String(length=16), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("status", sa.Enum("OPEN", "ASSIGNED", "IN_PROGRESS", "WAITING_FOR_REVIEW", "COMPLETED", "REJECTED", "OVERDUE", name="remediation_status"), nullable=False),
        sa.Column("evidence_ids", sa.JSON(), nullable=False),
        sa.Column("reviewer_comments", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_remediation_actions_organization_id", "remediation_actions", ["organization_id"])
    op.create_index("ix_remediation_actions_status", "remediation_actions", ["status"])

    op.create_table(
        "regulatory_intelligence_reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.String(length=128), nullable=False),
        sa.Column("report_type", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("status", sa.Enum("DRAFT", "PENDING_REVIEW", "APPROVED", "REJECTED", "PUBLISHED", name="report_status"), nullable=False),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("content", sa.JSON(), nullable=False),
        sa.Column("evidence_ids", sa.JSON(), nullable=False),
        sa.Column("approval_history", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_regulatory_intelligence_reports_organization_id", "regulatory_intelligence_reports", ["organization_id"])
    op.create_index("ix_regulatory_intelligence_reports_status", "regulatory_intelligence_reports", ["status"])

    op.create_table(
        "regulatory_alerts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.String(length=128), nullable=False),
        sa.Column("category", sa.String(length=64), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("impact_explanation", sa.Text(), nullable=False),
        sa.Column("priority", sa.String(length=16), nullable=False),
        sa.Column("status", sa.Enum("NEW", "ACKNOWLEDGED", "UNDER_REVIEW", "ACTION_REQUIRED", "RESOLVED", "DISMISSED", name="regulatory_alert_status"), nullable=False),
        sa.Column("evidence_ids", sa.JSON(), nullable=False),
        sa.Column("assigned_to", sa.String(length=128), nullable=True),
        sa.Column("audit_history", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_regulatory_alerts_organization_id", "regulatory_alerts", ["organization_id"])
    op.create_index("ix_regulatory_alerts_status", "regulatory_alerts", ["status"])


def downgrade() -> None:
    for table in (
        "regulatory_alerts",
        "regulatory_intelligence_reports",
        "remediation_actions",
        "compliance_assessments",
        "regulatory_change_records",
    ):
        op.drop_table(table)
