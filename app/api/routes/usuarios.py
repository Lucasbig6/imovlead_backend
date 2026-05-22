from datetime import datetime
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.core.database import get_session
# from app.core.security import hash_password
from app.core.security import gerar_hash
from app.models.usuario import Usuario
from app.schemas.usuario import (
    UsuarioCreate,
    UsuarioUpdate,
    UsuarioResponse
)

from app.core.deps import get_current_user

router = APIRouter(
    prefix="/usuarios",
    tags=["Usuários"]
)

# Endpoint para listar todos os usuários
@router.get("/", response_model=list[UsuarioResponse])
def listar_usuarios(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    
    usuarios = session.exec(
        select(Usuario)
        .offset(skip)
        .limit(limit)
    ).all()

    return usuarios

# Endpoint para criar um novo usuário
@router.post("/", response_model=UsuarioResponse)
def criar_usuario(
    dados: UsuarioCreate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    
    usuario = Usuario(
        nome=dados.nome.strip(),
        email=str(dados.email).strip().lower(),
        senha_hash=gerar_hash(dados.senha),
        cargo=dados.cargo,
        ativo=dados.ativo
    )

    try:
        session.add(usuario)
        session.commit()
        session.refresh(usuario)
    except IntegrityError:
        session.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email já cadastrado",
        )

    return usuario

# Busca por ID
@router.get("/{usuario_id}", response_model=UsuarioResponse)
def buscar_usuario(
    usuario_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):

    usuario = session.get(
        Usuario,
        usuario_id
    )

    if not usuario:
        raise HTTPException(
            status_code=404,
            detail="Usuário não encontrado"
        )

    return usuario


@router.put("/{usuario_id}", response_model=UsuarioResponse)
def atualizar_usuario(
    usuario_id: UUID,
    dados: UsuarioUpdate,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    if dados.nome is not None:
        usuario.nome = dados.nome.strip()
    if dados.email is not None:
        usuario.email = str(dados.email).strip().lower()
    if dados.cargo is not None:
        usuario.cargo = dados.cargo
    if dados.ativo is not None:
        usuario.ativo = dados.ativo
    if dados.senha is not None:
        usuario.senha_hash = gerar_hash(dados.senha)

    usuario.updated_at = datetime.utcnow()

    try:
        session.add(usuario)
        session.commit()
        session.refresh(usuario)
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Email já cadastrado")

    return usuario


@router.delete("/{usuario_id}", status_code=204)
def deletar_usuario(
    usuario_id: UUID,
    session: Session = Depends(get_session),
    current_user: Usuario = Depends(get_current_user)
):
    usuario = session.get(Usuario, usuario_id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    session.delete(usuario)
    session.commit()
