from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from contextlib import asynccontextmanager

# Importações limpas e sem duplicidade
from app.api.v1 import webhooks, noc
from app.core.config import settings
from app.core.database import get_db

# Lifespan: Executa ações na inicialização e no encerramento da API
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Aqui poderíamos rodar Base.metadata.create_all(), mas como você 
    # já rodou o SQL direto no banco, não é estritamente necessário agora.
    print(f"🚀 Iniciando {settings.PROJECT_NAME}...")
    yield
    print("🛑 Encerrando conexões...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan
)

# Liberação do CORS para o Front-end (Next.js) conseguir conectar
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registro dos routers (Corrigido)
app.include_router(webhooks.router, prefix="/api/v1")
app.include_router(noc.router, prefix="/api/v1")

# Rota de Health Check e teste de conexão com o banco
@app.get("/health", tags=["System"])
async def health_check(db: AsyncSession = Depends(get_db)):
    try:
        # Testa uma query simples e assíncrona no PostgreSQL
        result = await db.execute(text("SELECT 1"))
        db_status = "ok" if result.scalar() == 1 else "error"
    except Exception as e:
        db_status = str(e)

    return {
        "status": "online",
        "database": db_status,
        "message": "NexusISP Core Operations Normal"
    }