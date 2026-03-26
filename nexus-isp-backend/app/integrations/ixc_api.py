import asyncio
import uuid
from datetime import datetime
async def get_client_by_cpf(cpf: str):
    """
    Placeholder: Bate na API do IXC/OPA para buscar o cliente pelo CPF.
    Retorna dados simulados para o MVP.
    """
    await asyncio.sleep(0.5) # Simula delay da rede
    
    # Mock de um cliente encontrado
    if cpf == "11122233344":
        return {
            "erp_client_id": "998877",
            "name": "João Silva",
            "status": "ativo",
            "cto_name": "CTO-01-CENTRO" # Essencial para cruzar com falhas
        }
    return None

async def check_connection_status(erp_client_id: str) -> dict:
    """
    Placeholder: Verifica status do PPPoE/Radius e Sinal da ONU.
    """
    await asyncio.sleep(0.5)
    
    # Simula uma conexão travada/sem internet
    return {
        "pppoe_status": "offline",
        "onu_rx_power": -22.5, # Sinal bom, indica que o equipamento está ligado
        "uptime": "0"
    }


async def check_open_invoices(erp_client_id: str):
    """Simula a busca de faturas em aberto no IXC para o cliente."""
    return {
        "has_open_invoice": True,
        "invoices": [
            {
                "id": str(uuid.uuid4())[:8],
                "amount": 99.90,
                "due_date": datetime.now().strftime("%d/%m/%Y"),
                "barcode": "34191.09008 63571.277308 71444.640008 1 93000000009990",
                "pix_emv": "00020126580014BR.GOV.BCB.PIX0136123e4567-e89b-12d3-a456-426614174000520400005303986540599.905802BR5913NEXUS ISP NOC6009SAO PAULO62140510FATURA12346304A1B2"
            }
        ]
    }