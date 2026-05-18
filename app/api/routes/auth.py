from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from sqlmodel import Session, select

from app.core.database import get_session
from app.models.usuario import Usuario

from app.core.security import (
    verificar_senha,
    criar_access_token
)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/login")
def login(
    dados: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):

    usuario = session.exec(
        select(Usuario).where(
            Usuario.email == dados.username
        )
    ).first()

    if not usuario:
        raise HTTPException(
            status_code=401,
            detail="Email ou senha inválidos"
        )

    senha_valida = verificar_senha(
        dados.password,
        usuario.senha_hash
    )

    if not senha_valida:
        raise HTTPException(
            status_code=401,
            detail="Email ou senha inválidos"
        )

    access_token = criar_access_token({
        "sub": str(usuario.id),
        "email": usuario.email,
        "cargo": usuario.cargo
    })

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }