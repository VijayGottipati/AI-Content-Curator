import { useCallback } from "react";
import { api } from "../api/client";
import { useAppStore } from "../store/useAppStore";

export function usePlaylist() {
  const { sessionId, currentPlaylist, updatePlaylist } = useAppStore();

  const refresh = useCallback(async () => {
    const { data } = await api.get(`/playlist/${sessionId}`);
    updatePlaylist(data);
    return data;
  }, [sessionId, updatePlaylist]);

  const setMood = useCallback(
    async (mood) => {
      const { data } = await api.patch(`/playlist/${sessionId}/mood`, { mood });
      updatePlaylist(data);
    },
    [sessionId, updatePlaylist]
  );

  const addItems = useCallback(
    async (items) => {
      const { data } = await api.post(`/playlist/${sessionId}/add`, { items });
      updatePlaylist(data);
    },
    [sessionId, updatePlaylist]
  );

  return { playlist: currentPlaylist, refresh, setMood, addItems };
}
