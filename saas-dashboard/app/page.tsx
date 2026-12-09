"use client";

import React, { useState, useEffect, useRef, useMemo } from "react";
import { motion } from "framer-motion";
import {
  LayoutDashboard, ShoppingCart, Crosshair, Users, Settings, Search, Activity,
  Target, Zap, CheckCircle2, XCircle, Rocket, Square, Trash2, Copy, Check,
  ExternalLink, RefreshCw, Download, Plus, Terminal, Server, History,
} from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

type TabKey = "Dashboard" | "OMS" | "GhostOrder" | "Clients" | "Settings";
type LogType = "system" | "info" | "highlight" | "success" | "error" | "warn";
type ServerState = "idle" | "checking" | "online" | "offline";

interface LogEntry { time: string; text: string; type: LogType; }
interface OrderRecord {
  id: string; orderRef: string; customerName: string; phone: string;
  location: string; storeUrl: string; status: "SUCCESS" | "FAILED";
  reason: string; timestamp: string; dayLabel: string;
}

const DEFAULT_API = "https://tapyach-api.onrender.com";

export default function EcomMatrixDashboard() {
  const [activeTab, setActiveTab] = useState<TabKey>("GhostOrder");
  const [searchQuery, setSearchQuery] = useState("");
  const [credits, setCredits] = useState<number>(100);
  const [apiUrl, setApiUrl] = useState<string>(DEFAULT_API);
  const [ordersHistory, setOrdersHistory] = useState<OrderRecord[]>([]);
  const [recentUrls, setRecentUrls] = useState<string[]>([]);
  const [hydrated, setHydrated] = useState(false);
  const [serverState, setServerState] = useState<ServerState>("idle");

  useEffect(() => {
    const t = setTimeout(() => {
      try {
        const c = localStorage.getItem("em_credits");
        const h = localStorage.getItem("em_orders_history");
        const u = localStorage.getItem("em_recent_urls");
        const a = localStorage.getItem("em_api_url");
        if (c !== null) setCredits(Number(c));
        if (h) setOrdersHistory(JSON.parse(h));
        if (u) setRecentUrls(JSON.parse(u));
        if (a) setApiUrl(a);
      } catch { /* ignore */ }
      setHydrated(true);
    }, 0);
    return () => clearTimeout(t);
  }, []);

  useEffect(() => {
    if (!hydrated) return;
    try {
      localStorage.setItem("em_credits", String(credits));
      localStorage.setItem("em_orders_history", JSON.stringify(ordersHistory));
      localStorage.setItem("em_recent_urls", JSON.stringify(recentUrls));
      localStorage.setItem("em_api_url", apiUrl);
    } catch { /* ignore */ }
  }, [credits, ordersHistory, recentUrls, apiUrl, hydrated]);

  const recordOrder = (rec: OrderRecord) => {
    setOrdersHistory((prev) => [rec, ...prev].slice(0, 300));
    if (rec.status === "SUCCESS") setCredits((c) => Math.max(0, c - 1));
  };

  const saveUrl = (u: string) => {
    setRecentUrls((prev) => [u, ...prev.filter((x) => x !== u)].slice(0, 5));
  };

  const pingServer = async () => {
    setServerState("checking");
    try {
      const res = await fetch(`${apiUrl.replace(/\/+$/, "")}/launch`, { method: "POST" });
      setServerState(res.ok ? "online" : "offline");
    } catch { setServerState("offline"); }
  };

  const stats = useMemo(() => {
    const total = ordersHistory.length;
    const succeeded = ordersHistory.filter((o) => o.status === "SUCCESS").length;
    return { total, succeeded, failed: total - succeeded, rate: total ? Math.round((succeeded / total) * 100) : 0 };
  }, [ordersHistory]);

  return (
    <div className="min-h-screen bg-[#020202] text-zinc-300 font-sans flex flex-col md:flex-row selection:bg-orange-500/30">
      <aside className="w-64 border-r border-white/5 bg-[#050505] p-6 hidden md:flex flex-col shrink-0">
        <div className="flex items-center gap-3 mb-10">
          <div className="bg-gradient-to-br from-orange-500 to-red-600 p-2.5 rounded-xl shadow-[0_0_20px_rgba(234,88,12,0.35)]">
            <Activity size={20} className="text-white" />
          </div>
          <div>
            <h1 className="text-xl font-black text-white uppercase italic leading-none">ECOM<span className="text-orange-500">MATRIX</span></h1>
            <span className="text-[10px] font-bold tracking-widest text-zinc-500 uppercase">Sniper OS v2.0</span>
          </div>
        </div>
        <nav className="flex-1 space-y-2 text-sm">
          <NavBtn icon={<Crosshair size={18} />} text="GhostOrder" active={activeTab === "GhostOrder"} onClick={() => setActiveTab("GhostOrder")} badge="LIVE" />
          <NavBtn icon={<LayoutDashboard size={18} />} text="Dashboard" active={activeTab === "Dashboard"} onClick={() => setActiveTab("Dashboard")} />
          <NavBtn icon={<ShoppingCart size={18} />} text="Commandes (OMS)" active={activeTab === "OMS"} onClick={() => setActiveTab("OMS")} count={stats.total || undefined} />
          <NavBtn icon={<Users size={18} />} text="Clients DZ" active={activeTab === "Clients"} onClick={() => setActiveTab("Clients")} />
        </nav>
        <div className="mb-4 p-4 rounded-xl bg-[#0b0b0b] border border-white/5">
          <div className="flex items-center justify-between text-xs text-zinc-400 mb-1">
            <span className="font-bold uppercase">Crédits</span><Zap size={14} className="text-orange-500" />
          </div>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-black text-white">{credits}</span>
            <button onClick={() => setActiveTab("Settings")} className="text-[11px] font-bold text-orange-500 hover:text-orange-400">+ Recharger</button>
          </div>
        </div>
        <div className="border-t border-white/5 pt-4">
          <NavBtn icon={<Settings size={18} />} text="Paramètres" active={activeTab === "Settings"} onClick={() => setActiveTab("Settings")} />
        </div>
      </aside>

      <main className="flex-1 flex flex-col min-h-screen md:h-screen overflow-hidden pb-20 md:pb-0">
        <header className="h-16 md:h-20 border-b border-white/5 bg-[#050505]/90 backdrop-blur flex items-center justify-between px-4 md:px-8 shrink-0">
          <div className="flex items-center gap-2 md:hidden">
            <div className="bg-gradient-to-br from-orange-500 to-red-600 p-1.5 rounded-lg"><Activity size={16} className="text-white" /></div>
            <span className="font-black text-white italic">ECOM<span className="text-orange-500">MATRIX</span></span>
          </div>
          <div className="relative w-96 hidden lg:block">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 text-zinc-500" size={16} />
            <input type="text" value={searchQuery} onChange={(e) => { setSearchQuery(e.target.value); if (activeTab === "GhostOrder" || activeTab === "Settings") setActiveTab("OMS"); }} placeholder="Chercher commande, nom, tél..." className="w-full bg-[#111] border border-white/10 rounded-full h-10 pl-10 pr-4 text-sm text-white focus:outline-none focus:border-orange-500/60" />
          </div>
          <div className="flex items-center gap-3">
            <button onClick={pingServer} className={`flex items-center gap-2 px-3.5 py-1.5 rounded-full border text-xs font-bold ${serverState === "online" ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400" : serverState === "offline" ? "bg-red-500/10 border-red-500/30 text-red-400" : "bg-orange-500/10 border-orange-500/20 text-orange-400"}`}>
              <span className={`w-2 h-2 rounded-full ${serverState === "online" ? "bg-emerald-500" : serverState === "offline" ? "bg-red-500" : "bg-orange-500 animate-pulse"}`} />
              <span className="hidden sm:inline">{serverState === "checking" ? "Ping..." : serverState === "online" ? "Render Online" : serverState === "offline" ? "Hors-Ligne" : "Live Services"}</span>
            </button>
            <div className="px-2.5 py-1 rounded-full bg-white/5 border border-white/10 text-xs font-bold text-white md:hidden">{credits} CR</div>
            <div className="w-9 h-9 rounded-full bg-zinc-800 border border-white/10 flex items-center justify-center font-black text-xs text-white">DZ</div>
          </div>
        </header>

        <div className="flex-1 overflow-y-auto p-4 md:p-8">
          {activeTab === "GhostOrder" && <SniperView apiUrl={apiUrl} credits={credits} recentUrls={recentUrls} onSaveUrl={saveUrl} onRecordOrder={recordOrder} />}
          {activeTab === "Dashboard" && <DashboardView stats={stats} credits={credits} orders={ordersHistory} onGoSniper={() => setActiveTab("GhostOrder")} />}
          {activeTab === "OMS" && <OrdersView orders={ordersHistory} search={searchQuery} onSearch={setSearchQuery} onClear={() => setOrdersHistory([])} />}
          {activeTab === "Clients" && <ClientsView orders={ordersHistory} search={searchQuery} />}
          {activeTab === "Settings" && <SettingsView apiUrl={apiUrl} onApiChange={setApiUrl} credits={credits} onAddCredits={(n) => setCredits((c) => c + n)} onResetCredits={() => setCredits(100)} onClearAll={() => { setOrdersHistory([]); setRecentUrls([]); }} serverState={serverState} onPing={pingServer} />}
        </div>
      </main>

      <nav className="md:hidden fixed bottom-0 inset-x-0 bg-[#070707]/95 border-t border-white/10 py-2 flex justify-around z-50">
        {([["GhostOrder", "Sniper", Crosshair], ["Dashboard", "Stats", LayoutDashboard], ["OMS", "OMS", ShoppingCart], ["Clients", "Clients", Users], ["Settings", "Config", Settings]] as const).map(([key, lbl, Icon]) => (
          <button key={key} onClick={() => setActiveTab(key)} className={`flex flex-col items-center gap-1 px-3 py-1 ${activeTab === key ? "text-orange-500" : "text-zinc-500"}`}>
            <Icon size={18} /><span className="text-[10px] font-bold">{lbl}</span>
          </button>
        ))}
      </nav>
    </div>
  );
}

