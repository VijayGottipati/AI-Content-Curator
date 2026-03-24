import { BookOpen } from "lucide-react";
import LearningPathView from "../components/learning-path/LearningPathView";
import { useAppStore } from "../store/useAppStore";

export default function LearningPathPage() {
  const { activeLearningPath } = useAppStore();

  if (!activeLearningPath) {
    return (
      <div className="mx-auto flex min-h-[calc(100vh-3.5rem)] max-w-lg flex-col items-center justify-center px-4 py-16 text-center animate-fade-in">
        <div className="mb-6 flex h-16 w-16 items-center justify-center rounded-2xl border border-white/10 bg-surface-850 text-violet-300">
          <BookOpen className="h-8 w-8" />
        </div>
        <h1 className="font-display text-2xl font-bold text-white">No active path</h1>
        <p className="mt-2 text-sm text-slate-400">
          Ask the assistant on Discover for something like:{" "}
          <span className="text-violet-300/90">&quot;30-day path on Python&quot;</span>
        </p>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-6 sm:px-6">
      <LearningPathView path={activeLearningPath} />
    </div>
  );
}
