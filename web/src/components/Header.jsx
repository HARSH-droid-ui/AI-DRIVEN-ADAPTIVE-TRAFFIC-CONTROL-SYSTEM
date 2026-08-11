import { Radio, Cloud, Wifi } from "lucide-react";

const JUNCTIONS = [
  "Junction A: MG Road Corridor",
  "Junction B: Tech Park Gate",
  "Junction C: Airport Expressway",
];

export default function Header({ data }) {
  const junction = data?.junction ?? JUNCTIONS[0];
  const isLive = !!data;

  return (
    <header className="flex items-center justify-between px-6 py-3 border-b border-slate-800"
      style={{ background: "linear-gradient(90deg,#0f172a,#111827)" }}>

      {/* Logo + Title */}
      <div className="flex items-center gap-3">
        <div className="relative">
          <div className="w-9 h-9 rounded-full bg-sky-500/20 flex items-center justify-center">
            <Radio size={18} className="text-sky-400" />
          </div>
          {isLive && (
            <span className="absolute -top-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-green-400 ping-slow" />
          )}
        </div>
        <div>
          <h1 className="text-sm font-bold gradient-text tracking-wide">
            AI ADAPTIVE TRAFFIC CONTROL
          </h1>
          <p className="text-[10px] text-slate-500 tracking-widest uppercase">
            Smart City Enforcement System
          </p>
        </div>
      </div>

      {/* Junction selector */}
      <div className="flex items-center gap-2">
        <span className="text-xs text-slate-400">🌐 Active Junction:</span>
        <span className="text-xs font-semibold text-sky-400 bg-sky-900/30 px-3 py-1 rounded-full border border-sky-800">
          {junction}
        </span>
      </div>

      {/* Status badges */}
      <div className="flex items-center gap-3">
        <div className={`flex items-center gap-1.5 text-xs px-3 py-1 rounded-full font-semibold
          ${isLive ? "bg-green-900/40 text-green-400 border border-green-800" : "bg-slate-800 text-slate-500 border border-slate-700"}`}>
          <Wifi size={12} />
          {isLive ? "LIVE" : "CONNECTING..."}
        </div>
        <div className="flex items-center gap-1.5 text-xs px-3 py-1 rounded-full font-semibold bg-sky-900/30 text-sky-400 border border-sky-800">
          <Cloud size={12} />
          Cloud Sync: SECURE
        </div>
      </div>
    </header>
  );
}
