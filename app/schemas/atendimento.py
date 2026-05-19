from datetime import datetime
from typing import Literal, Optional, TypeAlias
from uuid import UUID

from pydantic import BaseModel, ConfigDict

AtendimentoStatus: TypeAlias = Literal[
    "NOVO_LEAD",
    "EM_ATENDIMENTO",
    "VISITA_AGENDADA",
    "VISITOU_IMOVEL",
    "PROPOSTA",
    "FECHADO",
    "PERDIDO",
]


class AtendimentoCreate(BaseModel):
    lead_id: UUID
    imovel_id: UUID
    status: Optional[AtendimentoStatus] = None
    observacao: Optional[str] = None
    data_ultimo_contato: Optional[datetime] = None


class AtendimentoUpdate(BaseModel):
    lead_id: Optional[UUID] = None
    imovel_id: Optional[UUID] = None
    status: Optional[AtendimentoStatus] = None
    observacao: Optional[str] = None
    data_ultimo_contato: Optional[datetime] = None


class AtendimentoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    lead_id: UUID
    imovel_id: UUID
    responsavel_id: UUID
    status: AtendimentoStatus
    observacao: Optional[str] = None
    data_ultimo_contato: Optional[datetime] = None

    created_at: datetime
    updated_at: datetime


class AtendimentoResponse(AtendimentoRead):
    pass

