import { X } from "lucide-react";

export default function SummaryModal({ summary, onClose }) {
  if (!summary) return null;
  return (
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center p-4 animate-fade-in"
      role="dialog"
      aria-modal="true"
      aria-labelledby="summary-title"
    >
      <button
        type="button"
        className="absolute inset-0 bg-surface-950/80 backdrop-blur-sm"
        onClick={onClose}
        aria-label="Close"
      />
      <div className="relative z-10 w-full max-w-lg rounded-2xl border border-white/10 bg-surface-900 p-6 shadow-glow">
        <div className="flex items-start justify-between gap-4">
          <h2 id="summary-title" className="font-display text-lg font-semibold text-white">
            Summary
          </h2>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1 text-slate-400 transition hover:bg-white/10 hover:text-white"
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        <div className="mt-4 max-h-[60vh] overflow-y-auto rounded-xl border border-white/5 bg-surface-950/50 p-4">
          <pre className="whitespace-pre-wrap font-sans text-sm leading-relaxed text-slate-300">
            {summary}
          </pre>
        </div>
        <button type="button" className="btn-primary mt-4 w-full" onClick={onClose}>
          Done
        </button>
      </div>
    </div>
  );
}
