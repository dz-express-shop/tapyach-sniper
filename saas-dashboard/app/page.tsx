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
  const [serverState, setServerState] = useState<
    "idle" | "checking" | "online" | "offline"
  >("idle");

  useEffect(() => {
    const timer = setTimeout(() => {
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
    }, 0);
    return () => clearTimeout(timer);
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
      setServerState(res.ok ? "online" : "offline");
    } catch {
      setServerState("offline");
    }
  };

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
        <header className="h-16 md:h-20 border-b border-white/5 bg-[#050505]/90 backdrop-blur flex items-center justify-between px-4 md:px-8 shrink-0">
          <div className="flex items-center gap-2 md:hidden">
            <div className="bg-gradient-to-br from-orange-500 to-red-600 p-1.5 rounded-lg">
              <Activity size={16} className="text-white" />
            </div>
            <span className="font-black text-white italic text-base">
              ECOM<span className="text-orange-500">MATRIX</span>
            </span>
          </div>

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

      {/* MOBILE BOTTOM NAV */}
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
// 1. GHOSTORDER (SNIPER PRO)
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
  const currentOrderMeta = useRef({
    name: "Client DZ",
    phone: "N/A",
    location: "Algérie",
  });

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [liveLogs]);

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

            <div className="space-y-2">
              <div className="flex justify-between items-center">
                <label className="text-[11px] font-bold text-
