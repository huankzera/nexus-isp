# 📡 NexusISP - Intelligence Operations Center & Auto-Service Bot

Um ecossistema completo para Provedores de Internet (ISPs) focado em reduzir a fila de atendimento do Call Center e fornecer visibilidade em tempo real para a equipe de NOC.

## 🚀 Funcionalidades (MVP)
* **Bot de Autoatendimento (WhatsApp):**
  * Detecção automática de Quedas em Massa por região.
  * Diagnóstico de Sinal Óptico (RX) e abertura automática de chamados técnicos.
  * Auto-healing: Reset de conexão PPPoE automático.
  * Módulo Financeiro: Consulta de faturas e geração de PIX Copia e Cola.
* **NOC Dashboard (Painel Executivo):**
  * Monitoramento em tempo real (Dark Mode/Glassmorphism).
  * Métricas de ações do bot, tickets abertos e estabilidade da rede.

## 💻 Tecnologias Utilizadas
* **Backend:** Python, FastAPI, SQLAlchemy, PostgreSQL (Assíncrono).
* **Frontend:** React, Next.js, TailwindCSS, Lucide Icons.