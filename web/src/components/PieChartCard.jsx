import { Chart as ChartJS, ArcElement, Tooltip, Legend } from "chart.js";
import { Pie } from "react-chartjs-2";

ChartJS.register(ArcElement, Tooltip, Legend);

export default function PieChartCard() {
  const data = {
    labels: ["Cars (38.7%)", "Bikes (25.8%)", "Trucks & Buses (35.5%)"],
    datasets: [
      {
        data: [38.7, 25.8, 35.5],
        backgroundColor: ["#ef4444", "#70c63b", "#3b82f6"],
        borderWidth: 2,
        borderColor: "#ffffff",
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
  };

  return (
    <div className="card-white p-5 flex flex-col h-full min-h-[280px]">
      <h3 className="text-sm font-bold text-slate-800 mb-3">Pie Chart</h3>
      <div className="flex-1 w-full min-h-[200px] flex items-center justify-center">
        <Pie data={data} options={options} />
      </div>
    </div>
  );
}