function SniperView({ apiUrl, credits, recentUrls, onSaveUrl, onRecordOrder }: {
  apiUrl: string; credits: number; recentUrls: string[];
  onSaveUrl: (u: string) => void; onRecordOrder: (o: OrderRecord) => void;
}) {
  const [url, setUrl] = useState("");
  const [orders, setOrders] = useState(1);
  const [running, setRunning] = useState(false);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [okCount, setOkCount] = useState(0);
  const [errCount, setErrCount] = useState(0);
  const [copied, setCopied] = useState(false);
  const esRef = useRef<EventSource | null>(null);
  const endRef = useRef<HTMLDivElement>(null);
  const metaRef = useRef({ name: "Client DZ", phone: "N/A", loc: "Algérie" });

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [logs]);
  useEffect(() => () => { esRef.current?.close(); }, []);

  const addLog = (text: string, type: LogType = "info") => setLogs((p) => [...p, { time: new Date().toLocaleTimeString(), text, type }]);

  const stopMission = () => {
    esRef.current?.close(); esRef.current = null; setRunning(false);
    addLog("🛑 Mission arrêtée manuellement.", "warn");
  };

  const launch = () => {
    const target = url.trim();
    if (!target.startsWith("http")) return alert("Entrez une URL valide (https://...)");
    if (credits < 1) return alert("Crédits insuffisants ! Rechargez dans Paramètres.");
    esRef.current?.close();
    onSaveUrl(target);
    setRunning(true); setOkCount(0); setErrCount(0);
    metaRef.current = { name: "Client DZ", phone: "N/A", loc: "Algérie" };
    setLogs([{ time: new Date().toLocaleTimeString(), text: `Connexion au serveur GHOSTORDER (${apiUrl})...`, type: "system" }]);

    const es = new EventSource(`${apiUrl.replace(/\/+$/, "")}/stream?url=${encodeURIComponent(target)}&orders=${orders}`);
    esRef.current = es;

    es.onmessage = (e) => {
      if (!e.data) return;
      try {
        const d = JSON.parse(e.data);
        const msg: string = d.msg || "";
        if (msg.includes("▶️ [COMMANDE")) metaRef.current = { name: "Client DZ", phone: "N/A", loc: "Algérie" };
        const nm = msg.match(/Nom injecté\s*:\s*(.+)/i); if (nm) metaRef.current.name = nm[1].trim();
        const pm = msg.match(/Tél injecté.*?:\s*(\d+)/i); if (pm) metaRef.current.phone = pm[1].trim();
        const lm = msg.match(/(?:Listes <select> choisies|Menu React ->)\s*:?\s*(.+)/i); if (lm) metaRef.current.loc = lm[1].trim();

        if (d.type === "error" || d.type === "success") {
          addLog(msg, d.type); es.close(); esRef.current = null; setRunning(false); return;
        }
        let t: LogType = "info";
        if (msg.includes("🟢")) {
          t = "success"; setOkCount((x) => x + 1);
          const now = new Date();
          const refM = msg.match(/(ORD-[A-Z0-9-]+)/i);
          onRecordOrder({ id: `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`, orderRef: refM ? refM[1] : `SNP-${now.getTime().toString().slice(-5)}`, customerName: metaRef.current.name, phone: metaRef.current.phone, location: metaRef.current.loc, storeUrl: target, status: "SUCCESS", reason: msg.replace(/^.*?:/, "").trim(), timestamp: now.toLocaleString("fr-FR"), dayLabel: now.toLocaleDateString("fr-FR", { weekday: "short", day: "2-digit" }) });
        } else if (msg.includes("🔴") || msg.includes("❌")) {
          t = "error";
          if (msg.includes("[RÉSULTAT") || msg.includes("[ERREUR")) {
            setErrCount((x) => x + 1);
            const now = new Date();
            onRecordOrder({ id: `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`, orderRef: `ERR-${now.getTime().toString().slice(-5)}`, customerName: metaRef.current.name, phone: metaRef.current.phone, location: metaRef.current.loc, storeUrl: target, status: "FAILED", reason: msg.replace(/^.*?:/, "").trim(), timestamp: now.toLocaleString("fr-FR"), dayLabel: now.toLocaleDateString("fr-FR", { weekday: "short", day: "2-digit" }) });
          }
        } else if (msg.includes("✅")) t = "success";
        else if (msg.includes("👁️") || msg.includes("🎯") || msg.includes("🌍")) t = "highlight";
        else if (msg.includes("🔎") || msg.includes("⚠️")) t = "warn";
        addLog(msg, t);
      } catch { /* ignore */ }
    };

    es.onerror = () => {
      addLog("Fin de la transmission Live.", "system");
      es.close(); esRef.current = null; setRunning(false);
    };
  };

  const done = okCount + errCount;
  const pct = orders > 0 ? Math.min(100, Math.round((done / orders) * 100)) : 0;

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="grid grid-cols-1 xl:grid-cols-12 gap-6 max-w-7xl mx-auto">
      <div className="xl:col-span-4 space-y-5">
        <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-6 space-y-5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2"><Target size={18} className="text-orange-500" /><h3 className="font-black text-white uppercase">Target Config</h3></div>
            <span className="text-[11px] font-mono text-zinc-500 bg-white/5 px-2 py-0.5 rounded">V7 Engine</span>
          </div>
          <div className="space-y-2">
            <label className="text-[11px] font-bold text-zinc-500 uppercase">Store Product URL</label>
            <input type="text" placeholder="https://store.com/product" value={url} onChange={(e) => setUrl(e.target.value)} disabled={running} className="w-full bg-[#111] border border-white/10 focus:border-orange-500 outline-none h-12 rounded-xl text-white px-4 text-sm font-mono" />
            {recentUrls.length > 0 && (
              <div className="pt-1 space-y-1.5">
                <p className="text-[10px] font-bold text-zinc-600 uppercase flex items-center gap-1"><History size={11} /> Récents :</p>
                <div className="flex flex-wrap gap-1.5">
                  {recentUrls.map((u, idx) => (
                    <button key={idx} type="button" disabled={running} onClick={() => setUrl(u)} className="text-[11px] font-mono bg-white/5 hover:bg-orange-500/15 hover:text-orange-400 text-zinc-400 px-2.5 py-1 rounded-lg truncate max-w-full">
                      {u.replace(/^https?:\/\//, "").slice(0, 28)}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
          <div className="space-y-2">
            <div className="flex justify-between items-center">
              <label className="text-[11px] font-bold text-zinc-500 uppercase">Stress Load (Orders)</label>
              <div className="flex gap-1.5">
                {[1, 3, 5, 10].map((n) => (
                  <button key={n} type="button" disabled={running} onClick={() => setOrders(n)} className={`px-2 py-0.5 rounded text-xs font-bold ${orders === n ? "bg-orange-500 text-white" : "bg-white/5 text-zinc-400"}`}>{n}</button>
                ))}
              </div>
            </div>
            <input type="number" min={1} max={Math.max(1, credits)} value={orders} onChange={(e) => setOrders(Math.max(1, Number(e.target.value)))} disabled={running} className="w-full bg-[#111] border border-white/10 focus:border-orange-500 outline-none h-12 rounded-xl text-white px-4 text-sm font-mono" />
          </div>
          {!running ? (
            <button onClick={launch} disabled={!url.trim() || credits === 0} className="w-full h-14 rounded-xl font-black uppercase tracking-wider flex justify-center items-center gap-2 bg-gradient-to-r from-orange-600 to-red-600 hover:from-orange-500 hover:to-red-500 disabled:from-zinc-800 disabled:to-zinc-800 disabled:text-zinc-500 text-white shadow-[0_0_25px_rgba(234,88,12,0.3)]">
              EXECUTE STRIKE <Rocket size={18} />
            </button>
          ) : (
            <button onClick={stopMission} className="w-full h-14 rounded-xl font-black uppercase tracking-wider flex justify-center items-center gap-2 bg-red-600/20 hover:bg-red-600/30 border border-red-500/50 text-red-400">
              <Square size={16} fill="currentColor" /> STOP MISSION
            </button>
          )}
          <div className="flex justify-between text-xs font-bold text-zinc-500">
            <span>-1 crédit / validée</span><span>Solde : <span className="text-orange-500">{credits}</span></span>
          </div>
        </div>

        <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-5 space-y-3">
          <div className="flex justify-between text-xs font-bold text-zinc-400 uppercase"><span>Progression</span><span className="font-mono text-white">{done}/{orders} ({pct}%)</span></div>
          <div className="w-full h-2 bg-zinc-900 rounded-full overflow-hidden"><div className="h-full bg-gradient-to-r from-orange-500 to-emerald-500 transition-all" style={{ width: `${pct}%` }} /></div>
          <div className="grid grid-cols-2 gap-3 pt-1">
            <div className="bg-emerald-500/5 border border-emerald-500/15 rounded-xl p-3 flex justify-between items-center"><span className="text-xs font-bold text-emerald-400">Validées</span><span className="text-xl font-black text-emerald-400">{okCount}</span></div>
            <div className="bg-red-500/5 border border-red-500/15 rounded-xl p-3 flex justify-between items-center"><span className="text-xs font-bold text-red-400">Échecs</span><span className="text-xl font-black text-red-400">{errCount}</span></div>
          </div>
        </div>
      </div>

      <div className="xl:col-span-8 bg-[#050505] border border-white/5 rounded-2xl overflow-hidden flex flex-col">
        <div className="h-1 w-full bg-gradient-to-r from-orange-500 to-red-600" />
        <div className="bg-[#0a0a0a] px-5 py-3.5 flex items-center justify-between border-b border-white/5">
          <div className="flex items-center gap-2">
            <Terminal size={15} className="text-orange-500" /><span className="text-xs font-bold text-zinc-300 uppercase tracking-widest">Live Server Output</span>
            {running && <span className="text-[10px] font-bold bg-orange-500/15 text-orange-400 px-2 py-0.5 rounded-full">RUNNING</span>}
          </div>
          <div className="flex gap-2">
            <button onClick={() => { navigator.clipboard.writeText(logs.map((l) => `[${l.time}] ${l.text}`).join("\n")); setCopied(true); setTimeout(() => setCopied(false), 1800); }} disabled={!logs.length} className="text-xs font-bold text-zinc-400 hover:text-white bg-white/5 px-2.5 py-1.5 rounded-lg flex items-center gap-1 disabled:opacity-30">
              {copied ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />} {copied ? "Copié" : "Copier"}
            </button>
            <button onClick={() => setLogs([])} disabled={!logs.length || running} className="text-xs font-bold text-zinc-400 hover:text-red-400 bg-white/5 px-2.5 py-1.5 rounded-lg flex items-center gap-1 disabled:opacity-30">
              <Trash2 size={13} /> Vider
            </button>
          </div>
        </div>
        <div className="flex-1 p-5 overflow-y-auto h-[460px] md:h-[520px] font-mono text-xs md:text-sm">
          {!logs.length ? (
            <div className="h-full flex flex-col items-center justify-center text-zinc-600 gap-2">
              <Crosshair size={30} className="text-zinc-700" />
              <p>En attente d&apos;une URL cible pour lancer le Sniper...</p>
            </div>
          ) : (
            <div className="space-y-2">
              {logs.map((l, idx) => (
                <div key={idx} className="flex gap-3 border-b border-white/[0.04] pb-2 break-words">
                  <span className="text-zinc-600 shrink-0">[{l.time}]</span>
                  <span className={l.type === "success" ? "text-emerald-400 font-bold" : l.type === "error" ? "text-red-500 font-bold" : l.type === "highlight" ? "text-sky-400" : l.type === "warn" ? "text-amber-400 font-semibold" : l.type === "system" ? "text-zinc-400 font-bold" : "text-zinc-300"}>{l.text}</span>
                </div>
              ))}
              <div ref={endRef} />
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
}

function DashboardView({ stats, credits, orders, onGoSniper }: {
  stats: { total: number; succeeded: number; failed: number; rate: number };
  credits: number; orders: OrderRecord[]; onGoSniper: () => void;
}) {
  const chartData = useMemo(() => {
    if (!orders.length) return [{ day: "Aujourd'hui", validées: 0, échecs: 0 }];
    const map: Record<string, { day: string; validées: number; échecs: number }> = {};
    [...orders].reverse().forEach((o) => {
      if (!map[o.dayLabel]) map[o.dayLabel] = { day: o.dayLabel, validées: 0, échecs: 0 };
      if (o.status === "SUCCESS") map[o.dayLabel].validées++; else map[o.dayLabel].échecs++;
    });
    return Object.values(map);
  }, [orders]);

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      <div className="flex justify-between items-end">
        <div><h2 className="text-2xl font-black text-white">Vue d&apos;Ensemble</h2><p className="text-sm text-zinc-500">Statistiques en temps réel de vos missions.</p></div>
        <button onClick={onGoSniper} className="px-4 py-2 rounded-xl bg-orange-600 hover:bg-orange-500 text-white font-bold text-xs uppercase flex items-center gap-2"><Rocket size={14} /> Nouvelle Mission</button>
      </div>
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <KPI title="Validées" value={String(stats.succeeded)} icon={<CheckCircle2 size={18} className="text-emerald-500" />} />
        <KPI title="Taux Succès" value={`${stats.rate}%`} icon={<Activity size={18} className="text-orange-500" />} />
        <KPI title="Échecs" value={String(stats.failed)} icon={<XCircle size={18} className="text-red-500" />} />
        <KPI title="Crédits" value={String(credits)} icon={<Zap size={18} className="text-amber-400" />} />
      </div>
      <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-6">
        <h3 className="text-xs font-bold text-zinc-400 mb-4 uppercase tracking-widest">Activité des Commandes</h3>
        <div className="h-[260px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData}>
              <XAxis dataKey="day" stroke="#52525b" fontSize={12} tickLine={false} axisLine={false} />
              <YAxis stroke="#52525b" fontSize={12} tickLine={false} axisLine={false} allowDecimals={false} />
              <Tooltip contentStyle={{ backgroundColor: "#111", border: "1px solid #27272a", borderRadius: "8px", color: "#fff" }} />
              <Area type="monotone" dataKey="validées" stroke="#10b981" fill="#10b981" fillOpacity={0.2} strokeWidth={2.5} />
              <Area type="monotone" dataKey="échecs" stroke="#ef4444" fill="#ef4444" fillOpacity={0.15} strokeWidth={2} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}

function OrdersView({ orders, search, onSearch, onClear }: {
  orders: OrderRecord[]; search: string; onSearch: (s: string) => void; onClear: () => void;
}) {
  const [filter, setFilter] = useState<"ALL" | "SUCCESS" | "FAILED">("ALL");
  const list = useMemo(() => {
    const q = search.trim().toLowerCase();
    return orders.filter((o) => (filter === "ALL" || o.status === filter) && (!q || `${o.orderRef} ${o.customerName} ${o.phone} ${o.storeUrl} ${o.reason}`.toLowerCase().includes(q)));
  }, [orders, filter, search]);

  const exportCsv = () => {
    const rows = [["Ref", "Date", "Nom", "Tel", "Statut", "Boutique", "Detail"], ...list.map((o) => [o.orderRef, o.timestamp, o.customerName, o.phone, o.status, o.storeUrl, o.reason.replace(/,/g, " ")])];
    const a = document.createElement("a");
    a.href = encodeURI("data:text/csv;charset=utf-8," + rows.map((r) => r.map((v) => `"${v}"`).join(",")).join("\n"));
    a.download = `ecommatrix_orders_${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
  };

  return (
    <div className="max-w-7xl mx-auto space-y-5">
      <div className="flex flex-wrap justify-between items-center gap-3">
        <h2 className="text-2xl font-black text-white">Commandes (OMS)</h2>
        <div className="flex gap-2">
          <button onClick={exportCsv} disabled={!list.length} className="px-3.5 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-xs font-bold text-white flex items-center gap-1.5 disabled:opacity-30"><Download size={14} /> CSV</button>
          <button onClick={() => confirm("Vider l'historique ?") && onClear()} disabled={!orders.length} className="px-3.5 py-2 rounded-xl bg-red-500/10 text-xs font-bold text-red-400 flex items-center gap-1.5 disabled:opacity-30"><Trash2 size={14} /> Vider</button>
        </div>
      </div>
      <div className="flex flex-wrap gap-2 justify-between">
        <div className="flex gap-2">
          {(["ALL", "SUCCESS", "FAILED"] as const).map((f) => (
            <button key={f} onClick={() => setFilter(f)} className={`px-3 py-1.5 rounded-xl text-xs font-bold ${filter === f ? "bg-orange-600 text-white" : "bg-[#0a0a0a] border border-white/5 text-zinc-400"}`}>
              {f === "ALL" ? "Toutes" : f === "SUCCESS" ? "Validées 🟢" : "Échecs 🔴"}
            </button>
          ))}
        </div>
        <input value={search} onChange={(e) => onSearch(e.target.value)} placeholder="Filtrer..." className="lg:hidden bg-[#0a0a0a] border border-white/10 rounded-xl px-3 py-1.5 text-xs text-white" />
      </div>
      <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl overflow-x-auto">
        {!list.length ? <div className="p-10 text-center text-zinc-500 text-sm">Aucune commande enregistrée.</div> : (
          <table className="w-full text-left text-xs md:text-sm">
            <thead className="bg-[#111] border-b border-white/5 text-[11px] uppercase text-zinc-500">
              <tr><th className="p-4">Réf / Date</th><th className="p-4">Client</th><th className="p-4">Boutique</th><th className="p-4">Statut</th><th className="p-4">Détail</th></tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {list.map((o) => (
                <tr key={o.id} className="hover:bg-white/[0.02]">
                  <td className="p-4 whitespace-nowrap"><div className="font-mono font-bold text-white">{o.orderRef}</div><div className="text-[11px] text-zinc-500">{o.timestamp}</div></td>
                  <td className="p-4 whitespace-nowrap"><div className="font-bold text-zinc-200">{o.customerName}</div><div className="font-mono text-xs text-sky-400">{o.phone}</div></td>
                  <td className="p-4 max-w-[180px] truncate"><a href={o.storeUrl} target="_blank" rel="noreferrer" className="text-zinc-400 hover:text-orange-400 font-mono text-xs flex items-center gap-1 truncate">{o.storeUrl.replace(/^https?:\/\//, "")}<ExternalLink size={11} /></a></td>
                  <td className="p-4">{o.status === "SUCCESS" ? <span className="px-2.5 py-1 rounded-full bg-emerald-500/10 text-emerald-400 text-[11px] font-bold">VALIDÉE</span> : <span className="px-2.5 py-1 rounded-full bg-red-500/10 text-red-400 text-[11px] font-bold">ÉCHEC</span>}</td>
                  <td className="p-4 text-xs text-zinc-400 max-w-xs truncate" title={o.reason}>{o.reason}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}

function ClientsView({ orders, search }: { orders: OrderRecord[]; search: string }) {
  const list = useMemo(() => {
    const q = search.trim().toLowerCase();
    return orders.filter((o) => !q || `${o.customerName} ${o.phone} ${o.location}`.toLowerCase().includes(q));
  }, [orders, search]);
  return (
    <div className="max-w-7xl mx-auto space-y-5">
      <h2 className="text-2xl font-black text-white">Identités DZ Injectées</h2>
      {!list.length ? <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-10 text-center text-zinc-500 text-sm">Aucune identité générée.</div> : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {list.map((c) => (
            <div key={c.id} className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-5 space-y-3">
              <div className="flex justify-between items-center">
                <div><h4 className="font-bold text-white text-sm">{c.customerName}</h4><p className="font-mono text-xs text-sky-400">{c.phone}</p></div>
                <span className={`w-2.5 h-2.5 rounded-full ${c.status === "SUCCESS" ? "bg-emerald-500" : "bg-red-500"}`} />
              </div>
              <div className="text-xs text-zinc-500 border-t border-white/5 pt-2 flex justify-between"><span className="truncate max-w-[65%]">{c.location}</span><span className="font-mono">{c.orderRef}</span></div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function SettingsView({ apiUrl, onApiChange, credits, onAddCredits, onResetCredits, onClearAll, serverState, onPing }: {
  apiUrl: string; onApiChange: (u: string) => void; credits: number;
  onAddCredits: (n: number) => void; onResetCredits: () => void;
  onClearAll: () => void; serverState: ServerState; onPing: () => void;
}) {
  const [draft, setDraft] = useState(apiUrl);
  const [saved, setSaved] = useState(false);
  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <h2 className="text-2xl font-black text-white">Paramètres</h2>
      <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-6 space-y-4">
        <div className="flex items-center gap-2 font-bold text-white"><Server size={18} className="text-orange-500" /> Serveur Render API</div>
        <div className="flex flex-col sm:flex-row gap-3">
          <input value={draft} onChange={(e) => setDraft(e.target.value)} className="flex-1 bg-[#111] border border-white/10 rounded-xl px-4 h-11 text-sm font-mono text-white outline-none focus:border-orange-500" />
          <button onClick={() => { onApiChange(draft.trim() || DEFAULT_API); setSaved(true); setTimeout(() => setSaved(false), 1800); }} className="px-5 h-11 rounded-xl bg-orange-600 hover:bg-orange-500 text-white font-bold text-xs uppercase">{saved ? "Sauvegardé ✓" : "Enregistrer"}</button>
        </div>
        <div className="flex justify-between items-center pt-2 border-t border-white/5 text-xs">
          <span className="text-zinc-500">Statut : <strong className={serverState === "online" ? "text-emerald-400" : serverState === "offline" ? "text-red-400" : "text-zinc-300"}>{serverState}</strong></span>
          <button onClick={onPing} className="px-3.5 py-2 rounded-xl bg-white/5 hover:bg-white/10 font-bold text-white flex items-center gap-2"><RefreshCw size={13} className={serverState === "checking" ? "animate-spin" : ""} /> Tester &amp; Réveiller</button>
        </div>
      </div>
      <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-6 space-y-4">
        <div className="flex justify-between items-center font-bold text-white"><span>Crédits Sniper</span><span className="text-orange-500 text-xl font-black">{credits} CR</span></div>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => onAddCredits(50)} className="px-4 py-2 rounded-xl bg-emerald-500/10 text-emerald-400 text-xs font-bold flex items-center gap-1"><Plus size={14} /> +50</button>
          <button onClick={() => onAddCredits(200)} className="px-4 py-2 rounded-xl bg-emerald-500/10 text-emerald-400 text-xs font-bold flex items-center gap-1"><Plus size={14} /> +200</button>
          <button onClick={onResetCredits} className="px-4 py-2 rounded-xl bg-white/5 text-zinc-300 text-xs font-bold">Reset 100</button>
        </div>
      </div>
      <div className="bg-[#0a0a0a] border border-red-500/15 rounded-2xl p-6 flex justify-between items-center gap-4">
        <div><h4 className="text-sm font-bold text-red-400">Nettoyer l&apos;historique local</h4><p className="text-xs text-zinc-500">Efface les commandes et URLs récentes.</p></div>
        <button onClick={() => confirm("Tout effacer ?") && onClearAll()} className="px-4 py-2 rounded-xl bg-red-500/15 text-red-400 text-xs font-bold flex items-center gap-1.5"><Trash2 size={14} /> Réinitialiser</button>
      </div>
    </div>
  );
}

function NavBtn({ icon, text, active, onClick, badge, count }: {
  icon: React.ReactNode; text: string; active: boolean; onClick: () => void; badge?: string; count?: number;
}) {
  return (
    <div onClick={onClick} className={`flex items-center justify-between px-4 py-3 rounded-xl cursor-pointer transition-all ${active ? "bg-orange-600/10 text-orange-500 border border-orange-500/25" : "text-zinc-400 hover:text-white hover:bg-white/5 border border-transparent"}`}>
      <div className="flex items-center gap-3">{icon}<span className="font-bold">{text}</span></div>
      {badge && <span className="text-[9px] font-black px-1.5 py-0.5 rounded bg-orange-500/20 text-orange-400">{badge}</span>}
      {count !== undefined && <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded-full bg-white/10 text-zinc-300">{count}</span>}
    </div>
  );
}

function KPI({ title, value, icon }: { title: string; value: string; icon: React.ReactNode }) {
  return (
    <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-5">
      <div className="p-2 bg-white/5 rounded-xl w-fit mb-3">{icon}</div>
      <p className="text-[11px] font-bold text-zinc-500 uppercase">{title}</p>
      <h3 className="text-2xl md:text-3xl font-black text-white">{value}</h3>
    </div>
  );
}

// END_OF_FILE_OK
