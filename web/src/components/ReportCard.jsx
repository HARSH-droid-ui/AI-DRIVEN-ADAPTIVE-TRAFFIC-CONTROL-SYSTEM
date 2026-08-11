import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
} from "chart.js";
import { Line } from "react-chartjs-2";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip);

export default function ReportCard() {
  const data = {
    labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep"],
    datasets: [
      {
        label: "Violations Cleared",
        data: [15, 25, 45, 38, 48, 55, 62, 75, 110],
        borderColor: "#70c63b",
        borderWidth: 2.5,
        pointRadius: 3,
        pointBackgroundColor: "#70c63b",
        tension: 0.35,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: "#1e293b",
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
    <div className="card-white p-5 flex flex-col h-full min-h-[280px]">
      <h3 className="text-sm font-bold text-slate-800 mb-3">Enforcement Report</h3>
      <div className="flex-1 w-full min-h-[200px]">
        <Line data={data} options={options} />
      </div>
    </div>
  );
}
