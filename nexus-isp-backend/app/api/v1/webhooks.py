import os
from datetime import datetime, timedelta
from fastapi import APIRouter, Request, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.domain import Tenant, MassOutage
from app.services.bot_engine import process_whatsapp_message

router = APIRouter(prefix="/webhooks", tags=["Webhooks"])

# --- WHATSAPP ---
@router.get("/whatsapp")
async def verify_webhook(request: Request):
    verify_token = os.getenv("WHATSAPP_VERIFY_TOKEN", "nexus_dev_123")
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")
    if mode == "subscribe" and token == verify_token:
        return int(challenge)
    raise HTTPException(status_code=403, detail="Invalid token")

@router.post("/whatsapp")
async def receive_message(
    payload: dict = Body(...),
    db: AsyncSession = Depends(get_db)
):
    if payload.get("object") == "whatsapp_business_account":
        for entry in payload.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                if "messages" in value:
                    msg = value["messages"][0]
                    await process_whatsapp_message(db, msg["from"], msg.get("text", {}).get("body", ""))
    return {"status": "received"}

# --- ZABBIX ---
@router.post("/zabbix", summary="Recebe alertas do Zabbix/PRTG")
async def receive_zabbix_alert(
    payload: dict = Body(..., description="JSON disparado pela Action do Zabbix"),
    db: AsyncSession = Depends(get_db)
):
    tenant_result = await db.execute(select(Tenant).limit(1))
    tenant = tenant_result.scalars().first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant não configurado")

    element_name = payload.get("element_name")
    status = payload.get("status")
    element_type = payload.get("element_type", "CTO")

    if not element_name or not status:
        raise HTTPException(status_code=400, detail="element_name e status são obrigatórios")

    if status == "PROBLEM":
        query = select(MassOutage).where(
            MassOutage.element_name == element_name,
            MassOutage.status == 'ACTIVE'
        )
        existing = (await db.execute(query)).scalars().first()

        if not existing:
            new_outage = MassOutage(
                tenant_id=tenant.id,
                element_type=element_type,
                element_name=element_name,
                status='ACTIVE',
                expected_resolution=datetime.utcnow() + timedelta(hours=4)
            )
            db.add(new_outage)
            await db.commit()
            print(f"🚨 [NOC] Queda em massa registrada: {element_name}")
            return {"message": "Queda registrada", "element": element_name}
        return {"message": "Queda já estava ativa."}

    elif status == "RESOLVED":
        query = select(MassOutage).where(
            MassOutage.element_name == element_name,
            MassOutage.status == 'ACTIVE'
        )
        active = (await db.execute(query)).scalars().first()

        if active:
            active.status = 'RESOLVED'
            active.resolved_at = datetime.utcnow()
            await db.commit()
            print(f"✅ [NOC] Região normalizada: {element_name}")
            return {"message": "Queda resolvida"}
        return {"message": "Nenhuma queda ativa para este elemento."}