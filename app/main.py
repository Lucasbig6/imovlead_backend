from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.routes.usuarios import router as usuarios_router
from app.api.routes.leads import router as leads_router

from app.api.routes.auth import router as auth_router
from app.api.routes.imoveis import router as imoveis_router
from app.api.routes.atendimentos import router as atendimentos_router
from app.api.routes.mensagens_atendimento import router as mensagens_atendimento_router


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
    yield

app.router.lifespan_context = lifespan

# Inclusão das rotas
app.include_router(auth_router)
app.include_router(usuarios_router)
app.include_router(leads_router)
app.include_router(imoveis_router)
app.include_router(atendimentos_router)
app.include_router(mensagens_atendimento_router)
@app.get("/")
async def root():
    return {"status": "running"}
