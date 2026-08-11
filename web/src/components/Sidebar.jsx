import { useState } from "react";
import {
  LayoutDashboard,
  BarChart3,
  SlidersHorizontal,
  Table2,
  AlertTriangle,
  Users,
  Grid,
  ShieldAlert,
  Settings,
} from "lucide-react";

export default function Sidebar({ activeTab, setActiveTab }) {
  const mainNav = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
    { id: "elements", label: "Signal Controls", icon: SlidersHorizontal },
    { id: "charts", label: "Traffic Analytics", icon: BarChart3 },
    { id: "widgets", label: "Violations Log", icon: AlertTriangle, badge: "LIVE" },
  ];

  const toolsNav = [
    { id: "tables", label: "Citizen Database", icon: Table2 },
    { id: "enforcement", label: "Law Enforcement", icon: ShieldAlert },
    { id: "settings", label: "Settings", icon: Settings },
  ];

  return (
    <aside className="w-64 bg-sidebar text-slate-300 min-h-screen flex flex-col shrink-0 select-none">
      {/* Brand Header */}
      <div className="h-16 px-6 flex items-center justify-between border-b border-slate-800/60">
        <div className="flex items-center gap-2.5">
          <span className="font-extrabold text-white text-base tracking-wider">
            TRAFFIC <span className="text-accent-green">AI</span>
          </span>
        </div>
        <button className="text-slate-400 hover:text-white transition">
          <Grid size={18} />
        </button>
      </div>

      {/* Navigation Sections */}
      <div className="p-4 space-y-6 flex-1">
        {/* Main Section */}
        <div>
          <p className="px-3 mb-2 text-[10px] font-bold uppercase tracking-wider text-slate-500">
            MAIN
          </p>
          <nav className="space-y-1">
            {mainNav.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? "bg-accent-green text-white shadow-md shadow-lime-900/30"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <Icon size={18} />
                    <span>{item.label}</span>
                  </div>
                  {item.badge && (
                    <span className="bg-amber-500/20 text-amber-400 text-[9px] font-bold px-1.5 py-0.5 rounded border border-amber-500/30">
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        {/* Tools and Forms Section */}
        <div>
          <p className="px-3 mb-2 text-[10px] font-bold uppercase tracking-wider text-slate-500">
            TOOLS AND FORMS
          </p>
          <nav className="space-y-1">
            {toolsNav.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`w-full flex items-center justify-between px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? "bg-accent-green text-white shadow-md shadow-lime-900/30"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
                  }`}
                >
                  <div className="flex items-center gap-3">
                    <Icon size={18} />
                    <span>{item.label}</span>
                  </div>
                </button>
              );
            })}
          </nav>
        </div>
      </div>

      {/* Footer Info */}
      <div className="p-4 border-t border-slate-800/60 text-xs text-slate-500 flex items-center justify-between">
        <span>v2.4 Autonomous</span>
        <span className="w-2 h-2 rounded-full bg-accent-green animate-pulse"></span>
      </div>
    </aside>
  );
}
