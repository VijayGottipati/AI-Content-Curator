import { useRef, useState } from "react";

export function useVoice() {
  const [isRecording, setIsRecording] = useState(false);
  const chunksRef = useRef([]);
  const recorderRef = useRef(null);
  const streamRef = useRef(null);
  const isSupported = typeof window !== "undefined" && !!window.MediaRecorder;

  const startRecording = async () => {
    if (!isSupported) return;
    streamRef.current = await navigator.mediaDevices.getUserMedia({ audio: true });
    recorderRef.current = new MediaRecorder(streamRef.current);
    chunksRef.current = [];
    recorderRef.current.ondataavailable = (e) => chunksRef.current.push(e.data);
    recorderRef.current.start();
    setIsRecording(true);
  };

  const stopRecording = async () => {
    if (!recorderRef.current) return "";
    return await new Promise((resolve) => {
      recorderRef.current.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: "audio/webm" });
        const fd = new FormData();
        fd.append("file", blob, "voice.webm");
        const res = await fetch("http://localhost:8000/api/voice/transcribe", { method: "POST", body: fd });
        const data = await res.json();
        streamRef.current?.getTracks()?.forEach((t) => t.stop());
        setIsRecording(false);
        resolve(data.text || "");
      };
      recorderRef.current.stop();
    });
  };

  const speak = async (text) => {
    const res = await fetch("http://localhost:8000/api/voice/speak", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    if (!res.ok || !res.headers.get("content-type")?.includes("audio")) return;
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    new Audio(url).play();
  };

  return { isRecording, startRecording, stopRecording, speak, isSupported };
}
