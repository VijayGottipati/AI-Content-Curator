import ChatPanel from "../components/chat/ChatPanel";
import LearningPathView from "../components/learning-path/LearningPathView";
import PlaylistPanel from "../components/playlist/PlaylistPanel";
import { useAppStore } from "../store/useAppStore";

export default function Home() {
  const { activeLearningPath } = useAppStore();
  if (activeLearningPath) {
    return (
      <div className="animate-fade-in mx-auto max-w-6xl px-4 py-6 sm:px-6">
        <LearningPathView path={activeLearningPath} />
      </div>
    );
  }
  return (
    <div className="mx-auto grid h-[calc(100vh-6.6rem)] max-w-[1600px] grid-cols-1 gap-4 p-4 md:grid-cols-12 md:gap-0 md:p-0 xl:h-full xl:p-0">
      <div className="relative flex min-h-[55vh] flex-col overflow-hidden rounded-3xl border border-white/10 bg-surface-900/50 md:col-span-8 md:min-h-0 md:rounded-none md:border-0 md:border-r md:border-white/5">
        <div className="pointer-events-none absolute inset-0 bg-mesh-gradient opacity-40" aria-hidden />
        <ChatPanel />
      </div>
      <div className="min-h-[320px] overflow-hidden rounded-3xl border border-white/10 bg-surface-900/40 md:col-span-4 md:min-h-0 md:rounded-none md:border-0">
        <PlaylistPanel />
      </div>
    </div>
  );
}
