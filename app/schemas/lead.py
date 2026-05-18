from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr
from typing import Optional
from uuid import UUID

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
    status: Optional[str] = None
    temperatura: Optional[str] = None
    observacao: Optional[str] = None

class LeadRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nome: str
    email: Optional[EmailStr] = None
    telefone: str
    origem: str
    status: str
    temperatura: str
    observacao: Optional[str] = None
    responsavel_id: UUID

    created_at: datetime
    updated_at: datetime

class LeadResponse(LeadRead):
    pass
