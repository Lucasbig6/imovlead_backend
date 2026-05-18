from contextlib import asynccontextmanager
from fastapi import FastAPI
from sqlmodel import SQLModel

from app.core.database import engine
from app.api.routes.usuarios import router as usuarios_router
from app.api.routes.leads import router as leads_router
from app.models.usuario import Usuario

from app.api.routes.auth import router as auth_router


app = FastAPI(
    title="ImovLead API",
    description="API para o sistema de gestão imobiliária ImovLead. Permite gerenciar usuários, imóveis, clientes e leads de forma eficiente.",
    
    version="0.1.0",
    contact={
        "name": "Suporte ImovLead",
        "email": "suporte@imovlead.com.br",
    },
)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Cria as tabelas no banco de dados ao iniciar
    SQLModel.metadata.create_all(engine)
    yield

app.router.lifespan_context = lifespan

# Inclusão das rotas
app.include_router(auth_router)
app.include_router(usuarios_router)
app.include_router(leads_router)
@app.get("/")
async def root():
    return {"status": "running"}
