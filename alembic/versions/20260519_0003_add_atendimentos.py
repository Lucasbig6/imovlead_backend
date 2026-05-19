"""add atendimentos

Revision ID: 20260519_0003
Revises: 20260519_0002
Create Date: 2026-05-19

"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "20260519_0003"
down_revision = "20260519_0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "atendimentos",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("imovel_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("responsavel_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="NOVO_LEAD"),
        sa.Column("observacao", sa.String(), nullable=True),
        sa.Column("data_ultimo_contato", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"]),
        sa.ForeignKeyConstraint(["imovel_id"], ["imoveis.id"]),
        sa.ForeignKeyConstraint(["responsavel_id"], ["usuarios.id"]),
    )


def downgrade() -> None:
    op.drop_table("atendimentos")

