"use client";

import React, { useState, useEffect, useRef, useMemo } from "react";
import { motion } from "framer-motion";
import {
  LayoutDashboard,
  ShoppingCart,
  Crosshair,
  Users,
  Settings,
  Search,
  Activity,
  Target,
  Zap,
  CheckCircle2,
  XCircle,
  Rocket,
  Square,
  Trash2,
  Copy,
  Check,
  Clock,
  ExternalLink,
  RefreshCw,
  Download,
  Plus,
  TrendingUp,
  Terminal,
  Server,
  History,
  ShieldCheck,
} from "lucide-react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

// ==========================================
// TYPES
// ==========================================
type TabKey = "Dashboard" | "OMS" | "GhostOrder" | "Clients" | "Settings";

interface LogEntry {
  time: string;
  text: string;
  type: "system" | "info" | "highlight" | "success" | "error" | "warn";
}

interface OrderRecord {
  id: string;
  orderRef: string;
  customerName: string;
  phone: string;
  location: string;
  storeUrl: string;
  status: "SUCCESS" | "FAILED";
  reason: string;
  timestamp: string;
  dayLabel: string;
}

const DEFAULT_API_URL = "https://tapyach-api.onrender.com";

export default function EcomMatrixDashboard() {
  const [activeTab, setActiveTab] = useState<TabKey>("GhostOrder");
  const [searchQuery, setSearchQuery] = useState("");
  const [credits, setCredits] = useState<number>(100);
  const [apiUrl, setApiUrl] = useState<string>(DEFAULT_API_URL);
  const [ordersHistory, setOrdersHistory] = useState<OrderRecord[]>([]);
  const [recentUrls, setRecentUrls] = useState<string[]>([]);
  const [hydrated, setHydrated] = useState(false);
  const [serverState, setServerState] = useState<"idle" | "checking" | "online" | "offline">("idle");

  // Hydratation sécurisée depuis localStorage (évite les erreurs SSR Next.js)
  useEffect(() => {
    try {
      const savedCredits = localStorage.getItem("em_credits");
      const savedHistory = localStorage.getItem("em_orders_history");
      const savedUrls = localStorage.getItem("em_recent_urls");
      const savedApi = localStorage.getItem("em_api_url");

      if (savedCredits !== null) setCredits(Number(savedCredits));
      if (savedHistory) setOrdersHistory(JSON.parse(savedHistory));
      if (savedUrls) setRecentUrls(JSON.parse(savedUrls));
      if (savedApi) setApiUrl(savedApi);
    } catch {
      // Ignore storage errors
    }
    setHydrated(true);
  }, []);

  useEffect(() => {
    if (!hydrated) return;
    try {
      localStorage.setItem("em_credits", String(credits));
      localStorage.setItem("em_orders_history", JSON.stringify(ordersHistory));
      localStorage.setItem("em_recent_urls", JSON.stringify(recentUrls));
      localStorage.setItem("em_api_url", apiUrl);
    } catch {
      // Ignore storage errors
    }
  }, [credits, ordersHistory, recentUrls, apiUrl, hydrated]);

  const handleRecordOrder = (record: OrderRecord) => {
    setOrdersHistory((prev) => [record, ...prev].slice(0, 300));
    if (record.status === "SUCCESS") {
      setCredits((prev) => Math.max(0, prev - 1));
    }
  };

  const handleSaveRecentUrl = (newUrl: string) => {
    setRecentUrls((prev) => {
      const filtered = prev.filter((u) => u !== newUrl);
      return [newUrl, ...filtered].slice(0, 5);
    });
  };

  const pingServer = async () => {
    setServerState("checking");
    try {
      const cleanBase = apiUrl.replace(/\/+$/, "");
      const res = await fetch(`${cleanBase}/launch`, { method: "POST" });
      if (res.ok) {
        setServerState("online");
      } else {
        setServerState("offline");
      }
    } catch {
      setServerState("offline");
    }
  };

  // Statistiques globales calculées depuis l'historique réel
  const stats = useMemo(() => {
    const total = ordersHistory.length;
    const succeeded = ordersHistory.filter((o) => o.status === "SUCCESS").length;
    const failed = total - succeeded;
    const rate = total > 0 ? Math.round((succeeded / total) * 100) : 0;
    return { total, succeeded, failed, rate };
  }, [ordersHistory]);

  return (
    <div className="min-h-screen bg-[#020202] text-zinc-300 font-sans flex flex-col md:flex-row selection:bg-orange-500/30">
      {/* SIDEBAR DESKTOP */}
      <aside className="w-64 border-r border-white/5 bg-[#050505] p-6 hidden md:flex flex-col shrink-0">
        <div className="flex items-center gap-3 mb-10">
          <div className="bg-gradient-to-br from-orange-500 to-red-600 p-2.5 rounded-xl shadow-[0_0_20px_rgba(234,88,12,0.35)]">
            <Activity size={20} className="text-white" />
          </div>
          <div>
            <h1 className="text-xl font-black tracking-tight text-white uppercase italic leading-none">
              ECOM<span className="text-orange-500">MATRIX</span>
            </h1>
            <span className="text-[10px] font-bold tracking-widest text-zinc-500 uppercase">
              Sniper OS v2.0
            </span>
          </div>
        </div>

        <nav className="flex-1 space-y-2 text-sm font-medium">
          <NavItem
            icon={<Crosshair size={18} />}
            text="GhostOrder (Sniper)"
            active={activeTab === "GhostOrder"}
            onClick={() => setActiveTab("GhostOrder")}
            badge="LIVE"
          />
          <NavItem
            icon={<LayoutDashboard size={18} />}
            text="Dashboard"
            active={activeTab === "Dashboard"}
            onClick={() => setActiveTab("Dashboard")}
          />
          <NavItem
            icon={<ShoppingCart size={18} />}
            text="Commandes (OMS)"
            active={activeTab === "OMS"}
            onClick={() => setActiveTab("OMS")}
            count={stats.total > 0 ? stats.total : undefined}
          />
          <NavItem
            icon={<Users size={18} />}
            text="Clients & Identités"
            active={activeTab === "Clients"}
            onClick={() => setActiveTab("Clients")}
          />
        </nav>

        {/* Carte Crédits dans la sidebar */}
        <div className="mb-4 p-4 rounded-xl bg-gradient-to-br from-[#0e0e0e] to-[#080808] border border-white/5">
          <div className="flex items-center justify-between text-xs text-zinc-400 mb-1">
            <span className="font-bold uppercase tracking-wider">Crédits Sniper</span>
            <Zap size={14} className="text-orange-500" />
          </div>
          <div className="flex items-baseline justify-between">
            <span className="text-2xl font-black text-white">{credits}</span>
            <button
              onClick={() => setActiveTab("Settings")}
              className="text-[11px] font-bold text-orange-500 hover:text-orange-400 transition-colors"
            >
              + Recharger
            </button>
          </div>
        </div>

        <div className="border-t border-white/5 pt-4">
          <NavItem
            icon={<Settings size={18} />}
            text="Paramètres"
            active={activeTab === "Settings"}
            onClick={() => setActiveTab("Settings")}
          />
        </div>
      </aside>

      {/* MAIN AREA */}
      <main className="flex-1 flex flex-col min-h-screen md:h-screen overflow-hidden pb-20 md:pb-0">
        {/* TOP HEADER */}
        <header className="h-16 md:h-20 border-b border-white/5 bg-[#050505]/90 backdrop-blur flex items-center justify-between px-4 md:px-8 shrink-0">
          {/* Logo Mobile */}
          <div className="flex items-center gap-2 md:hidden">
            <div className="bg-gradient-to-br from-orange-500 to-red-600 p-1.5 rounded-lg">
              <Activity size={16} className="text-white" />
            </div>
            <span className="font-black text-white italic text-base">
              ECOM<span className="text-orange-500">MATRIX</span>
            </span>
          </div>

          {/* Search Bar Desktop */}
          <div className="relative w-96 hidden lg:block">
            <Search
              className="absolute left-3.5 top-1/2 -translate-y-1/2 text-zinc-500"
              size={16}
            />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => {
                setSearchQuery(e.target.value);
                if (activeTab === "GhostOrder" || activeTab === "Settings") {
                  setActiveTab("OMS");
                }
              }}
              placeholder="Chercher commande, nom, tél, boutique..."
              className="w-full bg-[#111] border border-white/10 rounded-full h-10 pl-10 pr-4 text-sm text-white placeholder:text-zinc-600 focus:outline-none focus:border-orange-500/60 transition-colors"
            />
          </div>

          {/* Right Status Controls */}
          <div className="flex items-center gap-3">
            <button
              onClick={pingServer}
              title="Cliquer pour tester et réveiller le serveur Render"
              className={`flex items-center gap-2 px-3.5 py-1.5 rounded-full border text-xs font-bold transition-all ${
                serverState === "online"
                  ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                  : serverState === "offline"
                  ? "bg-red-500/10 border-red-500/30 text-red-400"
                  : "bg-orange-500/10 border-orange-500/20 text-orange-400 hover:bg-orange-500/20"
              }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  serverState === "online"
                    ? "bg-emerald-500"
                    : serverState === "offline"
                    ? "bg-red-500"
                    : "bg-orange-500 animate-pulse"
                }`}
              />
              <span className="hidden sm:inline">
                {serverState === "checking"
                  ? "Ping Render..."
                  : serverState === "online"
                  ? "Render Online"
                  : serverState === "offline"
                  ? "Render Hors-Ligne"
                  : "Live Services"}
              </span>
            </button>

            <div className="px-3 py-1.5 rounded-full bg-white/5 border border-white/10 text-xs font-bold text-white md:hidden">
              {credits} CR
            </div>

            <div className="w-9 h-9 md:w-10 md:h-10 rounded-full bg-gradient-to-tr from-zinc-800 to-zinc-700 border border-white/10 flex items-center justify-center font-black text-xs md:text-sm text-white shadow-inner">
              DZ
            </div>
          </div>
        </header>

        {/* CONTENT AREA */}
        <div className="flex-1 overflow-y-auto p-4 md:p-8 bg-[#020202]">
          {activeTab === "GhostOrder" && (
            <GhostOrderModule
              apiUrl={apiUrl}
              credits={credits}
              recentUrls={recentUrls}
              onSaveUrl={handleSaveRecentUrl}
              onRecordOrder={handleRecordOrder}
            />
          )}

          {activeTab === "Dashboard" && (
            <DashboardOverview
              stats={stats}
              credits={credits}
              ordersHistory={ordersHistory}
              onGoSniper={() => setActiveTab("GhostOrder")}
            />
          )}

          {activeTab === "OMS" && (
            <OrdersOMSModule
              orders={ordersHistory}
              searchQuery={searchQuery}
              onSearchChange={setSearchQuery}
              onClearHistory={() => setOrdersHistory([])}
            />
          )}

          {activeTab === "Clients" && (
            <ClientsModule orders={ordersHistory} searchQuery={searchQuery} />
          )}

          {activeTab === "Settings" && (
            <SettingsModule
              apiUrl={apiUrl}
              onApiUrlChange={setApiUrl}
              credits={credits}
              onAddCredits={(amt) => setCredits((c) => c + amt)}
              onResetCredits={() => setCredits(100)}
              onClearAll={() => {
                setOrdersHistory([]);
                setRecentUrls([]);
              }}
              serverState={serverState}
              onPingServer={pingServer}
            />
          )}
        </div>
      </main>

      {/* MOBILE BOTTOM NAVIGATION */}
      <nav className="md:hidden fixed bottom-0 left-0 right-0 bg-[#070707]/95 backdrop-blur border-t border-white/10 px-2 py-2 flex justify-around items-center z-50">
        <MobileNavBtn
          icon={<Crosshair size={18} />}
          label="Sniper"
          active={activeTab === "GhostOrder"}
          onClick={() => setActiveTab("GhostOrder")}
        />
        <MobileNavBtn
          icon={<LayoutDashboard size={18} />}
          label="Stats"
          active={activeTab === "Dashboard"}
          onClick={() => setActiveTab("Dashboard")}
        />
        <MobileNavBtn
          icon={<ShoppingCart size={18} />}
          label="OMS"
          active={activeTab === "OMS"}
          onClick={() => setActiveTab("OMS")}
        />
        <MobileNavBtn
          icon={<Users size={18} />}
          label="Clients"
          active={activeTab === "Clients"}
          onClick={() => setActiveTab("Clients")}
        />
        <MobileNavBtn
          icon={<Settings size={18} />}
          label="Config"
          active={activeTab === "Settings"}
          onClick={() => setActiveTab("Settings")}
        />
      </nav>
    </div>
  );
}

