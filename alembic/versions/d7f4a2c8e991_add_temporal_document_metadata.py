"""add temporal regulatory document metadata

Revision ID: d7f4a2c8e991
Revises: b6e4d9a8c321
Create Date: 2026-12-31
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "d7f4a2c8e991"
down_revision: Union[str, Sequence[str], None] = "b6e4d9a8c321"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("documents", sa.Column("effective_date", sa.Date(), nullable=True))
    op.add_column("documents", sa.Column("expiry_date", sa.Date(), nullable=True))
    op.add_column("documents", sa.Column("amendment_date", sa.Date(), nullable=True))
    op.add_column("documents", sa.Column("repeal_date", sa.Date(), nullable=True))
    op.add_column("documents", sa.Column("supersession_date", sa.Date(), nullable=True))
    op.add_column("documents", sa.Column("jurisdiction", sa.String(length=128), nullable=True))
    op.create_index("ix_documents_effective_date", "documents", ["effective_date"])
    op.create_index("ix_documents_expiry_date", "documents", ["expiry_date"])


def downgrade() -> None:
    op.drop_index("ix_documents_expiry_date", table_name="documents")
    op.drop_index("ix_documents_effective_date", table_name="documents")
    op.drop_column("documents", "jurisdiction")
    op.drop_column("documents", "supersession_date")
    op.drop_column("documents", "repeal_date")
    op.drop_column("documents", "amendment_date")
    op.drop_column("documents", "expiry_date")
    op.drop_column("documents", "effective_date")
