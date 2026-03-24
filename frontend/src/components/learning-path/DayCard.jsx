import { CheckCircle2, Clock, Target } from "lucide-react";
import ContentGrid from "../content/ContentGrid";

export default function DayCard({ day, current, onComplete }) {
  return (
    <div
      className={`animate-fade-in rounded-2xl border p-4 sm:p-5 ${
        current
          ? "border-violet-500/35 bg-gradient-to-br from-violet-500/10 to-fuchsia-500/5 shadow-glow-sm"
          : "border-white/5 glass-card"
      }`}
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <span className="inline-flex items-center rounded-lg bg-white/5 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-violet-300">
            Day {day.day}
          </span>
          <h3 className="font-display mt-2 text-lg font-bold text-white sm:text-xl">{day.title}</h3>
          {day.description && <p className="mt-1 text-sm text-slate-400">{day.description}</p>}
        </div>
        <div className="flex items-center gap-1.5 rounded-lg border border-white/10 bg-surface-900/80 px-3 py-1.5 text-xs text-slate-400">
          <Clock className="h-3.5 w-3.5 text-cyan-400/80" />
          ~{day.estimated_minutes} min
        </div>
      </div>
      <div className="mt-4">
        <p className="mb-2 flex items-center gap-2 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
          <Target className="h-3.5 w-3.5 text-fuchsia-400/70" />
          Objectives
        </p>
        <ul className="space-y-1.5 text-sm text-slate-300">
          {(day.learning_objectives || []).map((o, i) => (
            <li key={i} className="flex gap-2">
              <span className="mt-1.5 h-1 w-1 shrink-0 rounded-full bg-violet-400" />
              {o}
            </li>
          ))}
        </ul>
      </div>
      <div className="mt-4">
        <ContentGrid items={day.content_items || []} />
      </div>
      {current && (
        <button type="button" onClick={onComplete} className="btn-primary mt-4 w-full sm:w-auto">
          <CheckCircle2 className="h-4 w-4" />
          Mark day complete
        </button>
      )}
    </div>
  );
}
