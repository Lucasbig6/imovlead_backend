from datetime import datetime
from typing import Literal, Optional, TypeAlias
from uuid import UUID

from pydantic import BaseModel, ConfigDict

MensagemTipo: TypeAlias = Literal[
    "OBSERVACAO",
    "LIGACAO",
    "WHATSAPP",
    "EMAIL",
    "VISITA",
    "PROPOSTA",
    "SISTEMA",
]


class MensagemAtendimentoCreate(BaseModel):
    atendimento_id: UUID
    mensagem: str
    tipo: Optional[MensagemTipo] = None


class MensagemAtendimentoUpdate(BaseModel):
    atendimento_id: Optional[UUID] = None
    mensagem: Optional[str] = None
    tipo: Optional[MensagemTipo] = None


class MensagemAtendimentoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    atendimento_id: UUID
    mensagem: str
    tipo: MensagemTipo
    criado_por_id: UUID

    created_at: datetime
    updated_at: Optional[datetime] = None


class MensagemAtendimentoResponse(MensagemAtendimentoRead):
    pass

