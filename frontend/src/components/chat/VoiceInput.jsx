import { Mic } from "lucide-react";
import { useVoice } from "../../hooks/useVoice";

export default function VoiceInput({ onTranscript }) {
  const { isRecording, startRecording, stopRecording, isSupported } = useVoice();
  if (!isSupported) return null;
  return (
    <button
      type="button"
      title={isRecording ? "Stop recording" : "Voice input"}
      className={`flex h-12 w-12 items-center justify-center rounded-xl border transition ${
        isRecording
          ? "border-red-400/50 bg-red-500/20 text-red-200 shadow-[0_0_20px_-4px_rgba(239,68,68,0.5)]"
          : "border-white/10 bg-surface-800 text-slate-300 hover:border-violet-500/30 hover:bg-violet-500/10 hover:text-white"
      }`}
      onClick={async () => {
        if (!isRecording) return startRecording();
        const text = await stopRecording();
        onTranscript?.(text);
      }}
    >
      <Mic className={`h-5 w-5 ${isRecording ? "animate-pulse" : ""}`} strokeWidth={2} />
    </button>
  );
}
