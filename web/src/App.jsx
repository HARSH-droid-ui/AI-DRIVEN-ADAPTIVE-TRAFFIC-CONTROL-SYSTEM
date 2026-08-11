import { useState } from "react";
import { useSSE } from "./hooks/useApi";
import Sidebar from "./components/Sidebar";
import TopNav from "./components/TopNav";
import DashboardHeader from "./components/DashboardHeader";
import KpiCards from "./components/KpiCards";
import LineChartCard from "./components/LineChartCard";
import ChatBoxCard from "./components/ChatBoxCard";
import BarChartCard from "./components/BarChartCard";
import PieChartCard from "./components/PieChartCard";
import ReportCard from "./components/ReportCard";

// Embedded detail view components for extra tabs
import TrafficSignal from "./components/TrafficSignal";
import MetricsPanel from "./components/MetricsPanel";
import LiveFeed from "./components/LiveFeed";
import CitizenPanel from "./components/CitizenPanel";
import CitizensTable from "./components/CitizensTable";
import ViolationsLog from "./components/ViolationsLog";

export default function App() {
  const [activeTab, setActiveTab] = useState("dashboard");
  const data = useSSE();

  const handleToggleEmergency = async () => {
    try {
      await fetch("http://localhost:5000/api/emergency", { method: "POST" });
    } catch (err) {
      console.log("Emergency API call error:", err);
    }
  };

  return (
    <div className="flex min-h-screen bg-[#f0f3f8]">
      {/* 1. Dark Navy Left Sidebar (Matching Screenshot) */}
      <Sidebar activeTab={activeTab} setActiveTab={setActiveTab} />

      {/* Main Right Content Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* 2. Top Header Navigation (Matching Screenshot) */}
        <TopNav data={data} />

        {/* 3. Main Dashboard Body Container */}
        <main className="p-6 flex-1">
          {/* Sub-header Breadcrumb + Green Action Button */}
          <DashboardHeader
            data={data}
            onToggleEmergency={handleToggleEmergency}
          />

          {/* MAIN DASHBOARD TAB VIEW (Exact screenshot grid layout) */}
          {activeTab === "dashboard" && (
            <div className="space-y-6 fade-in">
              {/* Row 1: 4 Top KPI Stat Cards with Green Line */}
              <KpiCards data={data} />

              {/* Row 2: Smooth Line Chart (Left) + Chat Box (Right) */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div className="lg:col-span-7">
                  <LineChartCard vehicleCount={data?.vehicle_count ?? 0} />
                </div>
                <div className="lg:col-span-5">
                  <ChatBoxCard data={data} />
                </div>
              </div>

              {/* Row 3: Bar Chart (Left) + Pie Chart (Middle) + Report Line Chart (Right) */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <BarChartCard />
                <PieChartCard />
                <ReportCard />
              </div>
            </div>
          )}

          {/* SIGNAL CONTROLS TAB VIEW */}
          {activeTab === "elements" && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 fade-in">
              <div className="lg:col-span-8">
                <LiveFeed />
              </div>
              <div className="lg:col-span-4 space-y-6">
                <TrafficSignal
                  state={data?.traffic_state}
                  timer={data?.state_timer}
                  emergency={data?.emergency_mode}
                />
                <MetricsPanel data={data} />
              </div>
            </div>
          )}

          {/* TRAFFIC ANALYTICS TAB VIEW */}
          {activeTab === "charts" && (
            <div className="space-y-6 fade-in">
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
                <div className="lg:col-span-8">
                  <LineChartCard vehicleCount={data?.vehicle_count ?? 0} />
                </div>
                <div className="lg:col-span-4">
                  <PieChartCard />
                </div>
              </div>
              <BarChartCard />
            </div>
          )}

          {/* VIOLATIONS LOG TAB VIEW */}
          {activeTab === "widgets" && (
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 fade-in">
              <div className="lg:col-span-7">
                <ViolationsLog violations={data?.violations ?? []} />
              </div>
              <div className="lg:col-span-5">
                <CitizenPanel citizen={data?.citizen_match} />
              </div>
            </div>
          )}

          {/* CITIZEN DATABASE TAB VIEW */}
          {activeTab === "tables" && (
            <div className="fade-in min-h-[500px]">
              <CitizensTable />
            </div>
          )}

          {/* LAW ENFORCEMENT & SETTINGS */}
          {(activeTab === "enforcement" || activeTab === "settings") && (
            <div className="card-white p-8 fade-in">
              <h3 className="text-base font-bold text-slate-800 mb-2">
                System Administration & Enforcement
              </h3>
              <p className="text-xs text-slate-500 mb-4">
                Configure Automated Penalties, DLT SMS Providers, and AI Camera Detection Sensitivity.
              </p>
              <div className="p-4 bg-slate-50 rounded-lg border border-slate-200 text-xs space-y-2 text-slate-600">
                <p><strong>YOLO Engine:</strong> YOLO11x (conf=0.35, imgsz=640)</p>
                <p><strong>Face Recognition:</strong> DeepFace (VGG-Face / ArcFace)</p>
                <p><strong>Alert Gateways:</strong> Authkey.io SMS & Gmail SMTP</p>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
