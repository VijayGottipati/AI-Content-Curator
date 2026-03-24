import { useEffect, useRef, useState } from "react";
import { Loader2, Send, Sparkles, Square } from "lucide-react";
import { useChat } from "../../hooks/useChat";
import { useAppStore } from "../../store/useAppStore";
import ContentGrid from "../content/ContentGrid";
import LearningPathView from "../learning-path/LearningPathView";
import MessageBubble from "./MessageBubble";
import VoiceInput from "./VoiceInput";

export default function ChatPanel() {
  const { messages, sendMessage, isStreaming, contentResults, stopGeneration } = useChat();
  const { activeLearningPath } = useAppStore();
  const [text, setText] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, contentResults, isStreaming]);

  if (activeLearningPath) return <LearningPathView path={activeLearningPath} />;

  const empty = messages.length === 0;

  return (
    <div className="relative flex h-full min-h-0 flex-col">
      <div className="shrink-0 border-b border-white/5 px-6 py-6 sm:px-8">
        <div className="flex items-center gap-2.5 text-violet-400">
          <Sparkles className="h-5 w-5 animate-pulse" />
          <span className="text-[10px] font-black uppercase tracking-[0.2em]">Neural Engine Active</span>
        </div>
        <h1 className="font-display mt-2 text-3xl font-black tracking-tight text-white sm:text-4xl">
          Elevate your <span className="bg-gradient-to-r from-violet-400 to-fuchsia-400 bg-clip-text text-transparent">knowledge.</span>
        </h1>
        <p className="mt-2 max-w-xl text-sm leading-relaxed text-slate-400">
          Curated paths, deep summaries, and personal recommendations powered by AI.
        </p>
      </div>

      <div className="relative min-h-0 flex-1 overflow-y-auto px-6 py-6 sm:px-8">
        {empty && (
          <div className="animate-fade-in-up mb-8 rounded-[2rem] border border-white/[0.05] bg-white/[0.01] p-8 text-center backdrop-blur-sm sm:p-10">
            <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-surface-800 shadow-inner mb-4">
              <Sparkles className="h-8 w-8 text-violet-500/50" />
            </div>
            <p className="font-display text-lg font-bold text-slate-200">Start a conversation</p>
            <p className="mt-1 text-sm text-slate-500">Pick a prompt below or type your own learning goal.</p>
            <div className="mt-8 flex flex-wrap justify-center gap-3">
              {[
                "Recommend videos on machine learning",
                "Build a 30-day path on AI agents",
                "Something light for the evening",
              ].map((s) => (
                <button
                  key={s}
                  type="button"
                  onClick={() => {
                    setText(s);
                    sendMessage(s);
                    setText("");
                  }}
                  className="group relative rounded-2xl border border-white/10 bg-surface-800/50 px-5 py-3 text-left text-xs font-semibold text-slate-300 transition-all hover:border-violet-500/50 hover:bg-violet-500/5 hover:text-white hover:shadow-glow-sm"
                >
                  <div className="absolute inset-x-0 -bottom-px h-px bg-gradient-to-r from-transparent via-violet-500/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />
                  {s}
                </button>
              ))}
            </div>
          </div>
        )}
        <div className="space-y-4 pb-8">
          {messages.map((m, i) => (
            <MessageBubble key={i} role={m.role} content={m.content} />
          ))}
        </div>
        {contentResults?.length > 0 && (
          <div className="animate-fade-in-up pt-4">
            <div className="mb-6 flex items-center gap-4">
              <div className="h-px flex-1 bg-gradient-to-r from-transparent to-white/10" />
              <p className="shrink-0 text-[10px] font-black uppercase tracking-[0.25em] text-slate-500">
                Curated Results
              </p>
              <div className="h-px flex-1 bg-gradient-to-l from-transparent to-white/10" />
            </div>
            <ContentGrid items={contentResults} />
          </div>
        )}
        <div ref={bottomRef} className="h-4" />
      </div>

      <div className="shrink-0 border-t border-white/5 bg-surface-950/40 p-6 backdrop-blur-3xl sm:px-8">
        <div className="mx-auto max-w-4xl flex flex-col gap-4 sm:flex-row sm:items-end">
          <div className="relative flex-1 group">
            <div className="absolute -inset-0.5 rounded-2xl bg-gradient-to-r from-violet-500/20 to-fuchsia-500/20 opacity-0 blur group-focus-within:opacity-100 transition-opacity duration-500" />
            <textarea
              className="input-field min-h-[64px] relative resize-none py-4 pr-6 leading-relaxed transition-all placeholder:text-slate-600 focus:placeholder:text-slate-400"
              rows={2}
              placeholder="Type your learning request here..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  if (text.trim()) {
                    sendMessage(text);
                    setText("");
                  }
                }
              }}
            />
            {isStreaming && (
              <div className="absolute right-4 top-4 flex items-center gap-2 text-[10px] font-black uppercase tracking-widest text-violet-400 animate-pulse">
                <Loader2 className="h-3 w-3 animate-spin" />
                Thinking
              </div>
            )}
          </div>
          <div className="flex shrink-0 items-center gap-3 sm:pb-1">
            <VoiceInput onTranscript={(t) => { setText(t); sendMessage(t); }} />
            {isStreaming ? (
              <button
                type="button"
                onClick={stopGeneration}
                className="flex min-w-[110px] items-center justify-center gap-2 rounded-2xl bg-rose-600/90 px-5 py-3 text-sm font-bold text-white shadow-lg transition-all hover:bg-rose-500 active:scale-95"
              >
                <Square className="h-4 w-4 fill-current" />
                <span>Stop</span>
              </button>
            ) : (
              <button
                type="button"
                onClick={() => {
                  sendMessage(text);
                  setText("");
                }}
                disabled={!text.trim()}
                className="btn-primary min-w-[110px] py-3 text-sm"
              >
                <span>Send</span>
                <Send className="h-4 w-4" />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
