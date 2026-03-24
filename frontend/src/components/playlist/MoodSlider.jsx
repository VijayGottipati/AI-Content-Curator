export default function MoodSlider({ value, onChange }) {
  return (
    <div className="rounded-2xl border border-white/[0.05] bg-surface-900/60 p-5 shadow-inner">
      <div className="mb-4 flex items-center justify-between text-[10px] font-black uppercase tracking-[0.2em]">
        <span className="text-indigo-400">Deep Theory</span>
        <span className="text-fuchsia-400">Quick Hacks</span>
      </div>
      <input
        type="range"
        min="0"
        max="1"
        step="0.01"
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        className="mood-range w-full"
        aria-label="Mood selection"
      />
      <p className="mt-4 text-center text-[10px] font-medium leading-relaxed text-slate-500">
        Adapting your queue for <span className="text-slate-300">{value < 0.3 ? "intensive learning" : value > 0.7 ? "casual browsing" : "balanced learning"}</span>
      </p>
    </div>
  );
}
