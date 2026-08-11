import { ShieldAlert, RefreshCw } from "lucide-react";

export default function DashboardHeader({ data, onToggleEmergency }) {
  const isEmergency = data?.emergency_mode ?? false;
  const junction = data?.junction ?? "Junction A: MG Road Corridor";

  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6">
      {/* Title & Breadcrumb */}
      <div>
        <h2 className="text-xl font-bold text-slate-800 tracking-tight">
          Dashboard
        </h2>
        <div className="flex items-center gap-2 text-xs text-slate-400 mt-0.5 font-medium">
          <span>Home</span>
          <span>/</span>
          <span className="text-slate-600 font-semibold">{junction}</span>
        </div>
      </div>

      {/* Top Right Action Button (Matches "Button Green" in screenshot) */}
      <div className="flex items-center gap-3">
        <button
          onClick={onToggleEmergency}
          className={`flex items-center gap-2 text-xs font-semibold px-4 py-2 rounded-md text-white transition-all shadow-sm ${
            isEmergency
              ? "bg-rose-600 hover:bg-rose-700 shadow-rose-200"
              : "bg-accent-green hover:opacity-90 shadow-lime-200"
          }`}
        >
          <ShieldAlert size={16} />
          <span>{isEmergency ? "Clear Emergency Corridor" : "Emergency Override"}</span>
        </button>
      </div>
    </div>
  );
}
