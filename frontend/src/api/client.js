import axios from "axios";

export const api = axios.create({
  baseURL: "http://localhost:8001/api",
});

api.interceptors.response.use(
  (r) => r,
  (e) => {
    console.error("API error", e?.response?.data || e.message);
    return Promise.reject(e);
  }
);

export async function streamChat(message, sessionId, onChunk, signal) {
  const resp = await fetch("http://localhost:8001/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, session_id: sessionId, include_content: true }),
    signal,
  });
  if (!resp.ok || !resp.body) throw new Error("Chat stream failed");
  const reader = resp.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const parts = buffer.split("\n\n");
    buffer = parts.pop() || "";
    for (const part of parts) {
      if (!part.startsWith("data: ")) continue;
      try {
        onChunk(JSON.parse(part.slice(6)));
      } catch {
        // ignore malformed chunk
      }
    }
  }
}
