from typing import Optional

from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer

from jose import jwt, JWTError

from sqlmodel import Session

from app.core.database import get_session
from app.models.usuario import Usuario

from app.core.security import SECRET_KEY, ALGORITHM

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/auth/login",
    auto_error=False
)

def get_current_user(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme),
    session: Session = Depends(get_session)
):

    credentials_exception = HTTPException(
        status_code=401,
        detail="Token inválido"
    )

    if not token:
        token = request.cookies.get("access_token")

    if not token:
        raise credentials_exception

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        usuario_id = payload.get("sub")

        if usuario_id is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    usuario = session.get(
        Usuario,
        usuario_id
    )

    if not usuario:
        raise credentials_exception

    return usuario
