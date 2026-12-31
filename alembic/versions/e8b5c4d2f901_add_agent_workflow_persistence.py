"""add durable agent workflow persistence

Revision ID: e8b5c4d2f901
Revises: d7f4a2c8e991
Create Date: 2026-12-31
"""

from typing import Sequence, Union
import sqlalchemy as sa
from alembic import op


revision: str = "e8b5c4d2f901"
down_revision: Union[str, Sequence[str], None] = "d7f4a2c8e991"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "agent_workflows",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.String(length=128), nullable=False),
        sa.Column("user_id", sa.String(length=128), nullable=True),
        sa.Column("workflow_type", sa.String(length=64), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "PLANNED",
                "QUEUED",
                "RUNNING",
                "COMPLETED",
                "FAILED",
                "WAITING_FOR_REVIEW",
                "CANCELLED",
                name="agent_workflow_status",
            ),
            nullable=False,
        ),
        sa.Column("current_stage", sa.String(length=64), nullable=True),
        sa.Column("plan", sa.JSON(), nullable=False),
        sa.Column("artifacts", sa.JSON(), nullable=False),
        sa.Column("checkpoints", sa.JSON(), nullable=False),
        sa.Column("retry_count", sa.Integer(), nullable=False),
        sa.Column("error_code", sa.String(length=64), nullable=True),
        sa.Column("error_description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_agent_workflows_organization_id", "agent_workflows", ["organization_id"])
    op.create_index("ix_agent_workflows_status", "agent_workflows", ["status"])


def downgrade() -> None:
    op.drop_index("ix_agent_workflows_status", table_name="agent_workflows")
    op.drop_index("ix_agent_workflows_organization_id", table_name="agent_workflows")
    op.drop_table("agent_workflows")
