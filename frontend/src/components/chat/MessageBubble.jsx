import { Bot, User } from "lucide-react";

export default function MessageBubble({ role, content }) {
  const isUser = role === "user";
  return (
    <div
      className={`animate-fade-in flex gap-3 ${isUser ? "flex-row-reverse" : "flex-row"} mb-4`}
    >
      <div
        className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl ${
          isUser
            ? "bg-gradient-to-br from-violet-500 to-fuchsia-600 text-white shadow-glow-sm"
            : "border border-white/10 bg-surface-800 text-violet-300"
        }`}
      >
        {isUser ? <User className="h-4 w-4" strokeWidth={2} /> : <Bot className="h-4 w-4" strokeWidth={2} />}
      </div>
      <div
        className={`max-w-[min(100%,32rem)] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? "bg-gradient-to-br from-violet-600/90 to-fuchsia-700/85 text-white shadow-glow-sm"
            : "glass-card text-slate-200"
        }`}
      >
        <p className="whitespace-pre-wrap break-words">{content || "\u00a0"}</p>
      </div>
    </div>
  );
}
