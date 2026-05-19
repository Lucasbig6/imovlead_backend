from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class MensagemAtendimento(SQLModel, table=True):
    __tablename__ = "mensagens_atendimento"

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    atendimento_id: UUID = Field(foreign_key="atendimentos.id")
    mensagem: str
    tipo: str = "OBSERVACAO"
    criado_por_id: UUID = Field(foreign_key="usuarios.id")

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None

