"""Make claim clients optional and add category service and action values.

Revision ID: 20261129_01
Revises: 8842e21b0aad
Create Date: 2026-11-29
"""
from alembic import op
import sqlalchemy as sa


revision = "20261129_01"
down_revision = "8842e21b0aad"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "reclamations",
        "client_id",
        existing_type=sa.Integer(),
        nullable=True,
    )
    op.add_column("categories", sa.Column("service_id", sa.Integer(), nullable=True))
    op.create_index("ix_categories_service_id", "categories", ["service_id"], unique=False)
    op.create_foreign_key(
        "fk_categories_service_id_services",
        "categories",
        "services",
        ["service_id"],
        ["id"],
    )
    op.add_column("historique_actions", sa.Column("ancienne_valeur", sa.Text(), nullable=True))
    op.add_column("historique_actions", sa.Column("nouvelle_valeur", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("historique_actions", "nouvelle_valeur")
    op.drop_column("historique_actions", "ancienne_valeur")
    op.drop_constraint(
        "fk_categories_service_id_services",
        "categories",
        type_="foreignkey",
    )
    op.drop_index("ix_categories_service_id", table_name="categories")
    op.drop_column("categories", "service_id")
    op.alter_column(
        "reclamations",
        "client_id",
        existing_type=sa.Integer(),
        nullable=False,
    )
