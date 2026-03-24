import asyncio
import logging
from typing import AsyncGenerator, List, Optional

from models.schemas import ChatMessage, ContentItem, ContentType, LearningPathRequest
from services.article_service import article_service
from services.embedding_service import get_embedding_service
from services.learning_path_service import learning_path_service
from services.ollama_service import ollama_service
from services.playlist_service import playlist_service
from services.summarizer_service import summarizer_service
from services.vector_service import vector_service
from services.youtube_service import youtube_service

logger = logging.getLogger(__name__)


class CuratorService:
    def __init__(self) -> None:
        self.embedding = get_embedding_service()
        self._last_content_by_session: dict[str, ContentItem] = {}

    async def search_and_rank(
        self,
        query: str,
        session_id: str,
        content_types: List[ContentType],
        max_results: int = 10,
        mood: Optional[float] = None,
    ) -> List[ContentItem]:
        tasks = []
        if ContentType.VIDEO in content_types:
            tasks.append(youtube_service.search_videos(query, max_results))
        if ContentType.ARTICLE in content_types:
            tasks.append(article_service.search_articles(query, max_results))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        items: List[ContentItem] = []
        for r in results:
            if isinstance(r, Exception):
                logger.warning("Search failed: %s", r)
                continue
            if isinstance(r, list):
                items.extend(r)

        if not items:
            return []

        query_emb = self.embedding.embed_text(query)
        # Process and index found content
        for item in items:
            emb = self.embedding.embed_text(f"{item.title}. {item.description}")
            await vector_service.upsert_content(item, emb)

        # Vector search for best matches
        ranked = await vector_service.search_similar(query_emb, max_results * 2, {})
        ranked = ranked or items

        watch_history = set(await vector_service.get_watch_history(session_id))
        filtered = [i for i in ranked if i.id not in watch_history]

        if mood is not None:
            # Re-rank based on mood
            for i in filtered:
                i.relevance_score = i.relevance_score + (1.0 - abs(i.mood_score - mood))
            filtered = sorted(filtered, key=lambda i: i.relevance_score, reverse=True)

        return filtered[:max_results]

    async def process_chat_message(
        self, message: str, session_id: str, chat_history: List[ChatMessage]
    ) -> AsyncGenerator[dict, None]:
        intent_data = await ollama_service.analyze_intent(message)
        intent = intent_data.get("intent", "chat")
        topic = intent_data.get("topic", message)
        mood = intent_data.get("mood")

        profile = await vector_service.get_user_profile(session_id)
        watch_history = await vector_service.get_watch_history(session_id)

        system_prompt = (
            "You are a concise, opinionated personal content curator. "
            f"User interests: {(profile.interests if profile else [])}. "
            f"Watch history count: {len(watch_history)}. "
            f"Current mood setting: {profile.mood if profile else 0.5} (0=deep focus, 1=casual)."
        )

        if mood is not None:
            playlist = await playlist_service.update_mood(session_id, float(mood))
            yield {"type": "playlist", "playlist": playlist.model_dump(mode="json")}

        if intent == "learning_path":
            yield {"type": "text", "content": f"Building your learning path for '{topic}'...\n"}
            
            req = LearningPathRequest(
                topic=topic, 
                duration_days=int(intent_data.get("duration_days", 7))
            )
            path = await learning_path_service.generate_learning_path(req, session_id)
            
            # Show progress in chat
            for day in path.days[: min(3, len(path.days))]:
                yield {"type": "text", "content": f"Generated Day {day.day}: {day.title}\n"}
            
            # Add initial items to playlist
            if path.days:
                await playlist_service.add_to_playlist(session_id, path.days[0].content_items[:3])
            
            yield {"type": "learning_path", "path": path.model_dump(mode="json")}
            yield {"type": "done"}
            return

        if intent == "search":
            ct = [ContentType(x) for x in intent_data.get("content_types", ["VIDEO", "ARTICLE"])]
            yield {"type": "text", "content": f"Searching for {topic} recommendations...\n"}
            
            items = await self.search_and_rank(topic, session_id, ct, max_results=5, mood=mood)
            if items:
                self._last_content_by_session[session_id] = items[0]
                yield {"type": "content", "items": [i.model_dump(mode="json") for i in items]}
            
            async for token in ollama_service.chat_stream(
                [{"role": "user", "content": f"Quickly recommend these: {[i.title for i in items[:3]]}"}], 
                system_prompt
            ):
                yield {"type": "text", "content": token}
            yield {"type": "done"}
            return

        if intent == "summarize":
            item = self._last_content_by_session.get(session_id)
            if not item:
                # Try to find last mentioned content in history
                for msg in reversed(chat_history):
                    if "http" in msg.content:
                        # This is a bit weak but better than nothing
                        yield {"type": "text", "content": "Checking previous messages for content to summarize..."}
                        break
                else:
                    yield {"type": "text", "content": "Pick some content first, then I can summarize it for you."}
                    yield {"type": "done"}
                    return
            
            if item:
                from models.schemas import SummaryRequest
                yield {"type": "text", "content": f"Summarizing: {item.title}\n\n"}
                summary = await summarizer_service.summarize(SummaryRequest(content_item=item, summary_type="brief"))
                for token in summary.split():
                    yield {"type": "text", "content": token + " "}
            
            yield {"type": "done"}
            return

        if intent == "playlist":
            next_item = await playlist_service.get_next_item(session_id)
            text = f"Next up in your queue: {next_item.title}" if next_item else "Your queue is empty. Ask me for some recommendations!"
            yield {"type": "text", "content": text}
            yield {"type": "done"}
            return

        # Default Chat
        messages = [{"role": m.role, "content": m.content} for m in chat_history[-10:]] + [{"role": "user", "content": message}]
        async for token in ollama_service.chat_stream(messages, system_prompt):
            yield {"type": "text", "content": token}
        yield {"type": "done"}


curator_service = CuratorService()
