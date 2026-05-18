from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UsuarioCreate(BaseModel):
    nome: str = Field(min_length=3)
    email: EmailStr = Field(unique=True)
    senha: str = Field(
        min_length=8, 
        max_length=32
    )

    cargo: str
    ativo: bool


class UsuarioUpdate(BaseModel):
    nome: Optional[str] = None
    email: Optional[EmailStr] = None
    senha: Optional[str] = Field(default=None, min_length=8)
    cargo: Optional[str] = None
    ativo: Optional[bool] = None

class UsuarioRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nome: str
    email: EmailStr
    cargo: str
    ativo: bool
    created_at: datetime
    updated_at: datetime

class UsuarioResponse(UsuarioRead):
    pass
