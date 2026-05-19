from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class Imovel(SQLModel, table=True):
    __tablename__ = "imoveis"

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    titulo: str
    tipo: str
    cidade: str
    bairro: str
    preco: float
    descricao: Optional[str] = None
    status: str = "DISPONIVEL"

    quartos: int
    banheiros: int
    vagas_garagem: int
    area: float
    imagem_principal: Optional[str] = None

    nome_proprietario: str
    telefone_proprietario: str

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    deleted_at: Optional[datetime] = None