// ==========================================
// 1. MODULE : GHOSTORDER (SNIPER PRO)
// ==========================================
interface GhostOrderProps {
  apiUrl: string;
  credits: number;
  recentUrls: string[];
  onSaveUrl: (url: string) => void;
  onRecordOrder: (order: OrderRecord) => void;
}

function GhostOrderModule({
  apiUrl,
  credits,
  recentUrls,
  onSaveUrl,
  onRecordOrder,
}: GhostOrderProps) {
  const [url, setUrl] = useState("");
  const [orders, setOrders] = useState(1);
  const [isLaunching, setIsLaunching] = useState(false);
  const [liveLogs, setLiveLogs] = useState<LogEntry[]>([]);
  const [sessionSuccess, setSessionSuccess] = useState(0);
  const [sessionFailed, setSessionFailed] = useState(0);
  const [copied, setCopied] = useState(false);

  const eventSourceRef = useRef<EventSource | null>(null);
  const logsEndRef = useRef<HTMLDivElement>(null);

  // Ref temporaire pour assembler chaque commande en cours depuis les logs
  const currentOrderMeta = useRef({
    name: "Client DZ",
    phone: "N/A",
    location: "Algérie",
  });

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [liveLogs]);

  // Fermer la connexion SSE proprement si l'utilisateur change d'onglet
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, []);

  const addLog = (text: string, type: LogEntry["type"] = "info") => {
    setLiveLogs((prev) => [
      ...prev,
      { time: new Date().toLocaleTimeString(), text, type },
    ]);
  };

  const handleStop = () => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }
    setIsLaunching(false);
    addLog("🛑 Mission arrêtée manuellement par l'utilisateur.", "warn");
  };

  const handleCopyLogs = () => {
    const plain = liveLogs.map((l) => `[${l.time}] ${l.text}`).join("\n");
    navigator.clipboard.writeText(plain);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleLaunch = () => {
    const cleanUrl = url.trim();
    if (!cleanUrl || !cleanUrl.startsWith("http")) {
      return alert("⚠️ Veuillez entrer une URL de produit valide (ex: https://...) !");
    }
    if (orders < 1) {
      return alert("⚠️ Choisissez au moins 1 commande.");
    }
    if (credits < 1) {
      return alert("❌ Crédits insuffisants ! Rechargez dans Paramètres.");
    }

    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }

    onSaveUrl(cleanUrl);
    setIsLaunching(true);
    setSessionSuccess(0);
    setSessionFailed(0);
    currentOrderMeta.current = { name: "Client DZ", phone: "N/A", location: "Algérie" };

    setLiveLogs([
      {
        time: new Date().toLocaleTimeString(),
        text: `Connexion au serveur GHOSTORDER (${apiUrl})...`,
        type: "system",
      },
    ]);

    const cleanBase = apiUrl.replace(/\/+$/, "");
    const streamUrl = `${cleanBase}/stream?url=${encodeURIComponent(cleanUrl)}&orders=${orders}`;
    const eventSource = new EventSource(streamUrl);
    eventSourceRef.current = eventSource;

    eventSource.onmessage = (event) => {
      if (!event.data) return;
      try {
        const data = JSON.parse(event.data);
        const msg: string = data.msg || "";

        // Capturer les infos de la commande en cours
        if (msg.includes("▶️ [COMMANDE")) {
          currentOrderMeta.current = { name: "Client DZ", phone: "N/A", location: "Algérie" };
        }
        const nameMatch = msg.match(/Nom injecté\s*:\s*(.+)/i);
        if (nameMatch) currentOrderMeta.current.name = nameMatch[1].trim();

        const phoneMatch = msg.match(/Tél injecté.*?:\s*(\d+)/i);
        if (phoneMatch) currentOrderMeta.current.phone = phoneMatch[1].trim();

        const locMatch = msg.match(/(?:Listes <select> choisies|Menu React ->)\s*:?\s*(.+)/i);
        if (locMatch) currentOrderMeta.current.location = locMatch[1].trim();

        if (data.type === "error") {
          addLog(msg, "error");
          eventSource.close();
          eventSourceRef.current = null;
          setIsLaunching(false);
        } else if (data.type === "success") {
          addLog(msg, "success");
          eventSource.close();
          eventSourceRef.current = null;
          setIsLaunching(false);
        } else {
          let logType: LogEntry["type"] = "info";

          if (msg.includes("🟢")) {
            logType = "success";
            setSessionSuccess((s) => s + 1);
            const ordRefMatch = msg.match(/(ORD-[A-Z0-9-]+)/i);
            const now = new Date();
            onRecordOrder({
              id: `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
              orderRef: ordRefMatch ? ordRefMatch[1] : `SNP-${now.getTime().toString().slice(-5)}`,
              customerName: currentOrderMeta.current.name,
              phone: currentOrderMeta.current.phone,
              location: currentOrderMeta.current.location,
              storeUrl: cleanUrl,
              status: "SUCCESS",
              reason: msg.replace(/^.*?:/, "").trim(),
              timestamp: now.toLocaleString("fr-FR"),
              dayLabel: now.toLocaleDateString("fr-FR", { weekday: "short", day: "2-digit" }),
            });
          } else if (msg.includes("🔴") || msg.includes("❌")) {
            logType = "error";
            if (msg.includes("[RÉSULTAT") || msg.includes("[ERREUR")) {
              setSessionFailed((f) => f + 1);
              const now = new Date();
              onRecordOrder({
                id: `${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
                orderRef: `ERR-${now.getTime().toString().slice(-5)}`,
                customerName: currentOrderMeta.current.name,
                phone: currentOrderMeta.current.phone,
                location: currentOrderMeta.current.location,
                storeUrl: cleanUrl,
                status: "FAILED",
                reason: msg.replace(/^.*?:/, "").trim(),
                timestamp: now.toLocaleString("fr-FR"),
                dayLabel: now.toLocaleDateString("fr-FR", { weekday: "short", day: "2-digit" }),
              });
            }
          } else if (msg.includes("✅")) {
            logType = "success";
          } else if (msg.includes("👁️") || msg.includes("🎯") || msg.includes("🌍")) {
            logType = "highlight";
          } else if (msg.includes("🔎") || msg.includes("⚠️")) {
            logType = "warn";
          }

          addLog(msg, logType);
        }
      } catch {
        // Ignore malformed SSE chunks
      }
    };

    eventSource.onerror = () => {
      addLog("Fin de la transmission Live (Serveur déconnecté ou mission achevée).", "system");
      eventSource.close();
      eventSourceRef.current = null;
      setIsLaunching(false);
    };
  };

  const completedCount = sessionSuccess + sessionFailed;
  const progressPercent =
    orders > 0 ? Math.min(100, Math.round((completedCount / orders) * 100)) : 0;

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.99 }}
      animate={{ opacity: 1, scale: 1 }}
      className="grid grid-cols-1 xl:grid-cols-12 gap-6 max-w-7xl mx-auto"
    >
      {/* PANNEAU DE CONTRÔLE */}
      <div className="xl:col-span-4 space-y-5">
        <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-6 shadow-2xl relative overflow-hidden">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2.5">
              <div className="p-2 rounded-lg bg-orange-500/10 border border-orange-500/20">
                <Target size={18} className="text-orange-500" />
              </div>
              <h3 className="text-base font-black tracking-wider text-white uppercase">
                Target Config
              </h3>
            </div>
            <span className="text-[11px] font-mono text-zinc-500 bg-white/5 px-2.5 py-1 rounded-md">
              V7 Engine
            </span>
          </div>

          <div className="space-y-5">
            {/* URL Input */}
            <div className="space-y-2">
              <label className="text-[11px] font-bold text-zinc-500 uppercase tracking-widest">
                Store Product URL
              </label>
              <input
                type="text"
                placeholder="https://store.com/product"
                className="w-full bg-[#111] border border-white/10 focus:border-orange-500 outline-none h-12 rounded-xl text-white px-4 text-sm font-mono transition-colors"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                disabled={isLaunching}
              />

              {/* Recent Targets Quick Chips */}
              {recentUrls.length > 0 && (
                <div className="pt-1">
                  <p className="text-[10px] font-bold text-zinc-600 uppercase tracking-wider mb-1.5 flex items-center gap-1">
                    <History size={11} /> Cibles récentes :
                  </p>
                  <div className="flex flex-wrap gap-1.5">
                    {recentUrls.map((item, idx) => {
                      let shortHost = item;
                      try {
                        const parsed = new URL(item);
                        shortHost = `${parsed.hostname.replace("www.", "")}${parsed.pathname.slice(0, 14)}`;
                      } catch {
                        shortHost = item.slice(0, 26);
                      }
                      return (
                        <button
                          key={idx}
                          type="button"
                          disabled={isLaunching}
                          onClick={() => setUrl(item)}
                          className="text-[11px] font-mono bg-white/5 hover:bg-orange-500/15 hover:text-orange-400 border border-white/5 hover:border-orange-500/30 text-zinc-400 px-2.5 py-1 rounded-lg transition-all truncate max-w-full"
                        >
                          {shortHost}
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}
            </div>

            {/* Stress Load */}
            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <label className="text-[11px] font-bold text-zinc-500 uppercase tracking-widest">
                  Stress Load (Orders)
                </label>
                <div className="flex gap-1.5">
                  {[1, 3, 5, 10].map((preset) => (
                    <button
                      key={preset}
                      type="button"
                      disabled={isLaunching}
                      onClick={() => setOrders(preset)}
                      className={`px-2 py-0.5 rounded-md text-xs font-bold transition-all ${
                        orders === preset
                          ? "bg-orange-500 text-white"
                          : "bg-white/5 text-zinc-400 hover:text-white"
                      }`}
                    >
                      {preset}
                    </button>
                  ))}
                </div>
              </div>
              <input
                type="number"
                min={1}
                max={Math.max(1, credits)}
                className="w-full bg-[#111] border border-white/10 focus:border-orange-500 outline-none h-12 rounded-xl text-white px-4 text-sm font-mono transition-colors"
                value={orders}
                onChange={(e) => setOrders(Math.max(1, Number(e.target.value)))}
                disabled={isLaunching}
              />
            </div>

            {/* Action Buttons */}
            <div className="space-y-2.5 pt-1">
              {!isLaunching ? (
                <button
                  onClick={handleLaunch}
                  disabled={!url.trim() || credits === 0}
                  className="w-full h-14 rounded-xl text-base font-black uppercase tracking-wider flex justify-center items-center gap-2.5 transition-all bg-gradient-to-r from-orange-600 to-red-600 hover:from-orange-500 hover:to-red-500 disabled:from-zinc-800 disabled:to-zinc-800 disabled:text-zinc-500 text-white shadow-[0_0_25px_rgba(234,88,12,0.3)] active:scale-[0.98]"
                >
                  EXECUTE STRIKE <Rocket size={19} />
                </button>
              ) : (
                <button
                  onClick={handleStop}
                  className="w-full h-14 rounded-xl text-base font-black uppercase tracking-wider flex justify-center items-center gap-2.5 transition-all bg-red-600/20 hover:bg-red-600/30 border border-red-500/50 text-red-400 active:scale-[0.98]"
                >
                  <Square size={16} fill="currentColor" /> STOP MISSION
                </button>
              )}

              <div className="flex items-center justify-between text-xs font-bold text-zinc-500 pt-1 px-1">
                <span>Facturation : -1 crédit / validée</span>
                <span>
                  Solde : <span className="text-orange-500">{credits}</span>
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* LIVE SESSION TELEMETRY */}
        <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between text-xs font-bold uppercase tracking-wider text-zinc-400">
            <span>Progression Session</span>
            <span className="font-mono text-white">
              {completedCount} / {orders} ({progressPercent}%)
            </span>
          </div>
          <div className="w-full h-2 bg-zinc-900 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-orange-500 to-emerald-500 transition-all duration-500"
              style={{ width: `${progressPercent}%` }}
            />
          </div>
          <div className="grid grid-cols-2 gap-3 pt-1">
            <div className="bg-emerald-500/5 border border-emerald-500/15 rounded-xl p-3 flex items-center justify-between">
              <span className="text-xs font-bold text-emerald-400">Validées</span>
              <span className="text-xl font-black text-emerald-400">{sessionSuccess}</span>
            </div>
            <div className="bg-red-500/5 border border-red-500/15 rounded-xl p-3 flex items-center justify-between">
              <span className="text-xs font-bold text-red-400">Échecs</span>
              <span className="text-xl font-black text-red-400">{sessionFailed}</span>
            </div>
          </div>
        </div>
      </div>

      {/* CONSOLE LIVE (TERMINAL) */}
      <div className="xl:col-span-8 bg-[#050505] border border-white/5 rounded-2xl overflow-hidden flex flex-col shadow-2xl">
        <div className="h-1 w-full bg-gradient-to-r from-orange-500 via-red-600 to-orange-500" />
        <div className="bg-[#0a0a0a] px-5 py-3.5 flex items-center justify-between border-b border-white/5">
          <div className="flex items-center gap-2.5">
            <Terminal size={15} className="text-orange-500" />
            <span className="text-xs font-bold text-zinc-300 tracking-widest uppercase">
              Live Server Output
            </span>
            {isLaunching && (
              <span className="flex items-center gap-1.5 text-[10px] font-bold bg-orange-500/15 text-orange-400 px-2 py-0.5 rounded-full">
                <Zap size={10} className="animate-pulse" /> RUNNING
              </span>
            )}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={handleCopyLogs}
              disabled={liveLogs.length === 0}
              className="flex items-center gap-1.5 text-xs font-bold text-zinc-400 hover:text-white bg-white/5 hover:bg-white/10 disabled:opacity-30 px-2.5 py-1.5 rounded-lg transition-colors"
            >
              {copied ? <Check size={13} className="text-emerald-400" /> : <Copy size={13} />}
              <span className="hidden sm:inline">{copied ? "Copié" : "Copier"}</span>
            </button>
            <button
              onClick={() => setLiveLogs([])}
              disabled={liveLogs.length === 0 || isLaunching}
              className="flex items-center gap-1.5 text-xs font-bold text-zinc-400 hover:text-red-400 bg-white/5 hover:bg-red-500/10 disabled:opacity-30 px-2.5 py-1.5 rounded-lg transition-colors"
            >
              <Trash2 size={13} />
              <span className="hidden sm:inline">Vider</span>
            </button>
          </div>
        </div>

        <div className="flex-1 p-5 overflow-y-auto h-[460px] md:h-[520px] font-mono text-xs md:text-sm leading-relaxed">
          {liveLogs.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-zinc-600 gap-3">
              <div className="p-4 rounded-2xl bg-white/[0.02] border border-white/5">
                <Crosshair size={32} className="text-zinc-700" />
              </div>
              <p className="text-sm font-medium text-zinc-500">
                En attente d&apos;une URL cible pour lancer le Sniper...
              </p>
              <p className="text-xs text-zinc-700">
                Compatible Shopify • MatrixEcom • YouCan • Ayor • Landing Pages
              </p>
            </div>
          ) : (
            <div className="space-y-2.5">
              {liveLogs.map((entry, index) => (
                <div
                  key={index}
                  className="flex gap-3 border-b border-white/[0.04] pb-2 break-words"
                >
                  <span className="text-zinc-600 shrink-0 select-none">[{entry.time}]</span>
                  <span
                    className={`
                      ${entry.type === "system" ? "text-zinc-400 font-bold" : ""}
                      ${entry.type === "info" ? "text-zinc-300" : ""}
                      ${entry.type === "highlight" ? "text-sky-400" : ""}
                      ${entry.type === "warn" ? "text-amber-400 font-semibold" : ""}
                      ${entry.type === "success" ? "text-emerald-400 font-bold" : ""}
                      ${entry.type === "error" ? "text-red-500 font-bold" : ""}
                    `}
                  >
                    {entry.text}
                  </span>
                </div>
              ))}
              <div ref={logsEndRef} />
            </div>
          )}
        </div>
      </div>
    </motion.div>
  );
}

// ==========================================
// 2. MODULE : DASHBOARD ANALYTICS RÉEL
// ==========================================
function DashboardOverview({
  stats,
  credits,
  ordersHistory,
  onGoSniper,
}: {
  stats: { total: number; succeeded: number; failed: number; rate: number };
  credits: number;
  ordersHistory: OrderRecord[];
  onGoSniper: () => void;
}) {
  const chartData = useMemo(() => {
    if (ordersHistory.length === 0) {
      return [
        { day: "Lun", validées: 0, échecs: 0 },
        { day: "Mar", validées: 0, échecs: 0 },
        { day: "Mer", validées: 0, échecs: 0 },
      ];
    }
    const grouped: Record<string, { day: string; validées: number; échecs: number }> = {};
    [...ordersHistory].reverse().forEach((item) => {
      if (!grouped[item.dayLabel]) {
        grouped[item.dayLabel] = { day: item.dayLabel, validées: 0, échecs: 0 };
      }
      if (item.status === "SUCCESS") grouped[item.dayLabel].validées += 1;
      else grouped[item.dayLabel].échecs += 1;
    });
    return Object.values(grouped);
  }, [ordersHistory]);

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="max-w-7xl mx-auto space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <h2 className="text-2xl md:text-3xl font-black text-white tracking-tight">
            Vue d&apos;Ensemble Sniper
          </h2>
          <p className="text-sm text-zinc-500 mt-1">
            Statistiques calculées en temps réel sur vos missions exécutées.
          </p>
        </div>
        <button
          onClick={onGoSniper}
          className="px-4 py-2.5 rounded-xl bg-orange-600 hover:bg-orange-500 text-white font-bold text-xs uppercase tracking-wider flex items-center gap-2 w-fit transition-colors"
        >
          <Rocket size={15} /> Nouvelle Mission
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard
          title="Commandes Validées"
          value={String(stats.succeeded)}
          icon={<CheckCircle2 size={20} className="text-emerald-500" />}
          sub="Confirmées 100%"
        />
        <KPICard
          title="Taux de Succès"
          value={`${stats.rate}%`}
          icon={<TrendingUp size={20} className="text-orange-500" />}
          sub={`${stats.total} tentatives`}
        />
        <KPICard
          title="Échecs / Bloquées"
          value={String(stats.failed)}
          icon={<XCircle size={20} className="text-red-500" />}
          sub="0 crédit débité"
        />
        <KPICard
          title="Crédits Disponibles"
          value={String(credits)}
          icon={<Zap size={20} className="text-amber-400" />}
          sub="Solde actif"
        />
      </div>

      <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-6 shadow-xl">
        <h3 className="text-xs font-bold text-zinc-400 mb-6 uppercase tracking-widest">
          Activité des Commandes par Jour
        </h3>
        <div className="h-[280px] w-full">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="colorValid" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#10b981" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#10b981" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="colorFail" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#ef4444" stopOpacity={0.25} />
                  <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
                </linearGradient>
              </defs>
              <XAxis
                dataKey="day"
                stroke="#52525b"
                fontSize={12}
                tickLine={false}
                axisLine={false}
              />
              <YAxis
                stroke="#52525b"
                fontSize={12}
                tickLine={false}
                axisLine={false}
                allowDecimals={false}
              />
              <Tooltip
                contentStyle={{
                  backgroundColor: "#111",
                  border: "1px solid #27272a",
                  borderRadius: "10px",
                  color: "#fff",
                }}
              />
              <Area
                type="monotone"
                dataKey="validées"
                stroke="#10b981"
                strokeWidth={2.5}
                fillOpacity={1}
                fill="url(#colorValid)"
              />
              <Area
                type="monotone"
                dataKey="échecs"
                stroke="#ef4444"
                strokeWidth={2}
                fillOpacity={1}
                fill="url(#colorFail)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>
    </motion.div>
  );
}

