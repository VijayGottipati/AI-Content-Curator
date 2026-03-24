export default function PathProgress({ current, total }) {
  const pct = total ? Math.min(100, Math.round((current / total) * 100)) : 0;
  return (
    <div className="rounded-2xl border border-white/5 bg-surface-850/50 p-4 sm:p-5">
      <div className="flex items-end justify-between gap-4">
        <div>
          <p className="text-[11px] font-semibold uppercase tracking-wider text-violet-300/80">Progress</p>
          <p className="font-display mt-1 text-2xl font-bold text-white">
            Day {current}
            <span className="text-slate-500"> / {total}</span>
          </p>
        </div>
        <div className="text-right">
          <p className="text-3xl font-bold tabular-nums text-transparent bg-clip-text bg-gradient-to-r from-violet-400 to-fuchsia-400">
            {pct}%
          </p>
        </div>
      </div>
      <div className="mt-4 h-2 overflow-hidden rounded-full bg-surface-800">
        <div
          className="h-full rounded-full bg-gradient-to-r from-violet-500 via-fuchsia-500 to-cyan-400 transition-all duration-700 ease-out"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
