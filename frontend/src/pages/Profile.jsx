import { useEffect, useState } from "react";
import { Fingerprint, Save, Sparkles } from "lucide-react";
import { api } from "../api/client";
import { useAppStore } from "../store/useAppStore";

export default function ProfilePage() {
  const { sessionId, userProfile, setProfile } = useAppStore();
  const [interests, setInterests] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    api.get(`/profile/${sessionId}`).then((r) => setProfile(r.data));
  }, [sessionId, setProfile]);

  return (
    <div className="mx-auto max-w-xl px-4 py-8 sm:px-6 animate-fade-in">
      <div className="mb-8 text-center sm:text-left">
        <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-violet-500 to-fuchsia-600 shadow-glow sm:mx-0">
          <Sparkles className="h-7 w-7 text-white" />
        </div>
        <h1 className="font-display text-2xl font-bold text-white">Your profile</h1>
        <p className="mt-1 text-sm text-slate-400">Interests shape what the assistant recommends.</p>
      </div>

      <div className="rounded-2xl border border-white/5 glass-panel p-6 shadow-card">
        <div className="mb-6 flex items-start gap-3 rounded-xl border border-white/5 bg-surface-900/80 p-4">
          <Fingerprint className="h-5 w-5 shrink-0 text-cyan-400/80" />
          <div className="min-w-0">
            <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Session</p>
            <p className="mt-1 break-all font-mono text-xs text-slate-400">{sessionId}</p>
          </div>
        </div>

        <label className="block text-sm font-medium text-slate-300">Interests</label>
        <p className="mt-0.5 text-xs text-slate-500">Comma-separated topics (e.g. Rust, UX, climate)</p>
        <input
          className="input-field mt-2"
          placeholder="machine learning, cooking, history…"
          value={interests}
          onChange={(e) => setInterests(e.target.value)}
        />
        <button
          type="button"
          className="btn-primary mt-4 w-full"
          disabled={saving || !interests.trim()}
          onClick={async () => {
            setSaving(true);
            try {
              const list = interests.split(",").map((x) => x.trim()).filter(Boolean);
              const { data } = await api.post(`/profile/${sessionId}/interests`, { interests: list });
              setProfile(data);
              setInterests("");
            } finally {
              setSaving(false);
            }
          }}
        >
          <Save className="h-4 w-4" />
          {saving ? "Saving…" : "Save interests"}
        </button>
      </div>

      {userProfile && (
        <div className="mt-6 rounded-2xl border border-white/5 bg-surface-900/40 p-4">
          <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-500">Raw profile</p>
          <pre className="max-h-64 overflow-auto rounded-lg bg-surface-950 p-3 text-[11px] leading-relaxed text-slate-400">
            {JSON.stringify(userProfile, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
