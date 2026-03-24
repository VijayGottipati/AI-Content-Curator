import { create } from "zustand";

export const usePlaylistStore = create((set) => ({
  items: [],
  setItems: (items) => set({ items }),
  removeItem: (id) => set((s) => ({ items: s.items.filter((x) => x.id !== id) })),
}));
