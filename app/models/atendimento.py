from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class Atendimento(SQLModel, table=True):
    __tablename__ = "atendimentos"

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    lead_id: UUID = Field(foreign_key="leads.id")
    imovel_id: UUID = Field(foreign_key="imoveis.id")
    responsavel_id: UUID = Field(foreign_key="usuarios.id")

    status: str = "NOVO_LEAD"
    observacao: Optional[str] = None
    data_ultimo_contato: Optional[datetime] = None

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = None

