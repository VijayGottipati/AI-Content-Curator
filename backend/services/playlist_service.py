from datetime import datetime
from typing import List, Optional
from uuid import uuid4

from models.schemas import ContentItem, Playlist
from services.vector_service import vector_service


class PlaylistService:
    async def get_or_create_playlist(self, session_id: str) -> Playlist:
        doc = await vector_service.get_document(f"playlist-{session_id}")
        if doc:
            return Playlist.model_validate(doc)
        now = datetime.utcnow()
        playlist = Playlist(id=str(uuid4()), name="Up Next", items=[], mood=0.5, created_at=now, updated_at=now)
        await vector_service.upsert_document(f"playlist-{session_id}", playlist.model_dump(mode="json"))
        return playlist

    async def add_to_playlist(self, session_id: str, items: List[ContentItem]) -> Playlist:
        playlist = await self.get_or_create_playlist(session_id)
        seen = {i.url for i in playlist.items}
        for i in items:
            if i.url not in seen:
                playlist.items.append(i)
        playlist.updated_at = datetime.utcnow()
        await vector_service.upsert_document(f"playlist-{session_id}", playlist.model_dump(mode="json"))
        return playlist

    async def update_mood(self, session_id: str, mood: float) -> Playlist:
        playlist = await self.get_or_create_playlist(session_id)
        playlist.mood = min(1.0, max(0.0, mood))
        playlist.items = sorted(
            [i for i in playlist.items if abs(i.mood_score - playlist.mood) <= 0.4],
            key=lambda i: abs(i.mood_score - playlist.mood),
        )
        playlist.updated_at = datetime.utcnow()
        await vector_service.upsert_document(f"playlist-{session_id}", playlist.model_dump(mode="json"))
        return playlist

    async def mark_item_done(self, session_id: str, content_id: str) -> Playlist:
        playlist = await self.get_or_create_playlist(session_id)
        playlist.items = [i for i in playlist.items if i.id != content_id]
        playlist.updated_at = datetime.utcnow()
        await vector_service.mark_watched(session_id, content_id)
        await vector_service.upsert_document(f"playlist-{session_id}", playlist.model_dump(mode="json"))
        return playlist

    async def get_next_item(self, session_id: str) -> Optional[ContentItem]:
        playlist = await self.get_or_create_playlist(session_id)
        return playlist.items[0] if playlist.items else None


playlist_service = PlaylistService()
