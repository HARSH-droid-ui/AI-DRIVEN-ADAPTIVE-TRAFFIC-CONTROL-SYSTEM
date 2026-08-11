import { Video, VideoOff } from "lucide-react";

const API = "http://localhost:5000";

export default function LiveFeed() {
  return (
    <div className="glass rounded-2xl overflow-hidden flex flex-col h-full">
      {/* Header bar */}
      <div className="flex items-center justify-between px-4 py-2 bg-slate-900/60 border-b border-slate-800">
        <div className="flex items-center gap-2">
          <Video size={14} className="text-sky-400" />
          <span className="text-xs font-semibold text-slate-300">LIVE AI VISION STREAM</span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="w-2 h-2 rounded-full bg-red-500 animate-pulse" />
          <span className="text-[10px] text-red-400 font-semibold">REC</span>
          <span className="text-[10px] text-slate-500 ml-2">YOLO11x · 640px</span>
        </div>
      </div>

      {/* MJPEG stream */}
      <div className="flex-1 relative bg-black flex items-center justify-center" style={{ minHeight: 380 }}>
        <img
          src={`${API}/video_feed`}
          alt="Live camera feed"
          className="w-full h-full object-contain"
          onError={e => { e.target.style.display = "none"; }}
        />
        {/* Overlay scan lines for aesthetic */}
        <div className="absolute inset-0 pointer-events-none"
          style={{
            background: "repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(0,0,0,0.03) 2px,rgba(0,0,0,0.03) 4px)"
          }} />
        {/* Corner brackets */}
        {["top-2 left-2","top-2 right-2","bottom-2 left-2","bottom-2 right-2"].map((pos,i) => (
          <div key={i} className={`absolute ${pos} w-6 h-6 border-sky-500/60
            ${i===0?"border-t-2 border-l-2":i===1?"border-t-2 border-r-2":i===2?"border-b-2 border-l-2":"border-b-2 border-r-2"}`} />
        ))}
      </div>

      {/* Footer */}
      <div className="px-4 py-1.5 bg-slate-900/60 border-t border-slate-800 flex justify-between text-[10px] text-slate-500">
        <span>VIRTUAL ENFORCEMENT STOP-LINE: Y=300</span>
        <span>conf=0.35 · threaded inference</span>
      </div>
    </div>
  );
}
