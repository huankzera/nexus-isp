"use client";

import { useEffect, useState } from "react";
import { Activity, AlertTriangle, Users, Bot, Radio, Ticket as TicketIcon, Clock, ShieldCheck } from "lucide-react";

export default function NOCDashboard() {
  const [summary, setSummary] = useState<any>(null);
  const [outages, setOutages] = useState<any[]>([]);
  const [tickets, setTickets] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  const fetchData = async () => {
    try {
      const [summaryRes, outagesRes, ticketsRes] = await Promise.all([
        fetch("http://127.0.0.1:8000/api/v1/noc/dashboard/summary", { cache: 'no-store' }),
        fetch("http://127.0.0.1:8000/api/v1/noc/outages/active", { cache: 'no-store' }),
        fetch("http://127.0.0.1:8000/api/v1/noc/tickets/active", { cache: 'no-store' })
      ]);

      if (!summaryRes.ok) throw new Error("Backend offline");

      setSummary(await summaryRes.json());
      setOutages(outagesRes.ok ? (await outagesRes.json()).outages : []);
      setTickets(ticketsRes.ok ? (await ticketsRes.json()).tickets : []);
      setError(false);
    } catch (err) {
      console.error("Erro:", err);
      setError(true);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  // 🔄 TELA DE CARREGAMENTO
  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center bg-[#050B14] text-white">
        <div className="flex flex-col items-center gap-4">
          <Radio className="w-16 h-16 text-indigo-500 animate-pulse" />
          <span className="text-xl font-bold tracking-[0.3em] text-indigo-400">INICIALIZANDO NEXUS CORE...</span>
        </div>
      </div>
    );
  }

  // ❌ TELA DE ERRO
  if (error || !summary) {
    return (
      <div className="flex h-screen items-center justify-center bg-[#050B14] text-white">
        <div className="text-center p-10 bg-red-950/30 border border-red-900/50 rounded-2xl backdrop-blur-md">
          <AlertTriangle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <p className="text-3xl font-bold text-red-400 mb-2">Conexão Perdida</p>
          <p className="text-slate-400">O servidor Uvicorn não está respondendo.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#050B14] bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-indigo-950/20 via-[#050B14] to-[#050B14] text-slate-200 p-6 md:p-10 font-sans">
      
      <div className="max-w-7xl mx-auto space-y-10">
        
        {/* HEADER */}
        <header className="flex flex-col md:flex-row justify-between items-start md:items-center pb-6 border-b border-slate-800/80">
          <div>
            <h1 className="text-4xl font-black tracking-tight flex items-center gap-3 text-white">
              <Radio className="w-10 h-10 text-indigo-500 animate-pulse drop-shadow-[0_0_15px_rgba(99,102,241,0.5)]" />
              NEXUS<span className="text-indigo-500 font-light">ISP</span> NOC
            </h1>
            <p className="text-indigo-300/60 text-sm tracking-[0.3em] font-bold mt-2 uppercase">Centro de Operações de Rede</p>
          </div>

          <div className="mt-4 md:mt-0 flex items-center gap-3">
            <span className="text-slate-500 font-mono text-sm">STATUS GERAL:</span>
            <div className={`px-6 py-2 rounded-md border text-lg font-black tracking-widest uppercase shadow-lg ${
              summary.network_status === "HEALTHY" 
                ? "bg-emerald-500/10 border-emerald-500/50 text-emerald-400 shadow-emerald-500/20" 
                : "bg-amber-500/10 border-amber-500/50 text-amber-400 shadow-amber-500/20 animate-pulse"
            }`}>
              {summary.network_status}
            </div>
          </div>
        </header>

        {/* CARDS DE MÉTRICAS */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            { label: "Quedas em Massa", val: summary.metrics.active_mass_outages, icon: AlertTriangle, color: "text-amber-400", bg: "bg-amber-400/10", border: "border-amber-400/30", glow: summary.metrics.active_mass_outages > 0 ? "shadow-[0_0_30px_rgba(251,191,36,0.15)]" : "" },
            { label: "Ações do Bot (N1)", val: summary.metrics.bot_interactions, icon: Bot, color: "text-cyan-400", bg: "bg-cyan-400/10", border: "border-cyan-400/30", glow: "shadow-[0_0_30px_rgba(34,211,238,0.1)]" },
            { label: "Tickets Abertos", val: tickets.length, icon: TicketIcon, color: "text-indigo-400", bg: "bg-indigo-400/10", border: "border-indigo-400/30", glow: "shadow-[0_0_30px_rgba(129,140,248,0.1)]" },
            { label: "Clientes Monitorados", val: summary.metrics.monitored_clients, icon: Users, color: "text-emerald-400", bg: "bg-emerald-400/10", border: "border-emerald-400/30", glow: "" }
          ].map((item, i) => (
            <div key={i} className={`relative overflow-hidden rounded-xl bg-slate-900/40 border ${item.border} backdrop-blur-md p-6 flex flex-col items-center justify-center gap-4 ${item.glow} transition-all duration-500 hover:bg-slate-800/50`}>
              <div className="absolute top-0 right-0 w-24 h-24 bg-gradient-to-bl from-white/5 to-transparent rounded-bl-full pointer-events-none" />
              <h3 className="text-slate-400 text-xs font-bold uppercase tracking-[0.2em]">{item.label}</h3>
              <div className="flex items-center gap-4">
                <div className={`p-3 rounded-lg ${item.bg}`}>
                  <item.icon className={`w-8 h-8 ${item.color}`} />
                </div>
                <span className="text-6xl font-black text-white">{item.val}</span>
              </div>
            </div>
          ))}
        </div>

        {/* TABELAS DE DADOS */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          
          {/* PAINEL DE QUEDAS */}
          <section className="flex flex-col gap-4">
            <h2 className="text-lg font-black text-white uppercase tracking-widest flex items-center gap-2">
              <Activity className="w-5 h-5 text-indigo-400" /> Falhas Críticas na Rede
            </h2>
            <div className="bg-slate-900/40 border border-slate-800 rounded-xl backdrop-blur-md overflow-hidden">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-900/80 border-b border-slate-800">
                    <th className="p-4 text-xs font-bold text-slate-400 uppercase tracking-wider">Local Afetado</th>
                    <th className="p-4 text-xs font-bold text-slate-400 uppercase tracking-wider text-right">Previsão (SLA)</th>
                  </tr>
                </thead>
                <tbody>
                  {outages.length === 0 ? (
                    <tr>
                      <td colSpan={2} className="p-12 text-center">
                        <ShieldCheck className="w-12 h-12 text-emerald-500/50 mx-auto mb-3" />
                        <span className="text-emerald-400/80 font-bold tracking-widest uppercase">Rede Operando 100%</span>
                      </td>
                    </tr>
                  ) : (
                    outages.map((o) => (
                      <tr key={o.id} className="border-b border-slate-800/50 hover:bg-slate-800/30 transition-colors">
                        <td className="p-4 font-bold text-slate-200 flex items-center gap-3 text-lg">
                          <span className="w-2 h-2 rounded-full bg-amber-500 animate-pulse" />
                          {o.element_name}
                        </td>
                        <td className="p-4 text-indigo-400 font-mono font-bold text-right text-lg">
                          {new Date(o.expected_resolution).toLocaleTimeString()}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </section>

          {/* PAINEL DE TICKETS */}
          <section className="flex flex-col gap-4">
            <h2 className="text-lg font-black text-white uppercase tracking-widest flex items-center gap-2">
              <Clock className="w-5 h-5 text-cyan-400" /> Últimos Chamados (Bot)
            </h2>
            <div className="bg-slate-900/40 border border-slate-800 rounded-xl backdrop-blur-md overflow-hidden">
              <table className="w-full text-left border-collapse">
                <thead>
                  <tr className="bg-slate-900/80 border-b border-slate-800">
                    <th className="p-4 text-xs font-bold text-slate-400 uppercase tracking-wider">Assunto</th>
                    <th className="p-4 text-xs font-bold text-slate-400 uppercase tracking-wider text-right">Prioridade</th>
                  </tr>
                </thead>
                <tbody>
                  {tickets.length === 0 ? (
                    <tr>
                      <td colSpan={2} className="p-12 text-center">
                        <span className="text-slate-600 font-bold tracking-widest uppercase">Nenhum chamado pendente</span>
                      </td>
                    </tr>
                  ) : (
                    tickets.map((t) => (
                      <tr key={t.id} className="border-b border-slate-800/50 hover:bg-slate-800/30 transition-colors">
                        <td className="p-4 font-medium text-slate-300 text-lg">{t.subject}</td>
                        <td className="p-4 text-right">
                          <span className={`px-3 py-1 rounded-full text-xs font-black tracking-wider uppercase border ${
                            t.priority === 'HIGH' ? 'bg-red-500/10 text-red-400 border-red-500/30' : 'bg-indigo-500/10 text-indigo-400 border-indigo-500/30'
                          }`}>
                            {t.priority}
                          </span>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </section>

        </div>
      </div>
    </div>
  );
}