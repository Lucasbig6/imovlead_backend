from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional, Literal, TypeAlias
from uuid import UUID

LeadStatus: TypeAlias = Literal[
    "NOVO",
    "EM_ATENDIMENTO",
    "QUALIFICADO",
    "VISITA_AGENDADA",
    "PROPOSTA_ENVIADA",
    "FECHADO",
    "PERDIDO",
]

LeadTemperatura: TypeAlias = Literal["FRIO", "MORNO", "QUENTE"]

class LeadCreate(BaseModel):
    nome: str
    email: Optional[EmailStr] = None
    telefone: str
    origem: str
    observacao: Optional[str] = None

class LeadUpdate(BaseModel):
    nome: Optional[str] = None
    email: Optional[EmailStr] = None
    telefone: Optional[str] = None
    origem: Optional[str] = None
    status: Optional[LeadStatus] = None
    temperatura: Optional[LeadTemperatura] = None
    observacao: Optional[str] = None

class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nome: str
    email: Optional[EmailStr] = None
    telefone: str
    origem: str
    status: LeadStatus
    temperatura: LeadTemperatura
    observacao: Optional[str] = None
    responsavel_id: UUID

    created_at: datetime
    updated_at: datetime

class LeadResponse(LeadRead):
    pass
