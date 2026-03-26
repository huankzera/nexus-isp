from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func, text
from app.core.database import get_db
from app.models.domain import MassOutage, ChatSession, Client, Ticket

router = APIRouter(prefix="/noc", tags=["NOC Dashboard"])

@router.get("/outages/active", summary="Lista todas as quedas em massa ativas")
async def get_active_outages(db: AsyncSession = Depends(get_db)):
    query = select(MassOutage).where(MassOutage.status == 'ACTIVE')
    result = await db.execute(query)
    outages = result.scalars().all()
    
    return {
        "active_count": len(outages),
        "outages": [
            {
                "id": str(o.id),
                "element_type": o.element_type,
                "element_name": o.element_name,
                "expected_resolution": o.expected_resolution.isoformat() if o.expected_resolution else None,
                "created_at": o.created_at.isoformat()
            } for o in outages
        ]
    }

@router.get("/dashboard/summary", summary="Resumo em tempo real para o Painel Executivo")
async def get_dashboard_summary(db: AsyncSession = Depends(get_db)):
    # 1. Contar Quedas Ativas
    outages_query = select(func.count(MassOutage.id)).where(MassOutage.status == 'ACTIVE')
    active_outages = (await db.execute(outages_query)).scalar() or 0

    # 2. Contar Atendimentos do Bot
    sessions_query = select(func.count(ChatSession.id))
    total_sessions = (await db.execute(sessions_query)).scalar() or 0

    # 3. Contar Clientes
    clients_query = select(func.count(Client.id))
    total_clients = (await db.execute(clients_query)).scalar() or 0

    network_status = "HEALTHY"
    if active_outages > 2:
        network_status = "CRITICAL"
    elif active_outages > 0:
        network_status = "WARNING"

    return {
        "network_status": network_status,
        "metrics": {
            "active_mass_outages": active_outages,
            "bot_interactions": total_sessions,
            "monitored_clients": total_clients,
        },
        "alerts": [
            {
                "type": "warning" if active_outages > 0 else "success",
                "message": f"{active_outages} região(ões) com instabilidade." if active_outages > 0 else "Sistemas normais."
            }
        ]
    }

@router.get("/tickets/active", summary="Lista tickets de suporte abertos")
async def get_active_tickets(db: AsyncSession = Depends(get_db)):
    query = select(Ticket).where(Ticket.status == 'OPEN')
    result = await db.execute(query)
    tickets = result.scalars().all()
    
    return {
        "count": len(tickets), 
        "tickets": [
            {
                "id": str(t.id),
                "client_id": str(t.client_id),
                "subject": t.subject,
                "priority": t.priority,
                "created_at": t.created_at.isoformat()
            } for t in tickets
        ]
    }


    from sqlalchemy import text

@router.get("/fix-db", summary="Corrige a tabela de tickets automaticamente")
async def fix_database(db: AsyncSession = Depends(get_db)):
    """Endpoint temporário para forçar a criação das colunas via código."""
    try:
        await db.execute(text("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;"))
        await db.execute(text("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS erp_ticket_id VARCHAR;"))
        await db.execute(text("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS priority VARCHAR DEFAULT 'MEDIUM';"))
        await db.execute(text("ALTER TABLE tickets ALTER COLUMN status SET DEFAULT 'OPEN';"))
        await db.commit()
        return {"status": "sucesso", "mensagem": "Tabela de tickets atualizada e destravada!"}
    except Exception as e:
        return {"status": "erro", "detalhe": str(e)}


@router.get("/fix-db", summary="Corrige e cria tabelas automaticamente")
async def fix_database(db: AsyncSession = Depends(get_db)):
    """Endpoint temporário para forçar a criação de tabelas e colunas via código."""
    try:
        # Arruma os tickets (que já fizemos)
        await db.execute(text("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;"))
        await db.execute(text("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS erp_ticket_id VARCHAR;"))
        await db.execute(text("ALTER TABLE tickets ADD COLUMN IF NOT EXISTS priority VARCHAR DEFAULT 'MEDIUM';"))
        
        # Cria a tabela de Faturas (Módulo 4)
        await db.execute(text("""
            CREATE TABLE IF NOT EXISTS invoices (
                id UUID PRIMARY KEY,
                tenant_id UUID REFERENCES tenants(id),
                client_id UUID REFERENCES clients(id),
                erp_invoice_id VARCHAR,
                amount FLOAT,
                due_date DATE,
                status VARCHAR DEFAULT 'OPEN',
                barcode VARCHAR,
                pix_emv VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
        
        await db.commit()
        return {"status": "sucesso", "mensagem": "Banco de dados atualizado para o Módulo Financeiro!"}
    except Exception as e:
        return {"status": "erro", "detalhe": str(e)}       