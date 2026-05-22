from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class AuditoriaCreate(BaseModel):
    action: str = Field(min_length=1, max_length=120)
    entity_type: Optional[str] = Field(default=None, max_length=80)
    entity_id: Optional[UUID] = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class AuditoriaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    actor_id: Optional[UUID] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[UUID] = None
    ip: Optional[str] = None
    user_agent: Optional[str] = None
    # `AuditLog` usa atributo `meta` (coluna `metadata`) porque `metadata` é reservado no SQLAlchemy
    metadata: dict[str, Any] = Field(validation_alias="meta", serialization_alias="metadata")
    created_at: datetime


class AuditoriaResponse(AuditoriaRead):
    pass
