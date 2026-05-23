from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, and_, select
from sqlalchemy import func
from sqlalchemy.exc import ProgrammingError

from app.core.database import get_session
from app.core.deps import get_current_user
from app.models.atendimento import Atendimento
from app.models.imovel import Imovel
from app.models.lead import Lead
from app.models.mensagem_atendimento import MensagemAtendimento
from app.models.usuario import Usuario
from app.schemas.atendimento import AtendimentoCreate, AtendimentoResponse, AtendimentoUpdate
from app.schemas.mensagem_atendimento import MensagemAtendimentoResponse

router = APIRouter(
    prefix="/atendimentos",
    tags=["Atendimentos"]
)


def _get_atendimento_ou_404(
    session: Session,
    atendimento_id: UUID,
) -> Atendimento:
    atendimento = session.get(Atendimento, atendimento_id)
    if not atendimento or atendimento.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Atendimento não encontrado")
    return atendimento


def _validar_lead_ou_404(
    session: Session,
    lead_id: UUID,
) -> Lead:
    lead = session.get(Lead, lead_id)
    if not lead or getattr(lead, "deleted_at", None) is not None:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    return lead


def _validar_imovel_ou_404(
    session: Session,
    imovel_id: UUID,
) -> Imovel:
    imovel = session.get(Imovel, imovel_id)
    if not imovel or imovel.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Imóvel não encontrado")
    return imovel


@router.post("/", response_model=AtendimentoResponse)
def criar_atendimento(
    dados: AtendimentoCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    _validar_lead_ou_404(session, dados.lead_id)
    _validar_imovel_ou_404(session, dados.imovel_id)

    atendimento = Atendimento(
        lead_id=dados.lead_id,
        imovel_id=dados.imovel_id,
        responsavel_id=current_user.id,
        status=(dados.status if dados.status is not None else "NOVO_LEAD"),
        observacao=dados.observacao.strip() if dados.observacao is not None else None,
        data_ultimo_contato=dados.data_ultimo_contato,
    )

    session.add(atendimento)
    session.commit()
    session.refresh(atendimento)

    return atendimento


@router.get("/", response_model=list[AtendimentoResponse])
def listar_atendimentos(
    status: Optional[str] = None,
    lead_id: Optional[UUID] = None,
    imovel_id: Optional[UUID] = None,
    responsavel_id: Optional[UUID] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    where_clauses = [Atendimento.deleted_at.is_(None)]

    if status is not None:
        where_clauses.append(Atendimento.status == status.strip())
    if lead_id is not None:
        where_clauses.append(Atendimento.lead_id == lead_id)
    if imovel_id is not None:
        where_clauses.append(Atendimento.imovel_id == imovel_id)
    if responsavel_id is not None:
        where_clauses.append(Atendimento.responsavel_id == responsavel_id)

    atendimentos = session.exec(
        select(Atendimento)
        .where(and_(*where_clauses))
        .offset(skip)
        .limit(limit)
    ).all()

    return atendimentos


@router.get("/count", response_model=int)
def contar_atendimentos(
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    try:
        count = session.exec(
            select(func.count())
            .select_from(Atendimento)
            .where(
                and_(
                    Atendimento.deleted_at.is_(None),
                    Atendimento.responsavel_id == current_user.id,
                )
            )
        ).one()
        return int(count)
    except ProgrammingError as exc:
        # Banco ainda sem migrations: evita 500 no dashboard
        message = str(exc).lower()
        if "does not exist" in message and "relation" in message:
            return 0
        raise


@router.get("/{atendimento_id}", response_model=AtendimentoResponse)
def buscar_atendimento(
    atendimento_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    return _get_atendimento_ou_404(session, atendimento_id)

@router.get("/{atendimento_id}/timeline", response_model=list[MensagemAtendimentoResponse])
def timeline_atendimento(
    atendimento_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    _get_atendimento_ou_404(session, atendimento_id)

    mensagens = session.exec(
        select(MensagemAtendimento)
        .where(
            and_(
                MensagemAtendimento.atendimento_id == atendimento_id,
                MensagemAtendimento.deleted_at.is_(None),
            )
        )
        .order_by(MensagemAtendimento.created_at)
    ).all()

    return mensagens


@router.put("/{atendimento_id}", response_model=AtendimentoResponse)
def atualizar_atendimento(
    atendimento_id: UUID,
    dados: AtendimentoUpdate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    atendimento = _get_atendimento_ou_404(session, atendimento_id)

    if dados.lead_id is not None:
        _validar_lead_ou_404(session, dados.lead_id)
        atendimento.lead_id = dados.lead_id
    if dados.imovel_id is not None:
        _validar_imovel_ou_404(session, dados.imovel_id)
        atendimento.imovel_id = dados.imovel_id
    if dados.status is not None:
        atendimento.status = dados.status
    if dados.observacao is not None:
        atendimento.observacao = dados.observacao.strip()
    if dados.data_ultimo_contato is not None:
        atendimento.data_ultimo_contato = dados.data_ultimo_contato

    atendimento.updated_at = datetime.utcnow()

    session.add(atendimento)
    session.commit()
    session.refresh(atendimento)

    return atendimento


@router.delete("/{atendimento_id}", status_code=204)
def deletar_atendimento(
    atendimento_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    atendimento = _get_atendimento_ou_404(session, atendimento_id)

    atendimento.deleted_at = datetime.utcnow()
    atendimento.updated_at = datetime.utcnow()

    session.add(atendimento)
    session.commit()
