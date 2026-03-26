from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import declarative_base
from app.core.config import settings

# Engine assíncrona. echo=True imprime as queries no terminal (útil para dev)
engine = create_async_engine(settings.DATABASE_URL, echo=True, future=True)

# Fábrica de sessões assíncronas
AsyncSessionLocal = async_sessionmaker(
    bind=engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

# Base declarativa para os modelos do SQLAlchemy
Base = declarative_base()

# Dependência do FastAPI para injetar a sessão do banco nas rotas
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()