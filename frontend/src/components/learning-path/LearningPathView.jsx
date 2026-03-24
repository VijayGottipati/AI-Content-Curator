import { useState } from "react";
import { ArrowLeft, Calendar } from "lucide-react";
import { api } from "../../api/client";
import { useAppStore } from "../../store/useAppStore";
import DayCard from "./DayCard";
import PathProgress from "./PathProgress";

const tabs = [
  { id: "today", label: "Today" },
  { id: "upcoming", label: "Upcoming" },
  { id: "all", label: "All days" },
];

export default function LearningPathView({ path }) {
  const [tab, setTab] = useState("today");
  const { sessionId, setLearningPath } = useAppStore();
  if (!path) return null;
  const days = path.days || [];
  const currentDay = Math.max(1, (path.progress_day || 0) + 1);
  const filtered =
    tab === "today"
      ? days.filter((d) => d.day === currentDay)
      : tab === "upcoming"
        ? days.filter((d) => d.day > currentDay)
        : days;

  const advance = async () => {
    const { data } = await api.post(`/learning-path/${path.id}/advance`, { session_id: sessionId });
    setLearningPath(data);
  };

  return (
    <div className="space-y-8 animate-fade-in-up">
      <div className="flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between px-6 pt-6 sm:px-8 sm:pt-8">
        <div>
          <button
            type="button"
            onClick={() => setLearningPath(null)}
            className="mb-6 inline-flex items-center gap-2 text-[10px] font-black uppercase tracking-[0.2em] text-slate-500 transition-all hover:text-violet-400 hover:-translate-x-1"
          >
            <ArrowLeft className="h-4 w-4" />
            Return to Discover
          </button>
          <div className="flex items-center gap-2.5 text-violet-400">
            <Calendar className="h-4 w-4 animate-pulse" />
            <span className="text-[10px] font-black uppercase tracking-[0.2em]">Curated Roadmap</span>
          </div>
          <h1 className="font-display mt-3 text-4xl font-black tracking-tight text-white sm:text-5xl leading-[1.1]">
            {path.topic}
          </h1>
          <p className="mt-3 max-w-2xl text-base leading-relaxed text-slate-400">
            A structured <span className="text-white font-bold">{path.duration_days}-day</span> journey designed to master this domain through progressive content.
          </p>
        </div>
      </div>

      <div className="px-6 sm:px-8">
        <PathProgress current={Math.min(path.duration_days, currentDay)} total={path.duration_days} />
      </div>

      <div className="flex flex-wrap gap-3 px-6 sm:px-8">
        {tabs.map(({ id, label }) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`rounded-2xl px-6 py-3 text-xs font-bold uppercase tracking-widest transition-all duration-300 ${
              tab === id
                ? "bg-gradient-to-r from-violet-600 to-fuchsia-600 text-white shadow-glow"
                : "border border-white/10 bg-surface-800/40 text-slate-500 hover:border-white/20 hover:text-slate-200 hover:bg-surface-800/80 hover:shadow-glow-sm"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      <div className="space-y-4">
        {filtered.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-white/10 bg-white/[0.02] py-12 text-center text-slate-500">
            Nothing here for this tab.
          </div>
        ) : (
          filtered.map((d) => (
            <DayCard key={d.day} day={d} current={d.day === currentDay} onComplete={advance} />
          ))
        )}
      </div>
    </div>
  );
}
