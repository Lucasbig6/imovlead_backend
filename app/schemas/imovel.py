from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ImovelCreate(BaseModel):
    titulo: str
    tipo: str
    cidade: str
    bairro: str
    preco: float
    descricao: Optional[str] = None
    status: Optional[str] = None

    quartos: int
    banheiros: int
    vagas_garagem: int
    area: float
    imagem_principal: Optional[str] = None

    nome_proprietario: str
    telefone_proprietario: str


class ImovelUpdate(BaseModel):
    titulo: Optional[str] = None
    tipo: Optional[str] = None
    cidade: Optional[str] = None
    bairro: Optional[str] = None
    preco: Optional[float] = None
    descricao: Optional[str] = None
    status: Optional[str] = None

    quartos: Optional[int] = None
    banheiros: Optional[int] = None
    vagas_garagem: Optional[int] = None
    area: Optional[float] = None
    imagem_principal: Optional[str] = None

    nome_proprietario: Optional[str] = None
    telefone_proprietario: Optional[str] = None


class ImovelRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    titulo: str
    tipo: str
    cidade: str
    bairro: str
    preco: float
    descricao: Optional[str] = None
    status: str

    quartos: int
    banheiros: int
    vagas_garagem: int
    area: float
    imagem_principal: Optional[str] = None

    nome_proprietario: str
    telefone_proprietario: str

    created_at: datetime
    updated_at: datetime


class ImovelResponse(ImovelRead):
    pass


class ImovelComInteresseResponse(ImovelRead):
    atendimentos_total: int
    leads_distintos: int
    ultimo_contato: Optional[datetime] = None
