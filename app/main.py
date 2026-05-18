from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlmodel import SQLModel

from app.core.database import engine
from app.api.routes.usuarios import router as usuarios_router
from app.models.usuario import Usuario

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Cria as tabelas no banco de dados ao iniciar
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(
    title="ImovLead API",
    description="API para o sistema de gestão imobiliária ImovLead. Permite gerenciar usuários, imóveis, clientes e leads de forma eficiente.",
    
    version="0.1.0",
    contact={
        "name": "Suporte ImovLead",
        "email": "suporte@imovlead.com.br",
    },
)

app.include_router(usuarios_router)

@app.get("/")
async def root():
    return {"status": "running"}
