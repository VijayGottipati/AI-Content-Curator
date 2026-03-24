import { useEffect } from "react";
import { ListMusic } from "lucide-react";
import PlaylistPanel from "../components/playlist/PlaylistPanel";
import { usePlaylist } from "../hooks/usePlaylist";

export default function PlaylistPage() {
  const { refresh } = usePlaylist();
  useEffect(() => {
    refresh();
  }, [refresh]);

  return (
    <div className="mx-auto flex h-[calc(100vh-3.5rem)] max-w-3xl flex-col animate-fade-in">
      <div className="shrink-0 border-b border-white/5 px-4 py-5 sm:px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-fuchsia-500/15 text-fuchsia-300">
            <ListMusic className="h-5 w-5" />
          </div>
          <div>
            <h1 className="font-display text-xl font-bold text-white">Playlist</h1>
            <p className="text-sm text-slate-500">Mood, queue, and what&apos;s up next.</p>
          </div>
        </div>
      </div>
      <div className="min-h-0 flex-1 overflow-hidden border-x border-white/5 md:mx-6 md:mt-0 md:rounded-b-2xl md:border md:border-t-0">
        <PlaylistPanel />
      </div>
    </div>
  );
}