// ==========================================
// 3. MODULE : COMMANDES (OMS HISTORIQUE)
// ==========================================
function OrdersOMSModule({
  orders,
  searchQuery,
  onSearchChange,
  onClearHistory,
}: {
  orders: OrderRecord[];
  searchQuery: string;
  onSearchChange: (q: string) => void;
  onClearHistory: () => void;
}) {
  const [filter, setFilter] = useState<"ALL" | "SUCCESS" | "FAILED">("ALL");

  const filtered = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return orders.filter((o) => {
      if (filter !== "ALL" && o.status !== filter) return false;
      if (!q) return true;
      return (
        o.orderRef.toLowerCase().includes(q) ||
        o.customerName.toLowerCase().includes(q) ||
        o.phone.toLowerCase().includes(q) ||
        o.storeUrl.toLowerCase().includes(q) ||
        o.reason.toLowerCase().includes(q)
      );
    });
  }, [orders, filter, searchQuery]);

  const exportCSV = () => {
    const headers = ["Ref", "Date", "Nom", "Telephone", "Localisation", "Statut", "Boutique", "Detail"];
    const rows = filtered.map((o) => [
      o.orderRef,
      o.timestamp,
      o.customerName,
      o.phone,
      o.location,
      o.status,
      o.storeUrl,
      o.reason.replace(/,/g, " "),
    ]);
    const csvContent =
      "data:text/csv;charset=utf-8," +
      [headers, ...rows].map((r) => r.map((v) => `"${v}"`).join(",")).join("\n");
    const link = document.createElement("a");
    link.href = encodeURI(csvContent);
    link.download = `ecommatrix_orders_${new Date().toISOString().slice(0, 10)}.csv`;
    link.click();
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="max-w-7xl mx-auto space-y-6"
    >
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-black text-white">Historique Commandes (OMS)</h2>
          <p className="text-sm text-zinc-500">
            Journal complet des commandes injectées et de leurs preuves de validation.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={exportCSV}
            disabled={filtered.length === 0}
            className="px-3.5 py-2 rounded-xl bg-white/5 hover:bg-white/10 disabled:opacity-30 border border-white/10 text-xs font-bold text-white flex items-center gap-2 transition-colors"
          >
            <Download size={14} /> Exporter CSV
          </button>
          <button
            onClick={() => {
              if (confirm("Effacer tout l'historique des commandes ?")) onClearHistory();
            }}
            disabled={orders.length === 0}
            className="px-3.5 py-2 rounded-xl bg-red-500/10 hover:bg-red-500/20 disabled:opacity-30 border border-red-500/20 text-xs font-bold text-red-400 flex items-center gap-2 transition-colors"
          >
            <Trash2 size={1
<Trash2 size="{14}"/> Réinitialiser
        </button>
      </div>
    </motion.div>
  );
}

