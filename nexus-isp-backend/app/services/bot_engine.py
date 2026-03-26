import re
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.models.domain import ChatSession, Client, Tenant, Ticket
from app.integrations.whatsapp_api import send_text
from app.services.auto_healing import execute_pppoe_reset
from app.integrations.ixc_api import get_client_by_cpf, check_connection_status, check_open_invoices
from app.services.outage_detector import is_client_in_mass_outage
async def process_whatsapp_message(db: AsyncSession, phone_number: str, text: str):
    """
    Processa a intenção do cliente, gerencia a sessão no banco e dispara respostas.
    """

    # 1. Buscar Tenant (Empresa ISP)
    tenant_result = await db.execute(select(Tenant).limit(1))
    tenant = tenant_result.scalars().first()

    if not tenant:
        print("🚨 ERRO: Nenhum Tenant cadastrado!")
        return

    # 2. Buscar ou criar sessão ativa
    session_result = await db.execute(
        select(ChatSession).where(
            ChatSession.phone_number == phone_number,
            ChatSession.status != 'CLOSED'
        )
    )
    chat_session = session_result.scalars().first()

    if not chat_session:
        new_session = ChatSession(
            tenant_id=tenant.id,
            phone_number=phone_number,
            status='WAITING_CPF'
        )
        db.add(new_session)
        await db.commit()

        await send_text(
            phone_number,
            f"Olá! Sou o assistente virtual da {tenant.name}. 🤖\n\nPara começarmos, por favor, digite seu *CPF* ou *CNPJ* (apenas números):"
        )
        return

    # =========================
    # 🧠 ESTADO: WAITING_CPF
    # =========================
    if chat_session.status == 'WAITING_CPF':
        cpf_cleaned = "".join(filter(str.isdigit, text))

        if len(cpf_cleaned) not in [11, 14]:
            await send_text(phone_number, "CPF ou CNPJ inválido. Por favor, digite apenas os números:")
            return

        client_data = await validate_client_by_cpf(cpf_cleaned)

        if not client_data:
            await send_text(phone_number, "Cadastro não encontrado na nossa base. Verifique os números e tente novamente:")
            return

        # 💾 Salva ou Atualiza o Cliente no Banco (Vinculando UUID)
        client_query = select(Client).where(Client.erp_client_id == client_data['erp_client_id'])
        client_result = await db.execute(client_query)
        client = client_result.scalars().first()

        if not client:
            client = Client(
                tenant_id=tenant.id,
                erp_client_id=client_data['erp_client_id'],
                name=client_data['name'],
                cpf_cnpj=cpf_cleaned,
                phone=phone_number
            )
            db.add(client)
            await db.commit()
        
        chat_session.client_id = client.id

        # 🚨 VERIFICAR QUEDA EM MASSA PRIMEIRO
        outage = await is_client_in_mass_outage(
            db,
            tenant.id,
            client_data.get('cto_name', 'Sua Região')
        )

        if outage:
            msg = (
                f"Olá {client_data['name']}! ⚠️\n\n"
                f"Identificamos uma instabilidade na sua região.\n"
                f"Previsão de normalização: *{outage['expected_resolution']}*.\n\n"
                f"Nossa equipe técnica já está atuando, então seu chamado foi registrado automaticamente. Agradecemos a compreensão!"
            )
            chat_session.status = 'CLOSED'
            await db.commit()
            await send_text(phone_number, msg)
            return

        # ✅ SEM QUEDA EM MASSA -> MOSTRA O MENU PRINCIPAL
        msg = (f"Perfeito, {client_data['name']}! Como posso ajudar hoje? Digite o número da opção:\n\n"
               f"1️⃣ - Suporte Técnico (Sem Internet / Lentidão)\n"
               f"2️⃣ - Financeiro (2ª Via de Fatura / PIX)")
        
        chat_session.status = 'WAITING_MENU'
        await db.commit()
        await send_text(phone_number, msg)
        return

    # =========================
    # 📋 ESTADO: WAITING_MENU
    # =========================
    if chat_session.status == 'WAITING_MENU':
        
        # Recupera os dados do cliente para usar nos fluxos
        client_query = select(Client).where(Client.id == chat_session.client_id)
        client = (await db.execute(client_query)).scalars().first()

        escolha = text.strip()

        # OPÇÃO 1: SUPORTE TÉCNICO
        if escolha == '1':
            await send_text(phone_number, "Certo! Estou verificando o sinal da sua fibra até a central. Aguarde um instante... 📡")
            status = await check_connection_status(client.erp_client_id)
            
            if status['pppoe_status'] == 'offline':
                
                # 🚩 Sinal Óptico Crítico
                if status.get('onu_rx_power', 0) < -30:
                    msg = (f"Identifiquei que o sinal de fibra na sua casa está muito baixo ou rompido. 🚩\n\n"
                           f"Acabei de abrir um **chamado técnico de urgência**. Nossa equipe de rua entrará em contato em breve.")
                    
                    new_ticket = Ticket(
                        tenant_id=tenant.id,
                        client_id=client.id,
                        erp_ticket_id=f"IXC-OS-{str(uuid.uuid4())[:6]}",
                        subject="Falha de Sinal Óptico (Bot)",
                        status='OPEN',
                        priority='HIGH'
                    )
                    db.add(new_ticket)
                    chat_session.status = 'CLOSED' 
                    await db.commit()
                    await send_text(phone_number, msg)
                
                # 🔄 Auto-healing (Apenas travado)
                else:
                    msg = ("Vou aplicar uma correção automática no seu login na central. 🔄\n"
                           "Aguarde 2 minutos e reinicie o seu roteador da tomada. Caso não volte, mande um 'Oi' novamente.")
                    chat_session.status = 'CLOSED'
                    await db.commit()
                    await send_text(phone_number, msg)
                    await execute_pppoe_reset(pppoe_user=f"login_{client.erp_client_id}")

            # ✅ Online
            else:
                msg = "Sua conexão consta como ONLINE e normal na nossa central! ✅\nSe ainda estiver sem acesso, verifique se o cabo está bem conectado no roteador."
                chat_session.status = 'CLOSED'
                await db.commit()
                await send_text(phone_number, msg)

        # OPÇÃO 2: FINANCEIRO (PIX / BOLETO)
        elif escolha == '2':
            await send_text(phone_number, "Consultando suas faturas no sistema... 🔍")
            invoices_data = await check_open_invoices(client.erp_client_id)
            
            if invoices_data['has_open_invoice']:
                inv = invoices_data['invoices'][0]
                msg = (f"Encontrei uma fatura em aberto no valor de *R$ {inv['amount']:.2f}* com vencimento para *{inv['due_date']}*.\n\n"
                       f"Aqui está o seu **PIX Copia e Cola** para pagamento imediato:\n\n"
                       f"{inv['pix_emv']}\n\n"
                       f"Assim que o pagamento for reconhecido, sua conexão será liberada automaticamente (caso bloqueada).")
            else:
                msg = "Maravilha! Verifiquei aqui e você não possui faturas em aberto. Está tudo em dia! 🎉"
            
            chat_session.status = 'CLOSED'
            await db.commit()
            await send_text(phone_number, msg)

        else:
            await send_text(phone_number, "Desculpe, não entendi. 😅 Por favor, digite *1* para Suporte Técnico ou *2* para Financeiro.")