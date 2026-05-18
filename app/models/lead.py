from sqlmodel import SQLModel, Field
from uuid import UUID, uuid4
from datetime import datetime
from typing import Optional

class Lead(SQLModel, table=True):
    __tablename__ = "leads"

    id: UUID = Field(default_factory=uuid4, primary_key=True)
    nome: str
    email: Optional[str] = None
    telefone: str
    origem: str
    status: str = "NOVO"
    temperatura: str = "FRIO"
    observacao: Optional[str] = None
    
    responsavel_id: UUID = Field(
        foreign_key="usuarios.id"
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow
    )

    updated_at: datetime = Field(
        default_factory=datetime.utcnow
    )