"""add mensagens atendimento

Revision ID: 20260519_0004
Revises: 20260519_0003
Create Date: 2026-05-19

"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "20260519_0004"
down_revision = "20260519_0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "mensagens_atendimento",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("atendimento_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("mensagem", sa.String(), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False, server_default="OBSERVACAO"),
        sa.Column("criado_por_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["atendimento_id"], ["atendimentos.id"]),
        sa.ForeignKeyConstraint(["criado_por_id"], ["usuarios.id"]),
    )


def downgrade() -> None:
    op.drop_table("mensagens_atendimento")