// ==========================================
// UI HELPERS
// ==========================================
function NavItem({
  icon,
  text,
  active,
  onClick,
  badge,
  count,
}: {
  icon: React.ReactNode;
  text: string;
  active: boolean;
  onClick: () => void;
  badge?: string;
  count?: number;
}) {
  return (
    <div
      onClick={onClick}
      className={`flex items-center justify-between px-4 py-3 rounded-xl cursor-pointer transition-all duration-200 ${
        active
          ? "bg-orange-600/10 text-orange-500 border border-orange-500/25 shadow-inner"
          : "text-zinc-400 hover:text-white hover:bg-white/5 border border-transparent"
      }`}
    >
      <div className="flex items-center gap-3">
        {icon}
        <span className="font-bold tracking-wide">{text}</span>
      </div>
      {badge && (
        <span className="text-[9px] font-black px-1.5 py-0.5 rounded bg-orange-500/20 text-orange-400">
          {badge}
        </span>
      )}
      {count !== undefined && (
        <span className="text-[10px] font-mono font-bold px-2 py-0.5 rounded-full bg-white/10 text-zinc-300">
          {count}
        </span>
      )}
    </div>
  );
}

function MobileNavBtn({
  icon,
  label,
  active,
  onClick,
}: {
  icon: React.ReactNode;
  label: string;
  active: boolean;
  onClick: () => void;
}) {
  return (
    <button
      onClick={onClick}
      className={`flex flex-col items-center gap-1 px-3 py-1 rounded-lg transition-colors ${
        active ? "text-orange-500" : "text-zinc-500"
      }`}
    >
      {icon}
      <span className="text-[10px] font-bold">{label}</span>
    </button>
  );
}

function KPICard({
  title,
  value,
  icon,
  sub,
}: {
  title: string;
  value: string;
  icon: React.ReactNode;
  sub: string;
}) {
  return (
    <div className="bg-[#0a0a0a] border border-white/5 rounded-2xl p-5 shadow-xl hover:border-orange-500/30 transition-colors">
      <div className="flex justify-between items-start mb-4">
        <div className="p-2.5 bg-white/5 rounded-xl border border-white/5">{icon}</div>
        <span className="text-[11px] font-bold text-zinc-500">{sub}</span>
      </div>
      <p className="text-[11px] font-bold text-zinc-500 uppercase tracking-widest mb-1">
        {title}
      </p>
      <h3 className="text-3xl font-black text-white">{value}</h3>
    </div>
  );
}
