"use client";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { 
  Plus, 
  Trash2, 
  Send, 
  FileUp, 
  Settings, 
  ChevronRight, 
  ChevronLeft,
  Bot,
  User,
  Paperclip,
  X,
  ExternalLink,
  RefreshCw,
  Search
} from "lucide-react";
import { cn } from "./utils";

const API_BASE = "http://localhost:8000";

interface Message {
  role: "user" | "assistant";
  content: string;
  sources?: string[];
}

interface Session {
  name: string;
  history: Message[];
}

export default function ChatPage() {
  const [sessions, setSessions] = useState<Record<string, Session>>({});
  const [currentId, setCurrentId] = useState<string>("");
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [provider, setProvider] = useState<"Ollama" | "Groq">("Ollama");
  const [model, setModel] = useState("qwen2.5-coder:1.5b");
  const [files, setFiles] = useState<File[]>([]);
  const [isUploading, setIsUploading] = useState(false);
  
  const chatEndRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetchSessions();
  }, []);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [sessions, currentId, loading]);

  const fetchSessions = async () => {
    try {
      const res = await fetch(`${API_BASE}/sessions`);
      const data = await res.json();
      setSessions(data);
      if (Object.keys(data).length > 0 && !currentId) {
        setCurrentId(Object.keys(data)[0]);
      } else if (Object.keys(data).length === 0) {
        createNewSession();
      }
    } catch (err) {
      console.error("Failed to fetch sessions", err);
    }
  };

  const createNewSession = async () => {
    try {
      const res = await fetch(`${API_BASE}/sessions`, { method: "POST" });
      const data = await res.json();
      setSessions(prev => ({ ...prev, [data.session_id]: data.session }));
      setCurrentId(data.session_id);
    } catch (err) {
      console.error("Failed to create session", err);
    }
  };

  const deleteSession = async (id: string) => {
    try {
      await fetch(`${API_BASE}/sessions/${id}`, { method: "DELETE" });
      const newSessions = { ...sessions };
      delete newSessions[id];
      setSessions(newSessions);
      if (currentId === id) {
        const remaining = Object.keys(newSessions);
        if (remaining.length > 0) setCurrentId(remaining[0]);
        else createNewSession();
      }
    } catch (err) {
      console.error("Failed to delete session", err);
    }
  };

  const handleUpload = async () => {
    if (files.length === 0) return;
    setIsUploading(true);
    const formData = new FormData();
    formData.append("session_id", currentId);
    files.forEach(f => formData.append("files", f));

    try {
      await fetch(`${API_BASE}/upload`, {
        method: "POST",
        body: formData,
      });
      setFiles([]);
      // Maybe show a success toast here
    } catch (err) {
      console.error("Upload failed", err);
    } finally {
      setIsUploading(false);
    }
  };

  const handleSend = async () => {
    if (!query.trim() || loading) return;
    
    const userMsg = query;
    setQuery("");
    setLoading(true);

    // Optimistic update
    setSessions(prev => {
      const sess = prev[currentId];
      return {
        ...prev,
        [currentId]: {
          ...sess,
          history: [...sess.history, { role: "user", content: userMsg }]
        }
      };
    });

    try {
      const res = await fetch(`${API_BASE}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: currentId,
          query: userMsg,
          provider,
          model_name: model
        })
      });
      const data = await res.json();
      
      setSessions(prev => ({
        ...prev,
        [currentId]: {
          name: data.session_name,
          history: [...prev[currentId].history, { 
            role: "assistant", 
            content: data.answer,
            sources: data.sources
          }]
        }
      }));
    } catch (err) {
      console.error("Chat failed", err);
    } finally {
      setLoading(false);
    }
  };

  const currentSession = sessions[currentId] || { name: "", history: [] };

  return (
    <div className="flex h-screen bg-sand text-warm-text overflow-hidden">
      {/* Sidebar */}
      <motion.aside 
        initial={false}
        animate={{ width: isSidebarOpen ? 300 : 0, opacity: isSidebarOpen ? 1 : 0 }}
        className="glass-sage border-r border-sage/20 flex flex-col relative z-20"
      >
        <div className="p-6 flex-1 overflow-y-auto">
          <div className="flex items-center justify-between mb-8">
            <h2 className="text-lg font-semibold tracking-tight opacity-70">Study Space</h2>
            <button 
              onClick={createNewSession}
              className="p-2 rounded-full hover:bg-sage/10 transition-colors"
            >
              <Plus size={18} />
            </button>
          </div>

          <div className="space-y-2">
            {Object.entries(sessions).map(([id, session]) => (
              <div 
                key={id}
                onClick={() => setCurrentId(id)}
                className={cn(
                  "group flex items-center justify-between p-3 rounded-xl cursor-pointer transition-all",
                  currentId === id ? "bg-sage/20 shadow-sm" : "hover:bg-sage/10"
                )}
              >
                <span className="truncate text-sm font-medium pr-2">{session.name}</span>
                <button 
                  onClick={(e) => { e.stopPropagation(); deleteSession(id); }}
                  className="opacity-0 group-hover:opacity-100 p-1.5 hover:text-red-500 transition-all"
                >
                  <Trash2 size={14} />
                </button>
              </div>
            ))}
          </div>

          <div className="mt-12 pt-8 border-t border-sage/20">
            <h3 className="text-xs font-bold uppercase tracking-widest opacity-40 mb-4 px-2">Settings</h3>
            
            <div className="space-y-4 px-2">
              <div className="space-y-2">
                <label className="text-[10px] font-bold opacity-50 uppercase">Provider</label>
                <div className="flex bg-sage/10 rounded-lg p-1">
                  {["Ollama", "Groq"].map((p) => (
                    <button
                      key={p}
                      onClick={() => setProvider(p as any)}
                      className={cn(
                        "flex-1 text-xs py-1.5 rounded-md transition-all",
                        provider === p ? "bg-white shadow-sm font-semibold" : "opacity-50 hover:opacity-100"
                      )}
                    >
                      {p}
                    </button>
                  ))}
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-[10px] font-bold opacity-50 uppercase">Model</label>
                <select 
                  value={model}
                  onChange={(e) => setModel(e.target.value)}
                  className="w-full bg-sage/10 border-none rounded-lg text-xs p-2 focus:ring-1 focus:ring-sage/40"
                >
                  {provider === "Ollama" ? (
                    <>
                      <option value="qwen2.5-coder:1.5b">Qwen 2.5 1.5B</option>
                      <option value="llama3">Llama 3</option>
                      <option value="mistral">Mistral</option>
                    </>
                  ) : (
                    <>
                      <option value="llama-3.3-70b-versatile">Llama 3.3 70B</option>
                      <option value="llama-3.1-8b-instant">Llama 3.1 8B</option>
                    </>
                  )}
                </select>
              </div>
            </div>
          </div>
        </div>
      </motion.aside>

      {/* Toggle Sidebar Button */}
      <button 
        onClick={() => setIsSidebarOpen(!isSidebarOpen)}
        className="absolute left-4 top-1/2 -translate-y-1/2 z-30 p-1.5 rounded-full glass border border-sage/20 shadow-xl hover:scale-110 transition-transform"
      >
        {isSidebarOpen ? <ChevronLeft size={16} /> : <ChevronRight size={16} />}
      </button>

      {/* Main Content */}
      <main className="flex-1 flex flex-col relative min-w-0">
        <header className="h-16 flex items-center justify-center border-b border-sage/10 glass z-10 px-8">
          <h1 className="text-sm font-bold tracking-[0.2em] uppercase opacity-40">Exam Ready Assistant</h1>
        </header>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto px-6 py-8 space-y-12">
          <div className="max-w-3xl mx-auto space-y-12 pb-32">
            {currentSession.history.length === 0 && (
              <motion.div 
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                className="text-center pt-20"
              >
                <Bot className="mx-auto mb-6 opacity-10" size={64} />
                <h2 className="text-2xl font-light opacity-50">Upload your notes and start learning.</h2>
              </motion.div>
            )}

            {currentSession.history.map((msg, idx) => (
              <motion.div 
                key={idx}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={cn(
                  "flex gap-6",
                  msg.role === "user" ? "flex-row-reverse" : "flex-row"
                )}
              >
                <div className={cn(
                  "w-10 h-10 rounded-full flex items-center justify-center shrink-0 shadow-inner",
                  msg.role === "user" ? "bg-accent/20" : "bg-sage/20"
                )}>
                  {msg.role === "user" ? <User size={18} /> : <Bot size={18} />}
                </div>
                
                <div className={cn(
                  "flex flex-col space-y-2 max-w-[85%]",
                  msg.role === "user" ? "items-end" : "items-start"
                )}>
                  <div className={cn(
                    "p-5 rounded-3xl text-sm leading-relaxed",
                    msg.role === "user" 
                      ? "bg-accent text-white shadow-lg shadow-accent/20" 
                      : "bg-white shadow-sm border border-sage/5"
                  )}>
                    <div className="prose prose-sm max-w-none">
                      {msg.content}
                    </div>
                  </div>
                  
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="flex flex-wrap gap-2 pt-1">
                      {msg.sources.map((src, sidx) => (
                        <div key={sidx} className="flex items-center gap-1 px-2 py-1 rounded-full bg-sage/5 border border-sage/10 text-[10px] font-medium opacity-60">
                          <Paperclip size={10} />
                          {src}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </motion.div>
            ))}

            {loading && (
              <div className="flex gap-6">
                <div className="w-10 h-10 rounded-full bg-sage/20 flex items-center justify-center shrink-0">
                  <Bot size={18} className="animate-pulse" />
                </div>
                <div className="p-5 rounded-3xl bg-white border border-sage/5 flex gap-2">
                  <div className="w-1.5 h-1.5 rounded-full bg-sage/40 animate-bounce" />
                  <div className="w-1.5 h-1.5 rounded-full bg-sage/40 animate-bounce [animation-delay:0.2s]" />
                  <div className="w-1.5 h-1.5 rounded-full bg-sage/40 animate-bounce [animation-delay:0.4s]" />
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>
        </div>

        {/* Input Area */}
        <div className="absolute bottom-0 left-0 right-0 p-6 pointer-events-none">
          <div className="max-w-3xl mx-auto pointer-events-auto">
            {/* File selection bar */}
            <AnimatePresence>
              {files.length > 0 && (
                <motion.div 
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 10 }}
                  className="mb-4 flex flex-wrap gap-2 p-3 glass-sage rounded-2xl border border-sage/20"
                >
                  {files.map((f, i) => (
                    <div key={i} className="flex items-center gap-2 px-3 py-1.5 bg-white rounded-lg shadow-sm text-xs font-medium border border-sage/10">
                      <span className="truncate max-w-[120px]">{f.name}</span>
                      <button 
                        onClick={() => setFiles(prev => prev.filter((_, idx) => idx !== i))}
                        className="hover:text-red-500"
                      >
                        <X size={14} />
                      </button>
                    </div>
                  ))}
                  <button 
                    onClick={handleUpload}
                    disabled={isUploading}
                    className="ml-auto flex items-center gap-2 px-4 py-1.5 bg-sage text-white rounded-lg text-xs font-bold shadow-lg shadow-sage/20 hover:scale-105 active:scale-95 transition-all disabled:opacity-50"
                  >
                    {isUploading ? <RefreshCw size={14} className="animate-spin" /> : <FileUp size={14} />}
                    Process Files
                  </button>
                </motion.div>
              )}
            </AnimatePresence>

            <div className="relative glass shadow-2xl rounded-[32px] border border-sage/20 overflow-hidden">
              <input 
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleSend()}
                placeholder="Ask your notes anything..."
                className="w-full bg-transparent p-6 pr-32 outline-none text-sm placeholder:opacity-30"
              />
              <div className="absolute right-4 top-1/2 -translate-y-1/2 flex items-center gap-2">
                <button 
                  onClick={() => fileInputRef.current?.click()}
                  className="p-2 rounded-full hover:bg-sage/10 transition-colors opacity-40 hover:opacity-100"
                >
                  <Paperclip size={20} />
                </button>
                <button 
                  onClick={handleSend}
                  disabled={loading || !query.trim()}
                  className="w-10 h-10 rounded-full bg-sage text-white flex items-center justify-center shadow-lg shadow-sage/30 hover:scale-105 active:scale-95 transition-all disabled:opacity-30 disabled:scale-100"
                >
                  <Send size={18} />
                </button>
              </div>
              <input 
                type="file"
                multiple
                ref={fileInputRef}
                className="hidden"
                onChange={(e) => {
                  const newFiles = Array.from(e.target.files || []);
                  setFiles(prev => [...prev, ...newFiles]);
                }}
              />
            </div>
            <p className="text-[10px] text-center mt-3 font-bold uppercase tracking-widest opacity-20">Grounded in your study materials</p>
          </div>
        </div>
      </main>
    </div>
  );
}
