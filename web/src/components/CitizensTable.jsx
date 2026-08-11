import { useEffect, useState } from "react";
import { useApi } from "../hooks/useApi";
import { Database, Save, CheckCircle } from "lucide-react";

export default function CitizensTable() {
  const { get, put } = useApi();
  const [citizens, setCitizens] = useState([]);
  const [selected, setSelected] = useState(null);
  const [form, setForm]         = useState({});
  const [saved, setSaved]       = useState(false);

  useEffect(() => {
    get("/api/citizens").then(setCitizens).catch(() => {});
  }, []);

  function selectRow(c) {
    setSelected(c);
    setForm({ name: c.name, phone: c.phone, email: c.email, vehicle_type: c.vehicle_type });
    setSaved(false);
  }

  async function saveChanges() {
    if (!selected) return;
    await put(`/api/citizens/${selected.id}`, form);
    setCitizens(cs => cs.map(c => c.id === selected.id ? { ...c, ...form } : c));
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }

  return (
    <div className="glass rounded-2xl p-4 flex flex-col h-full">
      <div className="flex items-center gap-1.5 mb-3">
        <Database size={12} className="text-teal-400" />
        <p className="text-[10px] text-slate-400 uppercase tracking-widest font-semibold">
          Citizens Database
        </p>
        <span className="ml-auto text-[10px] bg-teal-900/30 border border-teal-800 text-teal-400 px-2 rounded-full">
          {citizens.length} records
        </span>
      </div>

      <div className="flex gap-3 flex-1 overflow-hidden">
        {/* Table */}
        <div className="flex-1 overflow-y-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="text-slate-500 border-b border-slate-800 sticky top-0 bg-slate-900/80">
                <th className="text-left py-1.5 px-2">ID</th>
                <th className="text-left py-1.5 px-2">Name</th>
                <th className="text-left py-1.5 px-2">Vehicle</th>
                <th className="text-left py-1.5 px-2">Face</th>
              </tr>
            </thead>
            <tbody>
              {citizens.map(c => (
                <tr key={c.id}
                  onClick={() => selectRow(c)}
                  className={`cursor-pointer border-b border-slate-800/50 hover:bg-slate-800/60 transition-colors
                    ${selected?.id === c.id ? "bg-sky-900/30 border-sky-800" : ""}`}>
                  <td className="py-2 px-2 text-slate-500">{c.id}</td>
                  <td className="py-2 px-2 font-medium text-white">{c.name}</td>
                  <td className="py-2 px-2 text-slate-400">{c.vehicle_type}</td>
                  <td className="py-2 px-2">
                    {c.has_face
                      ? <span className="text-green-400">✅</span>
                      : <span className="text-red-400">❌</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Edit panel */}
        {selected && (
          <div className="w-52 shrink-0 bg-slate-900/60 rounded-xl p-3 border border-slate-700 flex flex-col gap-2">
            <p className="text-[10px] text-slate-400 font-semibold uppercase">Edit Citizen</p>
            {["name","phone","email","vehicle_type"].map(f => (
              <div key={f}>
                <label className="text-[10px] text-slate-500 capitalize">{f.replace("_"," ")}</label>
                <input value={form[f] ?? ""}
                  onChange={e => setForm(p => ({...p,[f]:e.target.value}))}
                  className="w-full bg-slate-800 border border-slate-700 rounded px-2 py-1 text-xs
                    text-white focus:outline-none focus:border-sky-600 mt-0.5" />
              </div>
            ))}
            <button onClick={saveChanges}
              className={`mt-1 flex items-center justify-center gap-1.5 text-xs font-semibold
                py-1.5 rounded-lg transition-all
                ${saved ? "bg-green-700 text-green-200" : "bg-sky-700 hover:bg-sky-600 text-white"}`}>
              {saved ? <><CheckCircle size={12}/> Saved!</> : <><Save size={12}/> Save</>}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
