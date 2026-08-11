import { useState } from "react";
import { Send, Shield, User, BellRing } from "lucide-react";

export default function ChatBoxCard({ data }) {
  const [messages, setMessages] = useState([
    {
      id: 1,
      sender: "Marie M",
      role: "Traffic Control HQ",
      text: "Feels like it's been a while! How are you? Do you have time for the remainder of the shift to help me with an ongoing incident?",
      time: "09:01",
      isUser: false,
    },
    {
      id: 2,
      sender: "Officer Admin",
      role: "System Operator",
      text: "Hi Marie, Glad to hear from you. I'm fine, what about you? Of course I will help with this project!",
      time: "09:02",
      isUser: true,
    },
  ]);
  const [input, setInput] = useState("");

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    setMessages((prev) => [
      ...prev,
      {
        id: Date.now(),
        sender: "Officer Admin",
        role: "Operator",
        text: input,
        time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        isUser: true,
      },
    ]);
    setInput("");
  };

  return (
    <div className="card-white p-5 flex flex-col h-full min-h-[360px]">
      {/* Header */}
      <div className="flex items-center justify-between mb-2 pb-2 border-b border-slate-100">
        <h3 className="text-sm font-bold text-slate-800">Chat Box</h3>
        <span className="text-[11px] font-semibold text-slate-400">Today</span>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto space-y-4 my-2 pr-1 text-xs">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex items-start gap-2.5 ${msg.isUser ? "flex-row-reverse" : "flex-row"}`}
          >
            {/* Avatar */}
            <div
              className={`w-7 h-7 rounded-full flex items-center justify-center text-[10px] font-bold text-white shrink-0 ${
                msg.isUser ? "bg-purple-600" : "bg-slate-700"
              }`}
            >
              {msg.isUser ? "OA" : "MM"}
            </div>

            {/* Bubble */}
            <div className={`max-w-[78%] rounded-2xl p-3 shadow-2xs ${
              msg.isUser
                ? "bg-purple-600 text-white rounded-tr-none"
                : "bg-slate-100 text-slate-700 rounded-tl-none border border-slate-200/60"
            }`}>
              <div className="flex items-center justify-between gap-2 mb-1">
                <span className={`font-bold text-[10px] ${msg.isUser ? "text-purple-200" : "text-slate-800"}`}>
                  {msg.sender}
                </span>
                <span className={`text-[9px] ${msg.isUser ? "text-purple-200/80" : "text-slate-400"}`}>
                  {msg.time}
                </span>
              </div>
              <p className="leading-relaxed">{msg.text}</p>
            </div>
          </div>
        ))}
      </div>

      {/* Input Form with Green Send Button matching Screenshot */}
      <form onSubmit={handleSend} className="mt-auto pt-2 flex items-center gap-2">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Enter Message..."
          className="flex-1 bg-slate-100 text-slate-700 text-xs px-3.5 py-2.5 rounded-lg border border-slate-200 focus:outline-none focus:bg-white focus:border-slate-300 transition"
        />
        <button
          type="submit"
          className="bg-accent-green hover:opacity-90 text-white font-semibold text-xs px-4 py-2.5 rounded-lg flex items-center gap-1.5 transition shadow-sm shrink-0"
        >
          <span>Send</span>
          <Send size={12} className="fill-white" />
        </button>
      </form>
    </div>
  );
}
