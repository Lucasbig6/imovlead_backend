from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, and_, select

from app.core.database import get_session
from app.core.deps import get_current_user
from app.models.atendimento import Atendimento
from app.models.mensagem_atendimento import MensagemAtendimento
from app.models.usuario import Usuario
from app.schemas.mensagem_atendimento import (
    MensagemAtendimentoCreate,
    MensagemAtendimentoResponse,
    MensagemAtendimentoUpdate,
)

router = APIRouter(
    prefix="/mensagens-atendimento",
    tags=["Mensagens Atendimento"],
)


def _get_atendimento_ou_404(
    session: Session,
    atendimento_id: UUID,
) -> Atendimento:
    atendimento = session.get(Atendimento, atendimento_id)
    if not atendimento or atendimento.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Atendimento não encontrado")
    return atendimento


def _get_mensagem_ou_404(
    session: Session,
    mensagem_id: UUID,
) -> MensagemAtendimento:
    mensagem = session.get(MensagemAtendimento, mensagem_id)
    if not mensagem or mensagem.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Mensagem não encontrada")
    return mensagem


@router.post("/", response_model=MensagemAtendimentoResponse)
def criar_mensagem_atendimento(
    dados: MensagemAtendimentoCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    _get_atendimento_ou_404(session, dados.atendimento_id)

    mensagem = MensagemAtendimento(
        atendimento_id=dados.atendimento_id,
        mensagem=dados.mensagem.strip(),
        tipo=(dados.tipo if dados.tipo is not None else "OBSERVACAO"),
        criado_por_id=current_user.id,
    )

    session.add(mensagem)
    session.commit()
    session.refresh(mensagem)

    return mensagem


@router.get("/", response_model=list[MensagemAtendimentoResponse])
def listar_mensagens_atendimento(
    atendimento_id: Optional[UUID] = None,
    tipo: Optional[str] = None,
    criado_por_id: Optional[UUID] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    where_clauses = [MensagemAtendimento.deleted_at.is_(None)]

    if atendimento_id is not None:
        where_clauses.append(MensagemAtendimento.atendimento_id == atendimento_id)
    if tipo is not None:
        where_clauses.append(MensagemAtendimento.tipo == tipo.strip())
    if criado_por_id is not None:
        where_clauses.append(MensagemAtendimento.criado_por_id == criado_por_id)

    mensagens = session.exec(
        select(MensagemAtendimento)
        .where(and_(*where_clauses))
        .order_by(MensagemAtendimento.created_at)
        .offset(skip)
        .limit(limit)
    ).all()

    return mensagens


@router.get("/{mensagem_id}", response_model=MensagemAtendimentoResponse)
def buscar_mensagem_atendimento(
    mensagem_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    return _get_mensagem_ou_404(session, mensagem_id)


@router.put("/{mensagem_id}", response_model=MensagemAtendimentoResponse)
def atualizar_mensagem_atendimento(
    mensagem_id: UUID,
    dados: MensagemAtendimentoUpdate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    mensagem = _get_mensagem_ou_404(session, mensagem_id)

    if dados.atendimento_id is not None:
        _get_atendimento_ou_404(session, dados.atendimento_id)
        mensagem.atendimento_id = dados.atendimento_id
    if dados.mensagem is not None:
        mensagem.mensagem = dados.mensagem.strip()
    if dados.tipo is not None:
        mensagem.tipo = dados.tipo

    mensagem.updated_at = datetime.utcnow()

    session.add(mensagem)
    session.commit()
    session.refresh(mensagem)

    return mensagem


@router.delete("/{mensagem_id}", status_code=204)
def deletar_mensagem_atendimento(
    mensagem_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    mensagem = _get_mensagem_ou_404(session, mensagem_id)

    mensagem.deleted_at = datetime.utcnow()
    mensagem.updated_at = datetime.utcnow()

    session.add(mensagem)
    session.commit()
