from datetime import datetime
from typing import Any, Optional
from uuid import UUID, uuid4

from sqlalchemy import Column
from sqlalchemy.dialects.postgresql import JSONB
from sqlmodel import Field, SQLModel


class AuditLog(SQLModel, table=True):
    __tablename__ = "audit_logs"

    id: UUID = Field(default_factory=uuid4, primary_key=True)

    actor_id: Optional[UUID] = Field(default=None, foreign_key="usuarios.id")
    action: str

    entity_type: Optional[str] = None
    entity_id: Optional[UUID] = None

    ip: Optional[str] = None
    user_agent: Optional[str] = None

    meta: dict[str, Any] = Field(
        default_factory=dict,
        sa_column=Column("metadata", JSONB, nullable=False),
    )

    created_at: datetime = Field(default_factory=datetime.utcnow)
