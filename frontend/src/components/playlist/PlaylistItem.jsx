import { GripVertical, Trash2 } from "lucide-react";

export default function PlaylistItem({ item, onRemove }) {
  const thumb =
    item.thumbnail_url ||
    `https://www.google.com/s2/favicons?domain_url=${encodeURIComponent(item.url)}&sz=64`;

  return (
    <div className="group flex animate-fade-in-up items-center gap-4 rounded-2xl border border-white/[0.03] bg-surface-850/40 p-3 transition-all duration-300 hover:border-violet-500/30 hover:bg-surface-800/80 hover:shadow-glow-sm">
      <div className="flex shrink-0 items-center justify-center text-slate-600 opacity-20 transition group-hover:opacity-100">
        <GripVertical className="h-4 w-4" />
      </div>
      <div className="relative h-12 w-12 shrink-0 overflow-hidden rounded-xl bg-surface-900 border border-white/10">
        <img src={thumb} alt="" className="h-full w-full object-cover transition-transform group-hover:scale-110" />
      </div>
      <div className="min-w-0 flex-1">
        <p className="line-clamp-1 text-sm font-bold tracking-tight text-slate-100 group-hover:text-white transition-colors">{item.title}</p>
        <p className="mt-0.5 truncate text-[10px] font-bold uppercase tracking-widest text-slate-500">{item.channel_or_source || "Source"}</p>
      </div>
      <button
        type="button"
        onClick={() => onRemove(item.id)}
        className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl text-slate-600 transition-all hover:bg-rose-500/10 hover:text-rose-400 active:scale-90"
        title="Remove"
      >
        <Trash2 className="h-4.5 w-4.5" />
      </button>
    </div>
  );
}
