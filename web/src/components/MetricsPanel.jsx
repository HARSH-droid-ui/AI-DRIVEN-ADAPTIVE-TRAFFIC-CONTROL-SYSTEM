import { Car, Users, Timer, Activity } from "lucide-react";

function StatCard({ icon: Icon, label, value, color, sub }) {
  return (
    <div className="glass rounded-xl p-4 flex items-center gap-3 hover:scale-[1.02] transition-transform">
      <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${color}`}>
        <Icon size={20} />
      </div>
      <div>
        <p className="text-[10px] text-slate-400 uppercase tracking-wider">{label}</p>
        <p className="text-2xl font-bold text-white leading-tight">{value}</p>
        {sub && <p className="text-[10px] text-slate-500">{sub}</p>}
      </div>
    </div>
  );
}

export default function MetricsPanel({ data }) {
  const vehicles    = data?.vehicle_count    ?? 0;
  const pedestrians = data?.pedestrian_count ?? 0;
  const timer       = data?.state_timer      ?? 0;
  const state       = data?.traffic_state    ?? "—";

  const congestion = vehicles === 0 ? "Clear"
    : vehicles <= 2 ? "Low"
    : vehicles <= 4 ? "Moderate"
    : "Heavy";

  const congColor = vehicles === 0 ? "text-green-400"
    : vehicles <= 2 ? "text-sky-400"
    : vehicles <= 4 ? "text-yellow-400"
    : "text-red-400";

  return (
    <div className="glass rounded-2xl p-4">
      <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold mb-3">
        Real-Time Metrics
      </p>
      <div className="grid grid-cols-2 gap-3">
        <StatCard icon={Car}      label="Vehicles"   value={vehicles}
          color="bg-sky-500/20 text-sky-400"
          sub={<span className={congColor}>{congestion} traffic</span>} />
        <StatCard icon={Users}    label="Pedestrians" value={pedestrians}
          color="bg-orange-500/20 text-orange-400" />
        <StatCard icon={Timer}    label="Phase Timer"  value={`${timer}s`}
          color="bg-purple-500/20 text-purple-400" />
        <StatCard icon={Activity} label="Signal State" value={state}
          color={state === "GREEN" ? "bg-green-500/20 text-green-400"
               : state === "RED"  ? "bg-red-500/20 text-red-400"
               : "bg-yellow-500/20 text-yellow-400"} />
      </div>
    </div>
  );
}
