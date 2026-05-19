"""add imoveis

Revision ID: 20260519_0002
Revises: 20260519_0001
Create Date: 2026-05-19

"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = "20260519_0002"
down_revision = "20260519_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "imoveis",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("titulo", sa.String(), nullable=False),
        sa.Column("tipo", sa.String(), nullable=False),
        sa.Column("cidade", sa.String(), nullable=False),
        sa.Column("bairro", sa.String(), nullable=False),
        sa.Column("preco", sa.Float(), nullable=False),
        sa.Column("descricao", sa.String(), nullable=True),
        sa.Column("status", sa.String(), nullable=False, server_default="DISPONIVEL"),
        sa.Column("quartos", sa.Integer(), nullable=False),
        sa.Column("banheiros", sa.Integer(), nullable=False),
        sa.Column("vagas_garagem", sa.Integer(), nullable=False),
        sa.Column("area", sa.Float(), nullable=False),
        sa.Column("imagem_principal", sa.String(), nullable=True),
        sa.Column("nome_proprietario", sa.String(), nullable=False),
        sa.Column("telefone_proprietario", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("imoveis")

