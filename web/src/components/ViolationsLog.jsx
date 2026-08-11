import { AlertTriangle, Zap } from "lucide-react";

const TYPE_STYLES = {
  RED_LIGHT_BREACH:     { color: "text-red-400",    bg: "bg-red-900/30 border-red-800",    icon: "🚨" },
  OVERSPEEDING:         { color: "text-yellow-400", bg: "bg-yellow-900/30 border-yellow-800", icon: "⚡" },
  PEDESTRIAN_JAYWALKING:{ color: "text-amber-400",  bg: "bg-amber-900/30 border-amber-800", icon: "🚷" },
};

export default function ViolationsLog({ violations = [] }) {
  return (
    <div className="glass rounded-2xl p-4 flex flex-col h-full">
      <div className="flex items-center justify-between mb-3">
        <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold flex items-center gap-1.5">
          <AlertTriangle size={12} className="text-red-400" />
          Violations Log
        </p>
        <span className="text-[10px] bg-red-900/40 text-red-400 border border-red-800 px-2 py-0.5 rounded-full font-semibold">
          {violations.length} recorded
        </span>
      </div>

      <div className="flex-1 overflow-y-auto space-y-2 pr-1" style={{ maxHeight: 220 }}>
        {violations.length === 0 ? (
          <div className="text-center text-slate-600 text-xs mt-8">
            <Zap size={24} className="mx-auto mb-2 opacity-30" />
            No violations recorded yet
          </div>
        ) : (
          violations.map((v, i) => {
            const s = TYPE_STYLES[v.type] ?? TYPE_STYLES.RED_LIGHT_BREACH;
            return (
              <div key={i}
                className={`fade-in flex items-start gap-2 text-xs rounded-lg p-2.5 border ${s.bg}`}>
                <span className="text-base leading-none mt-0.5">{s.icon}</span>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <span className={`font-semibold truncate ${s.color}`}>
                      {v.type?.replace(/_/g, " ")}
                    </span>
                    <span className="text-slate-500 shrink-0 text-[10px]">{v.time}</span>
                  </div>
                  <p className="text-slate-300 truncate">{v.vehicle} — Fine: ₹{v.fine}</p>
                  {v.citizen && (
                    <p className="text-sky-400 text-[10px] truncate">👤 {v.citizen}</p>
                  )}
                </div>
              </div>
            );
          })
        )}
      </div>
    </div>
  );
}
