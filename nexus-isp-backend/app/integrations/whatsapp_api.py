import os
import httpx
import logging

logger = logging.getLogger(__name__)

async def send_text(phone_number: str, message: str) -> bool:
    """
    Envia uma mensagem de texto via API Oficial do WhatsApp Business (Meta).
    """
    token = os.getenv("WHATSAPP_TOKEN")
    phone_id = os.getenv("WHATSAPP_PHONE_ID")
    
    # Se ainda não configuramos a Meta, fazemos um Mock no terminal
    if not token or not phone_id:
        print(f"\n[MOCK WHATSAPP] 📱 Para: {phone_number}\n💬 Mensagem: {message}\n")
        return True

    url = f"https://graph.facebook.com/v18.0/{phone_id}/messages"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": phone_number,
        "type": "text",
        "text": {"body": message}
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return True
        except httpx.HTTPStatusError as e:
            logger.error(f"Erro na API do WhatsApp: {e.response.text}")
            return False