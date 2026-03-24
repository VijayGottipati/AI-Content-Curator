import { useCallback, useRef, useState } from "react";
import { streamChat } from "../api/client";
import { useAppStore } from "../store/useAppStore";

export function useChat() {
  const { sessionId, chatHistory, addMessage, updatePlaylist, setLearningPath, setMood } = useAppStore();
  const [isStreaming, setIsStreaming] = useState(false);
  const [contentResults, setContentResults] = useState([]);
  const abortRef = useRef(null);

  const stopGeneration = useCallback(() => {
    if (abortRef.current) {
      abortRef.current.abort();
      abortRef.current = null;
    }
    setIsStreaming(false);
  }, []);

  const sendMessage = useCallback(async (text) => {
    if (!text?.trim() || isStreaming) return;
    addMessage({ role: "user", content: text });
    let assistant = { role: "assistant", content: "" };
    addMessage(assistant);
    setIsStreaming(true);
    setContentResults([]);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      await streamChat(text, sessionId, (chunk) => {
        if (controller.signal.aborted) return;
        if (chunk.type === "text") {
          assistant = { ...assistant, content: assistant.content + chunk.content };
          const msgs = [...useAppStore.getState().chatHistory];
          msgs[msgs.length - 1] = assistant;
          useAppStore.setState({ chatHistory: msgs });
        } else if (chunk.type === "content") {
          setContentResults(chunk.items || []);
        } else if (chunk.type === "learning_path") {
          setLearningPath(chunk.path);
        } else if (chunk.type === "playlist") {
          updatePlaylist(chunk.playlist);
          if (chunk.playlist?.mood !== undefined) setMood(chunk.playlist.mood);
        }
      }, controller.signal);
    } catch (err) {
      if (err.name !== "AbortError") console.error("Chat error:", err);
    } finally {
      abortRef.current = null;
      setIsStreaming(false);
    }
  }, [isStreaming, sessionId, addMessage, updatePlaylist, setLearningPath, setMood]);

  return { messages: chatHistory, sendMessage, isStreaming, contentResults, stopGeneration };
}
