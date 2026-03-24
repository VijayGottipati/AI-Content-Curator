import { useState } from "react";
import { ExternalLink, ListPlus, Sparkles, ThumbsDown, ThumbsUp } from "lucide-react";
import { api } from "../../api/client";
import { useAppStore } from "../../store/useAppStore";
import SummaryModal from "./SummaryModal";

export default function ContentCard({ item }) {
  const { sessionId } = useAppStore();
  const [loading, setLoading] = useState(null);
  const [summary, setSummary] = useState(null);
  const [queued, setQueued] = useState(false);
  const isVideo = item.type === "VIDEO";

  const thumb =
    item.thumbnail_url ||
    `https://www.google.com/s2/favicons?domain_url=${encodeURIComponent(item.url)}&sz=128`;

  const addToPlaylist = async () => {
    setLoading("add");
    try {
      await api.post(`/playlist/${sessionId}/add`, { items: [item] });
      setQueued(true);
    } finally {
      setLoading(null);
    }
  };

  const summarize = async () => {
    setLoading("sum");
    try {
      const { data } = await api.post("/content/summarize", {
        content_item: item,
        summary_type: "brief",
      });
      setSummary(data.summary);
    } finally {
      setLoading(null);
    }
  };

  const feedback = async (liked) => {
    setLoading(liked ? "like" : "dislike");
    try {
      await api.post("/content/feedback", {
        session_id: sessionId,
        content_id: item.id,
        liked,
      });
    } finally {
      setLoading(null);
    }
  };

  const mood = item.mood_score ?? 0.5;
  const durationLabel =
    item.duration_seconds != null
      ? item.duration_seconds >= 3600
        ? `${Math.floor(item.duration_seconds / 3600)}h ${Math.floor((item.duration_seconds % 3600) / 60)}m`
        : item.duration_seconds >= 60
          ? `${Math.floor(item.duration_seconds / 60)} min`
          : `${item.duration_seconds}s`
      : null;

  return (
    <>
      <article className="group relative overflow-hidden rounded-[2rem] glass-card animate-fade-in-up">
        {/* Hover Glow Effect */}
        <div className="absolute inset-0 bg-gradient-to-br from-violet-500/5 to-fuchsia-500/5 opacity-0 transition-opacity duration-500 group-hover:opacity-100" />
        
        <a
          href={item.url}
          target="_blank"
          rel="noreferrer"
          className="relative block aspect-video overflow-hidden bg-surface-900"
        >
          <img
            src={thumb}
            alt=""
            className="h-full w-full object-cover transition duration-700 group-hover:scale-[1.05] group-hover:rotate-1"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-surface-950/90 via-transparent to-transparent opacity-80" />
          
          <div className="absolute left-3 top-3 flex gap-2">
            <span className="rounded-lg bg-black/60 px-2 py-0.5 text-[9px] font-black uppercase tracking-[0.15em] text-white backdrop-blur-md border border-white/10">
              {isVideo ? "Video" : "Article"}
            </span>
          </div>
          
          {durationLabel && (
            <span className="absolute bottom-3 right-3 rounded-md bg-black/60 px-2 py-0.5 text-[11px] font-bold text-white backdrop-blur-md">
              {durationLabel}
            </span>
          )}
          
          <div className="absolute inset-0 flex items-center justify-center bg-violet-600/10 opacity-0 transition-opacity duration-300 group-hover:opacity-100">
            <ExternalLink className="h-8 w-8 text-white/90 drop-shadow-glow" />
          </div>
        </a>

        <div className="relative space-y-4 p-5">
          <div>
            <a
              href={item.url}
              target="_blank"
              rel="noreferrer"
              className="font-display line-clamp-2 text-base font-bold leading-tight text-white transition-colors duration-300 hover:text-violet-300"
            >
              {item.title}
            </a>
            <p className="mt-1.5 text-[11px] font-bold uppercase tracking-widest text-slate-500">
              {item.channel_or_source}
            </p>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between text-[10px] font-black uppercase tracking-[0.1em] text-slate-500/80">
              <span>Theory</span>
              <span>Practical</span>
            </div>
            <div className="relative h-1.5 overflow-hidden rounded-full bg-surface-900 shadow-inner">
              <div
                className="h-full rounded-full bg-gradient-to-r from-violet-600 via-fuchsia-500 to-cyan-400 transition-all duration-700 ease-out shadow-glow-sm"
                style={{ width: `${Math.round(mood * 100)}%` }}
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={addToPlaylist}
              disabled={loading === "add" || queued}
              className={`btn-ghost py-2.5 text-[11px] font-bold uppercase tracking-wider ${queued ? "!text-emerald-400 !border-emerald-500/30" : ""}`}
            >
              <ListPlus className="h-3.5 w-3.5" />
              {queued ? "Queued ✓" : "Queue"}
            </button>
            <button
              type="button"
              onClick={summarize}
              disabled={loading === "sum"}
              className="btn-ghost py-2.5 text-[11px] font-bold uppercase tracking-wider"
            >
              <Sparkles className="h-3.5 w-3.5" />
              Summary
            </button>
          </div>
          
          <div className="flex items-center justify-between border-t border-white/5 pt-3">
            <div className="flex gap-1">
              <button
                type="button"
                onClick={() => feedback(true)}
                className="rounded-lg p-2 text-slate-500 transition-all hover:bg-emerald-500/10 hover:text-emerald-400 active:scale-90"
                title="Like"
              >
                <ThumbsUp className="h-4 w-4" />
              </button>
              <button
                type="button"
                onClick={() => feedback(false)}
                className="rounded-lg p-2 text-slate-500 transition-all hover:bg-rose-500/10 hover:text-rose-400 active:scale-90"
                title="Dislike"
              >
                <ThumbsDown className="h-4 w-4" />
              </button>
            </div>
            <div className="h-1.5 w-1.5 rounded-full bg-white/10" />
          </div>
        </div>
      </article>
      <SummaryModal summary={summary} onClose={() => setSummary(null)} />
    </>
  );
}
