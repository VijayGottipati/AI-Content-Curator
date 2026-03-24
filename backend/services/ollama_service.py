import json
import logging
import re
from typing import AsyncGenerator, List

import ollama

from config import get_settings


def _extract_json(text: str) -> dict:
    try:
        return json.loads(text)
    except Exception:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except Exception:
            return {}
    return {}


logger = logging.getLogger(__name__)


class OllamaService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = ollama.AsyncClient(host=self.settings.OLLAMA_HOST)

    async def ensure_model(self) -> None:
        try:
            models = await self.client.list()
            names = {m["model"] for m in models.get("models", [])}
            if self.settings.OLLAMA_MODEL not in names:
                await self.client.pull(self.settings.OLLAMA_MODEL)
        except Exception:
            pass

    async def chat_stream(self, messages: List[dict], system_prompt: str, max_tokens: int = 500) -> AsyncGenerator[str, None]:
        try:
            payload = [{"role": "system", "content": system_prompt}] + messages
            stream = await self.client.chat(
                model=self.settings.OLLAMA_MODEL,
                messages=payload,
                stream=True,
                options={"num_predict": max_tokens},
            )
            token_count = 0
            async for chunk in stream:
                token = chunk.get("message", {}).get("content", "")
                if token:
                    token_count += 1
                    yield token
                    if token_count >= max_tokens:
                        break
        except Exception as exc:
            logger.exception("Ollama chat_stream error: %s", exc)
            yield "I hit a local model error. Please retry."

    async def generate(self, prompt: str, system_prompt: str = "") -> str:
        try:
            msgs = []
            if system_prompt:
                msgs.append({"role": "system", "content": system_prompt})
            msgs.append({"role": "user", "content": prompt})
            resp = await self.client.chat(model=self.settings.OLLAMA_MODEL, messages=msgs)
            return resp.get("message", {}).get("content", "")
        except Exception as exc:
            logger.exception("Ollama generate error: %s", exc)
            return ""

    async def analyze_intent(self, user_message: str) -> dict:
        msg_lower = user_message.lower().strip()

        # Keyword-based pre-classification for reliability with small local models
        search_keywords = ["recommend", "find", "search", "show me", "suggest", "videos on", "articles about", "content about", "look up"]
        path_keywords = ["learning path", "day path", "roadmap", "-day", "study plan", "curriculum", "build a path", "build a 30", "build a 7"]
        summarize_keywords = ["summarize", "summary", "tldr", "explain this", "break down"]
        playlist_keywords = ["playlist", "queue", "what's next", "up next"]

        # Pre-classify by keywords
        pre_intent = None
        if any(kw in msg_lower for kw in path_keywords):
            pre_intent = "learning_path"
        elif any(kw in msg_lower for kw in search_keywords):
            pre_intent = "search"
        elif any(kw in msg_lower for kw in summarize_keywords):
            pre_intent = "summarize"
        elif any(kw in msg_lower for kw in playlist_keywords):
            pre_intent = "playlist"

        prompt = f"""
Return valid JSON only.
Message: {user_message}
Schema:
{{
  "intent": "search|learning_path|summarize|playlist|chat",
  "topic": "string",
  "duration_days": 7,
  "mood": 0.5,
  "content_types": ["VIDEO","ARTICLE"]
}}
"""
        raw = await self.generate(prompt, "You are a strict JSON parser.")
        data = _extract_json(raw)

        # Use keyword pre-classification as fallback if LLM returns 'chat' or empty
        llm_intent = data.get("intent", "chat")
        final_intent = llm_intent if llm_intent != "chat" else (pre_intent or "chat")

        # Extract duration_days from message if it looks like "30-day" or "7-day"
        import re as _re
        duration_match = _re.search(r"(\d+)[- ]day", msg_lower)
        duration = int(duration_match.group(1)) if duration_match else int(data.get("duration_days", 7))

        return {
            "intent": final_intent,
            "topic": data.get("topic", user_message),
            "duration_days": duration,
            "mood": float(data["mood"]) if "mood" in data and data["mood"] is not None else None,
            "content_types": data.get("content_types", ["VIDEO", "ARTICLE"]),
        }


    async def generate_learning_path_structure(
        self, topic: str, duration_days: int, skill_level: str, daily_minutes: int
    ) -> dict:
        prompt = f"""
Return valid JSON only.
Create a {duration_days}-day learning path.
Topic: {topic}
Skill: {skill_level}
Daily minutes: {daily_minutes}
Output format:
{{
  "days": [
    {{"day": 1, "title": "...", "objectives": ["..."], "topics": ["..."]}}
  ]
}}
"""
        raw = await self.generate(prompt, "You output strict valid JSON only.")
        data = _extract_json(raw)
        return data if "days" in data else {"days": []}

    async def summarize_content(self, title: str, transcript: str, summary_type: str) -> str:
        style = {
            "brief": "3 bullet points.",
            "detailed": "5 clear paragraphs.",
            "discussion": "5 Socratic discussion questions.",
        }.get(summary_type, "3 bullet points.")
        prompt = f"Title: {title}\n\nContent:\n{transcript}\n\nGenerate: {style}"
        return await self.generate(prompt, "Be concise, accurate, and practical.")

    async def generate_search_queries(self, topic: str, day_objectives: List[str]) -> List[str]:
        prompt = f"Return JSON {{\"queries\": [..]}} with 3-5 targeted search queries for {topic}. Objectives: {day_objectives}"
        raw = await self.generate(prompt, "JSON only.")
        data = _extract_json(raw)
        queries = data.get("queries", [])
        if not queries:
            return [f"{topic} tutorial", f"{topic} explained", f"{topic} hands-on"]
        return [str(q) for q in queries[:5]]


ollama_service = OllamaService()
