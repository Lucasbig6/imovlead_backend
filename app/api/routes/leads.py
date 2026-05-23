from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query

from sqlmodel import Session, select
from sqlalchemy import func

from app.core.database import get_session

from app.models.lead import Lead
from app.models.usuario import Usuario

from app.schemas.lead import (
    LeadCreate,
    LeadUpdate,
    LeadResponse
)

from app.core.deps import get_current_user

router = APIRouter(
    prefix="/leads",
    tags=["Leads"]
)

def _get_lead_do_usuario(
    session: Session,
    lead_id: UUID,
    current_user: Usuario,
) -> Lead:
    lead = session.get(Lead, lead_id)
    if not lead or lead.responsavel_id != current_user.id:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    return lead

@router.post(
    "/",
    response_model=LeadResponse
)
def criar_lead(
    dados: LeadCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):

    lead = Lead(
        nome=dados.nome.strip(),
        email=str(dados.email).strip().lower() if dados.email is not None else None,
        telefone=dados.telefone.strip(),
        origem=dados.origem.strip(),
        observacao=dados.observacao.strip() if dados.observacao is not None else None,
        responsavel_id=current_user.id
    )

    session.add(lead)

    session.commit()

    session.refresh(lead)

    return lead

@router.get(
    "/",
    response_model=list[LeadResponse]
)
def listar_leads(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):

    leads = session.exec(
        select(Lead).where(
            Lead.responsavel_id == current_user.id
        )
        .offset(skip)
        .limit(limit)
    ).all()

    return leads


@router.get(
    "/count",
    response_model=int
)
def contar_leads(
    status: str | None = None,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    query = select(func.count()).select_from(Lead).where(Lead.responsavel_id == current_user.id)
    if status is not None:
        query = query.where(Lead.status == status.strip())

    count = session.exec(query).one()
    return int(count)


@router.get(
    "/{lead_id}",
    response_model=LeadResponse
)
def buscar_lead(
    lead_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    return _get_lead_do_usuario(session, lead_id, current_user)


@router.put(
    "/{lead_id}",
    response_model=LeadResponse
)
def atualizar_lead(
    lead_id: UUID,
    dados: LeadUpdate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    lead = _get_lead_do_usuario(session, lead_id, current_user)

    if dados.nome is not None:
        lead.nome = dados.nome.strip()
    if dados.email is not None:
        lead.email = str(dados.email).strip().lower()
    if dados.telefone is not None:
        lead.telefone = dados.telefone.strip()
    if dados.origem is not None:
        lead.origem = dados.origem.strip()
    if dados.status is not None:
        lead.status = dados.status
    if dados.temperatura is not None:
        lead.temperatura = dados.temperatura
    if dados.observacao is not None:
        lead.observacao = dados.observacao.strip()

    lead.updated_at = datetime.utcnow()

    session.add(lead)
    session.commit()
    session.refresh(lead)

    return lead


@router.delete(
    "/{lead_id}",
    status_code=204
)
def deletar_lead(
    lead_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    lead = _get_lead_do_usuario(session, lead_id, current_user)
    session.delete(lead)
    session.commit()
