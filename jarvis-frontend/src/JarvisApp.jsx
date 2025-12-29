import { useEffect, useRef, useState } from "react";

const API_URL = "http://localhost:8000";

export default function JarvisApp() {
  const [messages, setMessages] = useState([
    { role: "assistant", text: "Hello, sir. JARVIS is online. Awaiting connection to the core." },
  ]);
  const [input, setInput] = useState("");
  const [threadId, setThreadId] = useState(null);
  const [processing, setProcessing] = useState(false);
  const [voiceOn] = useState(true);
  const [listening, setListening] = useState(false);
  const [apiOnline, setApiOnline] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [pulse, setPulse] = useState(1);

  const chatRef = useRef(null);
  const bottomRef = useRef(null);
  const recognitionRef = useRef(null);
  const synthRef = useRef(null);
  const voicesRef = useRef([]);
  const rafRef = useRef(null);

  useEffect(() => {
    const init = async () => {
      try {
        const res = await fetch(`${API_URL}/threads/create`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({}),
        });
        if (!res.ok) throw new Error();
        const data = await res.json();
        setThreadId(data.thread_id);
        setApiOnline(true);
      } catch {
        setApiOnline(false);
      }
    };
    init();
  }, []);

  useEffect(() => {
    if (!bottomRef.current) return;
    bottomRef.current.scrollIntoView({ behavior: "auto", block: "end" });
  }, [messages]);

  useEffect(() => {
    if (!window.speechSynthesis) return;
    synthRef.current = window.speechSynthesis;
    const loadVoices = () => {
      voicesRef.current = synthRef.current.getVoices();
    };
    loadVoices();
    synthRef.current.onvoiceschanged = loadVoices;
  }, []);

  useEffect(() => {
    if (!("webkitSpeechRecognition" in window || "SpeechRecognition" in window)) return;
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = new SpeechRecognition();
    rec.lang = "en-US";
    rec.interimResults = false;
    rec.continuous = false;
    rec.onresult = (e) => {
      const transcript = e.results[0][0].transcript;
      setListening(false);
      sendMessage(transcript);
    };
    rec.onend = () => setListening(false);
    recognitionRef.current = rec;
    return () => {
      try {
        rec.stop();
      } catch {}
    };
  }, []);

  useEffect(() => {
    if (!speaking) {
      setPulse(1);
      cancelAnimationFrame(rafRef.current);
      return;
    }
    let t = 0;
    const animate = () => {
      t += 0.1;
      setPulse(1 + Math.abs(Math.sin(t)) * 0.25);
      rafRef.current = requestAnimationFrame(animate);
    };
    animate();
    return () => cancelAnimationFrame(rafRef.current);
  }, [speaking]);

  const startListening = () => {
    if (!recognitionRef.current || listening) return;
    setListening(true);
    try {
      recognitionRef.current.start();
    } catch {}
  };

  const stopListening = () => {
    setListening(false);
    try {
      recognitionRef.current?.stop();
    } catch {}
  };

  const speak = (text) => {
    if (!voiceOn || !synthRef.current) return;
    if (voicesRef.current.length === 0) {
      voicesRef.current = synthRef.current.getVoices();
    }
    synthRef.current.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    const preferred = voicesRef.current.find(
      (v) => v.name.toLowerCase().includes("google") || v.name.toLowerCase().includes("microsoft")
    );
    if (preferred) utterance.voice = preferred;
    utterance.rate = 1;
    utterance.pitch = 1;
    utterance.volume = 1;
    utterance.onstart = () => setSpeaking(true);
    utterance.onend = () => setSpeaking(false);
    synthRef.current.speak(utterance);
  };

  const sendMessage = async (override) => {
    const msg = override ?? input;
    if (!msg.trim() || processing) return;
    setProcessing(true);
    setInput("");
    setMessages((m) => [...m, { role: "user", text: msg }]);
    if (!apiOnline || !threadId) {
      const simulated = "(Simulated) Command received.";
      setMessages((m) => [...m, { role: "assistant", text: simulated }]);
      speak(simulated);
      setProcessing(false);
      return;
    }
    try {
      const res = await fetch(`${API_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: msg, thread_id: threadId, stream: false }),
      });
      if (!res.ok) throw new Error();
      const data = await res.json();
      setMessages((m) => [...m, { role: "assistant", text: data.response }]);
      speak(data.response);
    } catch {
      setMessages((m) => [...m, { role: "assistant", text: "⚠ Communication failure." }]);
    }
    setProcessing(false);
  };

  return (
    <div className="min-h-screen bg-black text-cyan-300 flex items-center justify-center">
      <div className="w-[95%] max-w-6xl h-[90vh] grid grid-cols-[260px_1fr] rounded-2xl overflow-hidden shadow-[0_0_40px_rgba(34,211,238,0.25)]">
        <aside className="bg-black/80 border-r border-cyan-400/20 p-5 space-y-3">
          <h2 className="text-lg font-semibold tracking-widest">PLATFORMS</h2>
          {["Facebook", "YouTube", "Gmail", "Twitter", "Instagram", "LinkedIn", "WhatsApp", "Reddit"].map((p) => (
            <button
              key={p}
              onClick={() => sendMessage(`Open ${p}`)}
              className="w-full py-2 rounded-lg bg-cyan-400/5 hover:bg-cyan-400/10 border border-cyan-400/20 transition"
            >
              {p}
            </button>
          ))}
        </aside>
        <main className="flex flex-col min-h-0 bg-linear-to-br from-black via-slate-900 to-black">
          <header className="relative p-5 border-b border-cyan-400/20 flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold tracking-[0.3em]">JARVIS</h1>
              <span className={`text-xs ${apiOnline ? "text-emerald-400" : "text-red-400"}`}>
                ● {apiOnline ? "ONLINE" : "OFFLINE"}
              </span>
            </div>
            <div
              style={{ transform: `scale(${pulse})` }}
              className={`w-12 h-12 rounded-full border-2 transition-all duration-75 ${
                speaking
                  ? "border-cyan-400 shadow-[0_0_25px_rgba(34,211,238,0.9)]"
                  : listening
                  ? "border-red-500"
                  : apiOnline
                  ? "border-cyan-400 animate-spin-slow"
                  : "border-gray-500"
              }`}
            />
          </header>
          <div ref={chatRef} className="flex-1 min-h-0 overflow-y-auto p-6 space-y-4 futuristic-scroll">
            {messages.map((m, i) => (
              <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div
                  className={`max-w-[65%] px-5 py-3 rounded-xl border ${
                    m.role === "user"
                      ? "bg-cyan-400/10 border-cyan-400/40"
                      : "bg-white/5 border-white/10"
                  }`}
                >
                  {m.text}
                </div>
              </div>
            ))}
          <div ref={bottomRef} />
          </div>
          <div className="p-4 border-t border-cyan-400/20 flex gap-3">
            <button
              onClick={listening ? stopListening : startListening}
              className="w-12 h-12 rounded-full border border-cyan-400 animate-pulse"
            >
              🎤
            </button>
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && sendMessage()}
              className="flex-1 bg-black/40 border border-cyan-400/30 rounded-full px-5 outline-none"
              placeholder="Command input..."
            />
            <button
              onClick={() => sendMessage()}
              className="px-6 rounded-full border border-cyan-400 bg-cyan-400/10 hover:bg-cyan-400/20"
            >
              SEND
            </button>
          </div>
        </main>
      </div>
      <style>{`
        .futuristic-scroll::-webkit-scrollbar { width: 8px; }
        .futuristic-scroll::-webkit-scrollbar-track { background: transparent; }
        .futuristic-scroll::-webkit-scrollbar-thumb { background: linear-gradient(180deg, rgba(34,211,238,0.6), rgba(34,211,238,0.2)); border-radius: 999px; box-shadow: 0 0 10px rgba(34,211,238,0.6); }
        .futuristic-scroll { scrollbar-width: thin; scrollbar-color: rgba(34,211,238,0.6) transparent; }

        .animate-spin-slow { animation: spin 6s linear infinite; }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}
