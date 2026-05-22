from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from sqlmodel import Session, and_, select

from app.core.database import get_session
from app.core.deps import get_current_user
from app.models.audit_log import AuditLog
from app.models.usuario import Usuario
from app.schemas.auditoria import AuditoriaCreate, AuditoriaResponse

router = APIRouter(prefix="/auditoria", tags=["Auditoria"])


def _is_admin(user: Usuario) -> bool:
    # Mantém simples: só libera consulta ampla se cargo for "ADMIN" (case-insensitive).
    return (getattr(user, "cargo", "") or "").strip().lower() == "admin"


@router.post("/", response_model=AuditoriaResponse)
def criar_evento_auditoria(
    dados: AuditoriaCreate,
    request: Request,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    evento = AuditLog(
        actor_id=current_user.id,
        action=dados.action.strip(),
        entity_type=dados.entity_type.strip() if dados.entity_type is not None else None,
        entity_id=dados.entity_id,
        ip=ip,
        user_agent=user_agent,
        meta=dados.metadata or {},
        created_at=datetime.utcnow(),
    )

    session.add(evento)
    session.commit()
    session.refresh(evento)

    return evento


@router.get("/", response_model=list[AuditoriaResponse])
def listar_auditoria(
    actor_id: Optional[UUID] = None,
    action: Optional[str] = None,
    entity_type: Optional[str] = None,
    entity_id: Optional[UUID] = None,
    created_from: Optional[datetime] = None,
    created_to: Optional[datetime] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=200),
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    where_clauses = []

    # Segurança básica: usuário comum só vê os próprios eventos
    if _is_admin(current_user):
        if actor_id is not None:
            where_clauses.append(AuditLog.actor_id == actor_id)
    else:
        where_clauses.append(AuditLog.actor_id == current_user.id)

    if action is not None:
        where_clauses.append(AuditLog.action == action.strip())
    if entity_type is not None:
        where_clauses.append(AuditLog.entity_type == entity_type.strip())
    if entity_id is not None:
        where_clauses.append(AuditLog.entity_id == entity_id)
    if created_from is not None:
        where_clauses.append(AuditLog.created_at >= created_from)
    if created_to is not None:
        where_clauses.append(AuditLog.created_at <= created_to)

    query = select(AuditLog).order_by(AuditLog.created_at.desc()).offset(skip).limit(limit)
    if where_clauses:
        query = query.where(and_(*where_clauses))

    eventos = session.exec(query).all()
    return eventos
