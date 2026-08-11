import { useEffect, useRef } from "react";
import {
  Chart as ChartJS, CategoryScale, LinearScale,
  PointElement, LineElement, Filler, Tooltip
} from "chart.js";
import { Line } from "react-chartjs-2";
import { TrendingUp } from "lucide-react";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Filler, Tooltip);

const MAX_POINTS = 30;

export default function AnalyticsChart({ vehicleCount = 0 }) {
  const labelsRef = useRef([]);
  const dataRef   = useRef([]);
  const chartRef  = useRef(null);

  useEffect(() => {
    const now = new Date().toLocaleTimeString("en-IN", { hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" });
    labelsRef.current.push(now);
    dataRef.current.push(vehicleCount);
    if (labelsRef.current.length > MAX_POINTS) {
      labelsRef.current.shift();
      dataRef.current.shift();
    }
    if (chartRef.current) {
      chartRef.current.data.labels = [...labelsRef.current];
      chartRef.current.data.datasets[0].data = [...dataRef.current];
      chartRef.current.update("none");
    }
  }, [vehicleCount]);

  const data = {
    labels: [],
    datasets: [{
      label: "Vehicles",
      data: [],
      fill: true,
      borderColor: "#38bdf8",
      backgroundColor: "rgba(56,189,248,0.1)",
      borderWidth: 2,
      pointRadius: 0,
      tension: 0.4,
    }],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    plugins: { legend: { display: false }, tooltip: { mode: "index", intersect: false } },
    scales: {
      x: { display: false },
      y: {
        min: 0,
        ticks: { color: "#64748b", font: { size: 10 }, stepSize: 1 },
        grid:  { color: "rgba(51,65,85,0.4)" },
        border:{ color: "transparent" },
      },
    },
  };

  return (
    <div className="glass rounded-2xl p-4">
      <div className="flex items-center gap-1.5 mb-3">
        <TrendingUp size={12} className="text-sky-400" />
        <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold">
          Vehicle Count — Live Chart
        </p>
      </div>
      <div style={{ height: 100 }}>
        <Line ref={chartRef} data={data} options={options} />
      </div>
    </div>
  );
}
