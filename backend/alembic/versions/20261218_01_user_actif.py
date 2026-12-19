"""Add user active state.

Revision ID: 20261218_01
Revises: 20261129_01
Create Date: 2026-12-18
"""
from alembic import op
import sqlalchemy as sa


revision = "20261218_01"
down_revision = "20261129_01"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("actif", sa.Boolean(), server_default=sa.true(), nullable=False),
    )


def downgrade() -> None:
    op.drop_column("users", "actif")
