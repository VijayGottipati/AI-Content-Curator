import { create } from "zustand";

function makeSessionId() {
  const existing = localStorage.getItem("sessionId");
  if (existing) return existing;
  const id = crypto.randomUUID();
  localStorage.setItem("sessionId", id);
  return id;
}

export const useAppStore = create((set) => ({
  sessionId: makeSessionId(),
  chatHistory: [],
  currentPlaylist: null,
  activeLearningPath: null,
  userMood: 0.5,
  userProfile: null,
  isLoading: false,
  setSession: (sessionId) => {
    localStorage.setItem("sessionId", sessionId);
    set({ sessionId });
  },
  addMessage: (msg) => set((s) => ({ chatHistory: [...s.chatHistory, msg] })),
  updatePlaylist: (playlist) => set({ currentPlaylist: playlist }),
  setMood: (mood) => set({ userMood: mood }),
  setProfile: (profile) => set({ userProfile: profile }),
  setLearningPath: (path) => set({ activeLearningPath: path }),
}));
