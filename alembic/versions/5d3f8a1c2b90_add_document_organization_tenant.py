"""add document organization tenant

Revision ID: 5d3f8a1c2b90
Revises: 99ef2d3f1ae0
Create Date: 2026-12-30

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "5d3f8a1c2b90"
down_revision: Union[str, Sequence[str], None] = "c4d9e2f7a106"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "documents",
        sa.Column(
            "organization_id",
            sa.String(length=128),
            nullable=False,
            server_default="default",
        ),
    )
    op.create_index(
        "ix_documents_organization_id",
        "documents",
        ["organization_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_documents_organization_id", table_name="documents")
    op.drop_column("documents", "organization_id")
