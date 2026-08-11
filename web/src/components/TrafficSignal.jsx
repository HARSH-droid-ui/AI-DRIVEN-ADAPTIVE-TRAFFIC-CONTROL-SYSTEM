export default function TrafficSignal({ state = "GREEN", timer = 5, emergency = false }) {
  const isRed    = state === "RED"    && !emergency;
  const isYellow = state === "YELLOW" && !emergency;
  const isGreen  = state === "GREEN"  || emergency;

  const stateLabel = emergency
    ? "EMERGENCY PRIORITY"
    : state === "GREEN"  ? "CLEAR FLOW"
    : state === "YELLOW" ? "CAUTION"
    : "HEAVY CONGESTION";

  const stateColor = emergency ? "text-red-400"
    : state === "GREEN"  ? "text-green-400"
    : state === "YELLOW" ? "text-yellow-400"
    : "text-red-400";

  return (
    <div className="glass rounded-2xl p-5 flex flex-col items-center gap-3">
      <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold">Signal Housing</p>

      {/* Housing */}
      <div className="bg-slate-900 rounded-2xl p-4 flex flex-col items-center gap-3 border border-slate-700 shadow-2xl"
        style={{ minWidth: 80 }}>

        {/* Red */}
        <div className="relative">
          {isRed && <div className="absolute inset-0 rounded-full bg-red-500 opacity-30 ping-slow scale-110" />}
          <div className={`bulb bulb-red ${isRed ? "bulb-on-red" : "bulb-off-red"}`} />
        </div>

        {/* Yellow */}
        <div className="relative">
          {isYellow && <div className="absolute inset-0 rounded-full bg-yellow-500 opacity-30 ping-slow scale-110" />}
          <div className={`bulb bulb-yellow ${isYellow ? "bulb-on-yellow" : "bulb-off-yellow"}`} />
        </div>

        {/* Green */}
        <div className="relative">
          {isGreen && <div className="absolute inset-0 rounded-full bg-green-500 opacity-30 ping-slow scale-110" />}
          <div className={`bulb bulb-green ${isGreen ? "bulb-on-green" : "bulb-off-green"}`} />
        </div>
      </div>

      {/* State label */}
      <div className="text-center">
        <p className={`text-sm font-bold ${stateColor}`}>{stateLabel}</p>
        {!emergency && (
          <p className="text-xs text-slate-400 mt-0.5">
            Phase Timer: <span className="text-sky-400 font-semibold">{timer}s</span>
          </p>
        )}
        {emergency && (
          <p className="text-xs text-red-400 mt-0.5 animate-pulse">🚨 AMBULANCE PRIORITY</p>
        )}
      </div>
    </div>
  );
}
