import { DndContext } from "@dnd-kit/core";
import { useEffect } from "react";
import { ListMusic, RefreshCw } from "lucide-react";
import { api } from "../../api/client";
import { usePlaylist } from "../../hooks/usePlaylist";
import { useAppStore } from "../../store/useAppStore";
import MoodSlider from "./MoodSlider";
import PlaylistItem from "./PlaylistItem";

export default function PlaylistPanel() {
  const { sessionId } = useAppStore();
  const { playlist, refresh, setMood } = usePlaylist();
  useEffect(() => {
    refresh();
  }, [refresh]);

  const remove = async (id) => {
    await api.delete(`/playlist/${sessionId}/item/${id}`);
    refresh();
  };

  const count = playlist?.items?.length ?? 0;

  return (
    <aside className="flex h-full min-h-0 flex-col bg-surface-950/20">
      <div className="shrink-0 border-b border-white/5 p-6 sm:p-8">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500/20 to-fuchsia-500/20 text-violet-400 border border-violet-500/20 shadow-glow-sm">
              <ListMusic className="h-5 w-5" />
            </div>
            <div>
              <h2 className="font-display text-base font-black tracking-tight text-white">Up Queue</h2>
              <p className="text-[10px] font-bold uppercase tracking-widest text-slate-500">
                {count} {count !== 1 ? "Items" : "Item"} total
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => refresh()}
            className="group rounded-xl p-2.5 text-slate-500 transition-all hover:bg-white/5 hover:text-violet-300 active:rotate-180"
            title="Refresh"
          >
            <RefreshCw className="h-5 w-5 transition-transform group-hover:scale-110" />
          </button>
        </div>
        <div className="mt-8 transition-all hover:scale-[1.02]">
          <MoodSlider value={playlist?.mood ?? 0.5} onChange={setMood} />
        </div>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto p-6 sm:p-8">
        <DndContext>
          <div className="space-y-3">
            {count === 0 && (
              <div className="rounded-[2rem] border border-dashed border-white/10 bg-white/[0.01] px-6 py-12 text-center animate-pulse">
                <p className="font-display text-sm font-bold text-slate-400">Queue empty.</p>
                <p className="mt-2 text-xs text-slate-600 max-w-[150px] mx-auto leading-relaxed">
                  Add content to your personal learning stream.
                </p>
              </div>
            )}
            {(playlist?.items || []).map((item) => (
              <PlaylistItem key={item.id} item={item} onRemove={remove} />
            ))}
          </div>
        </DndContext>
      </div>
    </aside>
  );
}
