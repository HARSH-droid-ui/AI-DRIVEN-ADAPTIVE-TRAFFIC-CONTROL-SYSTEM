import { useState, useEffect, useRef } from "react";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend,
} from "chart.js";
import { Line } from "react-chartjs-2";
import { Video, BarChart2, Maximize2 } from "lucide-react";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Filler,
  Tooltip,
  Legend
);

const API = "http://localhost:5000";

export default function LineChartCard({ vehicleCount = 0 }) {
  const [activeView, setActiveView] = useState("chart"); // 'chart' or 'live'
  const labelsRef = useRef([
    "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00"
  ]);
  const trafficDataRef = useRef([15, 22, 35, 28, 42, 68, 85, 45, 52]);
  const speedDataRef = useRef([45, 50, 48, 55, 60, 52, 40, 58, 62]);

  useEffect(() => {
    if (vehicleCount > 0) {
      const now = new Date().toLocaleTimeString("en-IN", {
        hour12: false,
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
      });
      labelsRef.current.push(now);
      trafficDataRef.current.push(vehicleCount * 12 + Math.floor(Math.random() * 10));
      speedDataRef.current.push(45 + Math.floor(Math.random() * 15));

      if (labelsRef.current.length > 12) {
        labelsRef.current.shift();
        trafficDataRef.current.shift();
        speedDataRef.current.shift();
      }
    }
  }, [vehicleCount]);

  const chartData = {
    labels: labelsRef.current,
    datasets: [
      {
        label: "Traffic Volume",
        data: trafficDataRef.current,
        fill: true,
        borderColor: "#70c63b",
        backgroundColor: (context) => {
          const ctx = context.chart.ctx;
          const gradient = ctx.createLinearGradient(0, 0, 0, 260);
          gradient.addColorStop(0, "rgba(112, 198, 59, 0.4)");
          gradient.addColorStop(1, "rgba(112, 198, 59, 0.02)");
          return gradient;
        },
        borderWidth: 3,
        pointRadius: 2,
        tension: 0.45,
      },
      {
        label: "Average Speed",
        data: speedDataRef.current,
        fill: true,
        borderColor: "#3b82f6",
        backgroundColor: (context) => {
          const ctx = context.chart.ctx;
          const gradient = ctx.createLinearGradient(0, 0, 0, 260);
          gradient.addColorStop(0, "rgba(59, 130, 246, 0.3)");
          gradient.addColorStop(1, "rgba(59, 130, 246, 0.01)");
          return gradient;
        },
        borderWidth: 3,
        pointRadius: 2,
        tension: 0.45,
      },
    ],
  };

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: "bottom",
        labels: {
          usePointStyle: true,
          boxWidth: 8,
          font: { size: 11, family: "Inter" },
          color: "#64748b",
        },
      },
      tooltip: {
        mode: "index",
        intersect: false,
        backgroundColor: "#1e293b",
        titleFont: { size: 12, family: "Inter" },
        bodyFont: { size: 11, family: "Inter" },
        padding: 10,
        cornerRadius: 6,
      },
    },
    scales: {
      x: {
        grid: { display: false },
        ticks: { color: "#94a3b8", font: { size: 10, family: "Inter" } },
      },
      y: {
        grid: { color: "#f1f5f9" },
        ticks: { color: "#94a3b8", font: { size: 10, family: "Inter" } },
      },
    },
  };

  return (
    <div className="card-white p-5 flex flex-col h-full min-h-[360px]">
      {/* Card Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <h3 className="text-sm font-bold text-slate-800">
            {activeView === "chart" ? "Line Chart — Traffic Flow" : "Live Computer Vision Stream"}
          </h3>
          <div className="flex bg-slate-100 p-0.5 rounded-lg text-xs">
            <button
              onClick={() => setActiveView("chart")}
              className={`px-2.5 py-1 rounded-md font-medium transition ${
                activeView === "chart" ? "bg-white text-slate-800 shadow-xs" : "text-slate-500 hover:text-slate-700"
              }`}
            >
              Chart
            </button>
            <button
              onClick={() => setActiveView("live")}
              className={`px-2.5 py-1 rounded-md font-medium transition ${
                activeView === "live" ? "bg-white text-slate-800 shadow-xs" : "text-slate-500 hover:text-slate-700"
              }`}
            >
              Live Cam
            </button>
          </div>
        </div>

        <button className="text-slate-400 hover:text-slate-600 transition">
          <Maximize2 size={15} />
        </button>
      </div>

      {/* Content View */}
      <div className="flex-1 relative w-full h-full min-h-[260px]">
        {activeView === "chart" ? (
          <div className="h-[260px] w-full">
            <Line data={chartData} options={chartOptions} />
          </div>
        ) : (
          <div className="w-full h-[260px] bg-slate-950 rounded-xl overflow-hidden relative flex items-center justify-center">
            <img
              src={`${API}/video_feed`}
              alt="Live camera stream"
              className="w-full h-full object-contain"
              onError={(e) => {
                e.target.style.display = "none";
              }}
            />
            <div className="absolute top-3 left-3 bg-black/60 backdrop-blur text-white text-[10px] font-semibold px-2.5 py-1 rounded-md flex items-center gap-1.5 border border-white/10">
              <span className="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
              YOLO11x AI DETECTOR (640px)
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
