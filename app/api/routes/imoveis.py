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
from app.models.usuario import Usuario
from app.schemas.imovel import (
    ImovelComInteresseResponse,
    ImovelCreate,
    ImovelRead,
    ImovelResponse,
    ImovelUpdate,
)

router = APIRouter(
    prefix="/imoveis",
    tags=["Imóveis"]
)


def _get_imovel_ou_404(
    session: Session,
    imovel_id: UUID
) -> Imovel:
    imovel = session.get(Imovel, imovel_id)
    if not imovel or imovel.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Imóvel não encontrado")
    return imovel


@router.post("/", response_model=ImovelResponse)
def criar_imovel(
    dados: ImovelCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    imovel = Imovel(
        titulo=dados.titulo.strip(),
        tipo=dados.tipo.strip(),
        cidade=dados.cidade.strip(),
        bairro=dados.bairro.strip(),
        preco=dados.preco,
        descricao=dados.descricao.strip() if dados.descricao is not None else None,
        status=(dados.status.strip() if dados.status is not None else "DISPONIVEL"),
        quartos=dados.quartos,
        banheiros=dados.banheiros,
        vagas_garagem=dados.vagas_garagem,
        area=dados.area,
        imagem_principal=dados.imagem_principal.strip() if dados.imagem_principal is not None else None,
        nome_proprietario=dados.nome_proprietario.strip(),
        telefone_proprietario=dados.telefone_proprietario.strip(),
    )

    session.add(imovel)
    session.commit()
    session.refresh(imovel)

    return imovel


@router.get("/", response_model=list[ImovelResponse])
def listar_imoveis(
    cidade: Optional[str] = None,
    bairro: Optional[str] = None,
    status: Optional[str] = None,
    tipo: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    where_clauses = [Imovel.deleted_at.is_(None)]

    if cidade is not None:
        where_clauses.append(Imovel.cidade == cidade.strip())
    if bairro is not None:
        where_clauses.append(Imovel.bairro == bairro.strip())
    if status is not None:
        where_clauses.append(Imovel.status == status.strip())
    if tipo is not None:
        where_clauses.append(Imovel.tipo == tipo.strip())

    imoveis = session.exec(
        select(Imovel)
        .where(and_(*where_clauses))
        .offset(skip)
        .limit(limit)
    ).all()

    return imoveis


@router.get("/com-interesse", response_model=list[ImovelComInteresseResponse])
def listar_imoveis_com_interesse(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    try:
        rows = session.exec(
            select(
                Imovel,
                func.count(Atendimento.id).label("atendimentos_total"),
                func.count(func.distinct(Atendimento.lead_id)).label("leads_distintos"),
                func.max(Atendimento.data_ultimo_contato).label("ultimo_contato"),
            )
            .join(Atendimento, Atendimento.imovel_id == Imovel.id)
            .where(
                and_(
                    Imovel.deleted_at.is_(None),
                    Atendimento.deleted_at.is_(None),
                    Atendimento.responsavel_id == current_user.id,
                )
            )
            .group_by(Imovel.id)
            .order_by(func.count(func.distinct(Atendimento.lead_id)).desc(), func.count(Atendimento.id).desc())
            .offset(skip)
            .limit(limit)
        ).all()
    except ProgrammingError as exc:
        # Banco ainda sem migrations: evita 500 no dashboard/listas
        message = str(exc).lower()
        if "does not exist" in message and "relation" in message:
            return []
        raise

    items: list[ImovelComInteresseResponse] = []
    for imovel, atendimentos_total, leads_distintos, ultimo_contato in rows:
        items.append(
            ImovelComInteresseResponse(
                **ImovelRead.model_validate(imovel).model_dump(),
                atendimentos_total=int(atendimentos_total or 0),
                leads_distintos=int(leads_distintos or 0),
                ultimo_contato=ultimo_contato,
            )
        )
    return items


@router.get("/count", response_model=int)
def contar_imoveis(
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    try:
        count = session.exec(
            select(func.count()).select_from(Imovel).where(Imovel.deleted_at.is_(None))
        ).one()
        return int(count)
    except ProgrammingError as exc:
        # Banco ainda sem migrations: evita 500 no dashboard
        message = str(exc).lower()
        if "does not exist" in message and "relation" in message:
            return 0
        raise


@router.get("/{imovel_id}", response_model=ImovelResponse)
def buscar_imovel(
    imovel_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    return _get_imovel_ou_404(session, imovel_id)


@router.put("/{imovel_id}", response_model=ImovelResponse)
def atualizar_imovel(
    imovel_id: UUID,
    dados: ImovelUpdate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    imovel = _get_imovel_ou_404(session, imovel_id)

    if dados.titulo is not None:
        imovel.titulo = dados.titulo.strip()
    if dados.tipo is not None:
        imovel.tipo = dados.tipo.strip()
    if dados.cidade is not None:
        imovel.cidade = dados.cidade.strip()
    if dados.bairro is not None:
        imovel.bairro = dados.bairro.strip()
    if dados.preco is not None:
        imovel.preco = dados.preco
    if dados.descricao is not None:
        imovel.descricao = dados.descricao.strip()
    if dados.status is not None:
        imovel.status = dados.status.strip()
    if dados.quartos is not None:
        imovel.quartos = dados.quartos
    if dados.banheiros is not None:
        imovel.banheiros = dados.banheiros
    if dados.vagas_garagem is not None:
        imovel.vagas_garagem = dados.vagas_garagem
    if dados.area is not None:
        imovel.area = dados.area
    if dados.imagem_principal is not None:
        imovel.imagem_principal = dados.imagem_principal.strip()
    if dados.nome_proprietario is not None:
        imovel.nome_proprietario = dados.nome_proprietario.strip()
    if dados.telefone_proprietario is not None:
        imovel.telefone_proprietario = dados.telefone_proprietario.strip()

    imovel.updated_at = datetime.utcnow()

    session.add(imovel)
    session.commit()
    session.refresh(imovel)

    return imovel


@router.delete("/{imovel_id}", status_code=204)
def deletar_imovel(
    imovel_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user),
):
    imovel = _get_imovel_ou_404(session, imovel_id)

    imovel.deleted_at = datetime.utcnow()
    imovel.updated_at = datetime.utcnow()

    session.add(imovel)
    session.commit()
