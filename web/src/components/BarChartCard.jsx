import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from "chart.js";
import { Bar } from "react-chartjs-2";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

export default function BarChartCard() {
  const data = {
    labels: ["Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"],
    datasets: [
      {
        label: "Vehicles Count",
        data: [65, 80, 70, 85, 90, 75, 95],
        backgroundColor: "#3b82f6",
        borderRadius: 4,
        barPercentage: 0.5,
        categoryPercentage: 0.6,
      },
      {
        label: "Flow Efficiency",
        data: [45, 55, 60, 65, 75, 70, 80],
        backgroundColor: "#70c63b",
        borderRadius: 4,
        barPercentage: 0.5,
        categoryPercentage: 0.6,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: "bottom",
        labels: {
          usePointStyle: true,
          boxWidth: 8,
          font: { size: 10, family: "Inter" },
          color: "#64748b",
        },
      },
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
      <h3 className="text-sm font-bold text-slate-800 mb-3">Bar Chart</h3>
      <div className="flex-1 w-full min-h-[200px]">
        <Bar data={data} options={options} />
      </div>
    </div>
  );
}
