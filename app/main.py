from contextlib import asynccontextmanager
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.usuarios import router as usuarios_router
from app.api.routes.leads import router as leads_router

from app.api.routes.auth import router as auth_router
from app.api.routes.imoveis import router as imoveis_router
from app.api.routes.atendimentos import router as atendimentos_router
from app.api.routes.mensagens_atendimento import router as mensagens_atendimento_router
from app.api.routes.auditoria import router as auditoria_router


app = FastAPI(
    title="ImovLead API",
    description="API para o sistema de gestão imobiliária ImovLead. Focado em gerenciamento de leads, imóveis e atendimentos.",
    
    version="0.1.0",
)
@asynccontextmanager
async def lifespan(app: FastAPI):
    yield

app.router.lifespan_context = lifespan

# CORS (necessário para o frontend enviar cookies com credentials)
cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:5174,http://127.0.0.1:5173,http://127.0.0.1:5174",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusão das rotas
app.include_router(auth_router)
app.include_router(usuarios_router)
app.include_router(leads_router)
app.include_router(imoveis_router)
app.include_router(atendimentos_router)
app.include_router(mensagens_atendimento_router)
app.include_router(auditoria_router)
@app.get("/")
async def root():
    return {"status": "running"}
