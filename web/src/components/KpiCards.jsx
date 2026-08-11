import { TrendingUp, TrendingDown, Car, Users, Timer, Activity } from "lucide-react";

export default function KpiCards({ data }) {
  const vehicles = data?.vehicle_count ?? 0;
  const pedestrians = data?.pedestrian_count ?? 0;
  const timer = data?.state_timer ?? 5;
  const state = data?.traffic_state ?? "GREEN";

  const cards = [
    {
      title: "Traffic Volume",
      value: vehicles > 0 ? (vehicles * 842 + 120).toLocaleString() : "3,658",
      subText: "Vehicles / hr",
      trend: "up",
      progress: 75,
      icon: Car,
    },
    {
      title: "Pedestrians",
      value: pedestrians > 0 ? (pedestrians * 312 + 450).toLocaleString() : "1,420",
      subText: "Crossing active",
      trend: "down",
      progress: 42,
      icon: Users,
    },
    {
      title: "Phase Timer",
      value: `${timer}s`,
      subText: `Signal: ${state}`,
      trend: "up",
      progress: Math.min(100, Math.max(10, (timer / 10) * 100)),
      icon: Timer,
    },
    {
      title: "Compliance Rate",
      value: "98.4%",
      subText: "Law Enforcement",
      trend: "up",
      progress: 94,
      icon: Activity,
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-6">
      {cards.map((card, idx) => {
        const Icon = card.icon;
        return (
          <div key={idx} className="card-white p-5 flex flex-col justify-between">
            <div className="flex items-start justify-between">
              <div>
                <h3 className="text-xl font-extrabold text-slate-800 tracking-tight">
                  {card.value}
                </h3>
                <p className="text-xs font-medium text-slate-400 mt-0.5">
                  {card.title}
                </p>
              </div>

              {/* Trend Indicator */}
              <div className="flex items-center gap-1">
                {card.trend === "up" ? (
                  <TrendingUp size={16} className="text-accent-green" />
                ) : (
                  <TrendingDown size={16} className="text-rose-500" />
                )}
              </div>
            </div>

            {/* Bottom Green Progress Line (Matches Screenshot) */}
            <div className="mt-4">
              <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                <div
                  className="bg-accent-green h-full rounded-full transition-all duration-500"
                  style={{ width: `${card.progress}%` }}
                />
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
