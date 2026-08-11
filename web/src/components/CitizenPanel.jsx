import { User, Mail, Phone, Car, Send } from "lucide-react";

export default function CitizenPanel({ citizen }) {
  if (!citizen) {
    return (
      <div className="glass rounded-2xl p-4">
        <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold mb-3 flex items-center gap-1.5">
          <User size={12} className="text-violet-400" /> Citizen Identification
        </p>
        <div className="text-center py-6">
          <div className="w-14 h-14 rounded-full bg-slate-800 border-2 border-dashed border-slate-600 flex items-center justify-center mx-auto mb-2">
            <User size={24} className="text-slate-600" />
          </div>
          <p className="text-slate-500 text-xs">Awaiting detection...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="glass rounded-2xl p-4">
      <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold mb-3 flex items-center gap-1.5">
        <User size={12} className="text-violet-400" /> Citizen Identified
      </p>

      <div className="flex items-center gap-3 mb-3">
        {/* Avatar */}
        <div className="w-12 h-12 rounded-full bg-gradient-to-br from-violet-600 to-sky-600 flex items-center justify-center text-white font-bold text-lg shrink-0">
          {citizen.name?.charAt(0) ?? "?"}
        </div>
        <div>
          <p className="font-bold text-white">{citizen.name}</p>
          <p className="text-[10px] text-violet-400 font-medium">✅ DATABASE MATCH</p>
        </div>
      </div>

      <div className="space-y-1.5 text-xs">
        <div className="flex items-center gap-2 text-slate-300">
          <Phone size={11} className="text-slate-500 shrink-0" />
          <span className="truncate">{citizen.phone}</span>
        </div>
        <div className="flex items-center gap-2 text-slate-300">
          <Mail size={11} className="text-slate-500 shrink-0" />
          <span className="truncate">{citizen.email}</span>
        </div>
        <div className="flex items-center gap-2 text-slate-300">
          <Car size={11} className="text-slate-500 shrink-0" />
          <span>{citizen.vehicle_type}</span>
        </div>
      </div>

      {citizen.alert_status && (
        <div className="mt-3 flex items-center gap-2 text-[10px] font-semibold
          bg-green-900/30 border border-green-800 rounded-lg px-3 py-1.5 text-green-400">
          <Send size={11} />
          {citizen.alert_status}
        </div>
      )}
    </div>
  );
}
