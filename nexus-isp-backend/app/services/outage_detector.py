from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.domain import MassOutage

async def is_client_in_mass_outage(db: AsyncSession, tenant_id, cto_name: str) -> dict | None:
    """
    Verifica se a CTO do cliente está em uma queda em massa ativa.
    """
    query = select(MassOutage).where(
        MassOutage.tenant_id == tenant_id,
        MassOutage.element_name == cto_name,
        MassOutage.status == 'ACTIVE'
    )
    result = await db.execute(query)
    outage = result.scalars().first()

    if outage:
        return {
            "element": outage.element_name,
            "expected_resolution": outage.expected_resolution.strftime("%H:%M") if outage.expected_resolution else "Sem previsão exata"
        }
    return None