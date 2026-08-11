import { Search, Bell, Globe, ChevronDown, ShieldCheck } from "lucide-react";

export default function TopNav({ data }) {
  const isLive = !!data;

  return (
    <header className="h-16 bg-white border-b border-slate-200/80 px-6 flex items-center justify-between shadow-xs sticky top-0 z-30">
      {/* Search Input */}
      <div className="flex items-center gap-2.5 bg-slate-100/70 text-slate-500 px-3.5 py-1.5 rounded-md w-72 border border-slate-200/60 focus-within:border-slate-300 focus-within:bg-white transition-all">
        <Search size={16} className="text-slate-400 shrink-0" />
        <input
          type="text"
          placeholder="Search junction, citizen, plate..."
          className="bg-transparent text-xs text-slate-700 placeholder-slate-400 focus:outline-none w-full"
        />
      </div>

      {/* Right Controls & User Profile */}
      <div className="flex items-center gap-5">
        {/* Status Indicator */}
        <div className="flex items-center gap-2 text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-600 border border-slate-200">
          <span className={`w-2 h-2 rounded-full ${isLive ? "bg-accent-green animate-pulse" : "bg-amber-400"}`}></span>
          <span>{isLive ? "AI Stream Live" : "Connecting..."}</span>
        </div>

        {/* Language / Region */}
        <button className="flex items-center gap-1.5 text-slate-500 hover:text-slate-700 text-xs font-medium transition">
          <Globe size={16} className="text-slate-400" />
          <span>EN</span>
        </button>

        {/* Notifications Icon with Red Badge */}
        <div className="relative">
          <button className="text-slate-500 hover:text-slate-700 transition relative p-1">
            <Bell size={18} />
            <span className="absolute top-0 right-0 w-2 h-2 rounded-full bg-rose-500 ring-2 ring-white"></span>
          </button>
        </div>

        {/* User Profile Avatar & Name */}
        <div className="flex items-center gap-3 pl-3 border-l border-slate-200">
          <div className="w-8 h-8 rounded-full bg-slate-800 text-white flex items-center justify-center font-bold text-xs shadow-sm">
            OA
          </div>
          <div className="hidden sm:flex flex-col text-left">
            <span className="text-xs font-bold text-slate-700 leading-tight">
              Officer Admin
            </span>
            <span className="text-[10px] text-slate-400 font-medium">
              Traffic Control HQ
            </span>
          </div>
          <ChevronDown size={14} className="text-slate-400" />
        </div>
      </div>
    </header>
  );
}
