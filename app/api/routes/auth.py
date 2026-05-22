import os

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.security import OAuth2PasswordRequestForm

from sqlmodel import Session, select

from app.core.database import get_session
from app.core.deps import get_current_user
from app.models.usuario import Usuario

from app.core.security import (
    verificar_senha,
    criar_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/login")
def login(
    response: Response,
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

    # Cookie httpOnly para o browser (evita expor o token ao JS)
    cookie_secure = os.getenv("COOKIE_SECURE", "0") == "1"
    cookie_samesite = os.getenv("COOKIE_SAMESITE", "lax")
    max_age = ACCESS_TOKEN_EXPIRE_MINUTES * 60

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=cookie_secure,
        samesite=cookie_samesite,
        max_age=max_age,
        path="/"
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.get("/me")
def me(current_user: Usuario = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "nome": current_user.nome,
        "email": current_user.email,
        "cargo": current_user.cargo
    }


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token", path="/")
    return {"status": "ok"}
