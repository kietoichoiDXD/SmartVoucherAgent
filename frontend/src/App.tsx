import { useEffect, useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Terminal, Ticket, CheckCircle2, Zap, 
  Activity, Play, Loader2, Archive, 
  ChevronRight, Sparkles 
} from 'lucide-react';

interface Voucher {
  id: number;
  platform: string;
  raw_text: string;
  benefit: string;
  rules: string;
  expiry: string;
  is_hot_deal: boolean;
  saved_to_wallet: boolean;
}

interface AgentLog {
  role: string;
  message: string;
  status: 'info' | 'success' | 'warning' | 'error';
}

function App() {
  const [vouchers, setVouchers] = useState<Voucher[]>([]);
  const [logs, setLogs] = useState<AgentLog[]>([]);
  const [isHunting, setIsHunting] = useState(false);
  
  const endOfLogsRef = useRef<HTMLDivElement>(null);

  const API_URL = "http://127.0.0.1:8000/api";

  const fetchVouchers = async () => {
    try {
      const response = await fetch(`${API_URL}/vouchers`);
      const data = await response.json();
      setVouchers(data || []);
    } catch (error) {
      console.error("Error fetching vouchers:", error);
    }
  };

  useEffect(() => {
    fetchVouchers();
    
    // Connect to Server-Sent Events for Live Agent Logs
    const eventSource = new EventSource(`${API_URL}/agent_logs`);
    eventSource.onmessage = (event) => {
      const newLog: AgentLog = JSON.parse(event.data);
      setLogs((prevLogs) => [...prevLogs, newLog]);
      if (newLog.message.includes("Nhiệm vụ") || newLog.status === 'error') {
        setIsHunting(false);
      }
    };
    
    // Fallback polling for updates from other agents (Action Agent saving)
    const interval = setInterval(fetchVouchers, 3000);
    
    return () => {
      clearInterval(interval);
      eventSource.close();
    };
  }, []);

  useEffect(() => {
    endOfLogsRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [logs]);

  const handleStartHunt = async () => {
    setIsHunting(true);
    setLogs(prev => [...prev, {role: 'User', message: '> Khởi động luồng Scout Agent tìm mã...', status: 'info'}]);
    try {
      await fetch(`${API_URL}/start_hunt`, { method: "POST" });
    } catch (e) {
      console.error(e);
      setIsHunting(false);
    }
  };

  const handleSaveToWallet = async (id: number) => {
    try {
      await fetch(`${API_URL}/vouchers/${id}/save`, { method: "POST" });
      fetchVouchers();
    } catch (e) {
      console.error(e);
    }
  };

  const statusColors = {
    success: 'text-emerald-400',
    warning: 'text-amber-400',
    error: 'text-rose-500',
    info: 'text-zinc-400',
  };

  return (
    <div className="min-h-screen bg-[#050505] relative overflow-hidden font-sans text-zinc-200">
      
      {/* Dynamic Background */}
      <div className="absolute top-0 left-0 w-full h-[500px] bg-gradient-to-br from-orange-500/10 via-rose-500/5 to-transparent blur-[100px] pointer-events-none" />
      
      <div className="max-w-[1400px] mx-auto px-6 py-8 relative z-10 flex flex-col h-screen">
        
        {/* Header Section */}
        <header className="flex justify-between items-center mb-8 bg-zinc-900/40 p-5 rounded-3xl border border-white/5 backdrop-blur-md shadow-2xl">
          <div className="flex items-center gap-5">
            <motion.div 
              initial={{ rotate: -10, scale: 0.9 }} 
              animate={{ rotate: 0, scale: 1 }} 
              className="w-14 h-14 rounded-2xl bg-gradient-to-br from-orange-500 to-rose-600 flex items-center justify-center p-3 shadow-[0_0_25px_rgba(249,115,22,0.3)]"
            >
               <Zap className="text-white w-full h-full" strokeWidth={2.5}/>
            </motion.div>
            <div>
              <h1 className="text-3xl font-extrabold tracking-tight text-white flex items-center gap-2">
                Nexus <span className="bg-clip-text text-transparent bg-gradient-to-r from-orange-400 to-rose-400">Agentic</span>
              </h1>
              <div className="flex items-center gap-2 mt-1">
                <span className="relative flex h-2.5 w-2.5">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-emerald-500"></span>
                </span>
                <p className="text-xs font-medium text-zinc-400 uppercase tracking-widest">Multi-Agent System Online</p>
              </div>
            </div>
          </div>

          <motion.button 
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            onClick={handleStartHunt}
            disabled={isHunting}
            className={`
              glass-button rounded-xl flex items-center gap-3 px-6 py-3.5 font-bold text-white shadow-xl
              ${isHunting ? "opacity-70 cursor-wait bg-white/5 cursor-not-allowed" : "bg-gradient-to-r from-orange-600 to-rose-600 border-none shadow-[0_0_20px_rgba(249,115,22,0.4)]"}
            `}
          >
            {isHunting ? <Loader2 className="animate-spin w-5 h-5 text-white" /> : <Play className="w-5 h-5 fill-white" />}
            <span>{isHunting ? "DEPLOYING AGENTS..." : "INITIATE SCAN"}</span>
          </motion.button>
        </header>

        {/* Main Interface */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 flex-1 min-h-0 pb-6">
          
          {/* LEFT: Agent Terminal (Glassmorphism) */}
          <div className="lg:col-span-4 flex flex-col h-full glass-panel rounded-3xl overflow-hidden">
            <div className="bg-zinc-950/50 p-4 border-b border-white/5 flex items-center gap-3">
              <Terminal className="w-5 h-5 text-zinc-400" />
              <h2 className="text-sm font-semibold text-zinc-200 tracking-wide">Live Agent Terminal</h2>
              <div className="ml-auto flex gap-1.5">
                <div className="w-3 h-3 rounded-full bg-zinc-700/50"></div>
                <div className="w-3 h-3 rounded-full bg-zinc-700/50"></div>
                <div className="w-3 h-3 rounded-full bg-zinc-700/50"></div>
              </div>
            </div>
            
            <div className="flex-1 p-5 overflow-y-auto custom-scrollbar font-mono text-[13px]">
              <AnimatePresence>
                {logs.length === 0 && (
                  <motion.div initial={{opacity: 0}} animate={{opacity: 1}} className="h-full flex flex-col items-center justify-center text-zinc-600 gap-3">
                    <Activity className="w-8 h-8 opacity-20" />
                    <p>Awaiting deployment command.</p>
                  </motion.div>
                )}
                
                {logs.map((log, idx) => (
                  <motion.div 
                    key={idx} 
                    initial={{ opacity: 0, x: -10 }} 
                    animate={{ opacity: 1, x: 0 }} 
                    className="mb-3 flex flex-col"
                  >
                    <div className="flex items-center gap-2 mb-1">
                      <ChevronRight className="w-3 h-3 text-zinc-600" />
                      <span className="text-orange-400 font-bold opacity-90">{log.role}</span>
                    </div>
                    <span className={`${statusColors[log.status]} pl-5 pr-2 leading-relaxed opacity-90`}>
                      {log.message}
                    </span>
                  </motion.div>
                ))}
              </AnimatePresence>
              <div ref={endOfLogsRef} className="h-4" />
            </div>
          </div>

          {/* RIGHT: Voucher Cards Flow */}
          <div className="lg:col-span-8 flex flex-col h-full bg-zinc-900/30 rounded-3xl border border-white/5 overflow-hidden">
            <div className="p-5 border-b border-white/5 flex items-center justify-between bg-zinc-900/50">
              <div className="flex items-center gap-3">
                <Ticket className="w-5 h-5 text-zinc-400" />
                <h2 className="text-sm font-semibold text-zinc-200 tracking-wide">Extracted Value</h2>
              </div>
              <div className="bg-orange-500/10 border border-orange-500/20 text-orange-400 px-3 py-1 rounded-full text-xs font-bold font-mono">
                TOTAL: {vouchers.length}
              </div>
            </div>

            <div className="flex-1 p-6 overflow-y-auto custom-scrollbar">
              {vouchers.length === 0 ? (
                <div className="h-full flex flex-col items-center justify-center text-zinc-600">
                  <Archive className="w-16 h-16 mb-4 opacity-10" />
                  <p className="text-lg font-medium">No assets acquired yet.</p>
                  <p className="text-sm">Initiate scan to begin extraction.</p>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                  <AnimatePresence>
                    {vouchers.map((v, i) => (
                      <motion.div 
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: i * 0.05 }}
                        key={v.id} 
                        className="glass-panel p-5 rounded-2xl relative overflow-hidden group hover:border-orange-500/30 transition-colors"
                      >
                        {/* Glow effect on hover */}
                        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full h-full bg-orange-500/0 group-hover:bg-orange-500/5 transition-colors duration-500 pointer-events-none" />

                        {v.is_hot_deal && (
                          <div className="absolute top-0 right-0 bg-gradient-to-l from-rose-500 to-transparent px-4 py-1 rounded-bl-xl text-[10px] font-black tracking-widest text-white flex items-center gap-1.5 shadow-lg">
                            <Sparkles className="w-3 h-3" /> HIGH VALUE
                          </div>
                        )}
                        
                        <div className="mb-4 flex items-center gap-2">
                           <span className="bg-zinc-800 border border-zinc-700 text-zinc-300 text-[10px] font-bold px-2 py-1 rounded uppercase tracking-wide">
                             {v.platform}
                           </span>
                           <span className="text-[10px] text-zinc-500 tracking-wide truncate">{v.raw_text}</span>
                        </div>

                        <h3 className="text-xl font-bold text-white mb-2 leading-tight tracking-tight shadow-black drop-shadow-md">
                          {v.benefit}
                        </h3>
                        <p className="text-sm text-zinc-400 line-clamp-2 mb-5 leading-relaxed font-medium">
                          {v.rules}
                        </p>
                        
                        <div className="flex items-center justify-between">
                          <div className="text-xs font-mono text-zinc-500 bg-zinc-950/50 px-3 py-1.5 rounded-md border border-white/5">
                            {v.expiry}
                          </div>

                          {v.saved_to_wallet ? (
                            <div className="flex items-center gap-1.5 text-emerald-400 font-semibold text-sm bg-emerald-400/10 px-4 py-2 rounded-lg border border-emerald-400/20">
                              <CheckCircle2 className="w-4 h-4" /> SECURED
                            </div>
                          ) : (
                            <motion.button 
                              whileHover={{ scale: 1.05 }}
                              whileTap={{ scale: 0.95 }}
                              onClick={() => handleSaveToWallet(v.id)}
                              className="bg-white text-zinc-950 hover:bg-zinc-200 transition-colors font-bold px-4 py-2 rounded-lg text-sm shadow-[0_0_15px_rgba(255,255,255,0.1)] hover:shadow-[0_0_20px_rgba(255,255,255,0.2)]"
                            >
                              Extract Asset
                            </motion.button>
                          )}
                        </div>
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
