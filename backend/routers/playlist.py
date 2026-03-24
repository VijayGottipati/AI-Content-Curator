from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from models.schemas import ContentItem, Playlist
from services.playlist_service import playlist_service

router = APIRouter(prefix="/playlist", tags=["playlist"])


class AddItemsRequest(BaseModel):
    items: List[ContentItem]


class MoodUpdate(BaseModel):
    mood: float


@router.get("/{session_id}", response_model=Playlist)
async def get_playlist(session_id: str) -> Playlist:
    try:
        UUID(session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    return await playlist_service.get_or_create_playlist(session_id)


@router.post("/{session_id}/add", response_model=Playlist)
async def add_to_playlist(session_id: str, req: AddItemsRequest) -> Playlist:
    try:
        UUID(session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    return await playlist_service.add_to_playlist(session_id, req.items)


@router.patch("/{session_id}/mood", response_model=Playlist)
async def update_mood(session_id: str, req: MoodUpdate) -> Playlist:
    try:
        UUID(session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    return await playlist_service.update_mood(session_id, req.mood)


@router.delete("/{session_id}/item/{item_id}", response_model=Playlist)
async def remove_item(session_id: str, item_id: str) -> Playlist:
    try:
        UUID(session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    playlist = await playlist_service.get_or_create_playlist(session_id)
    playlist.items = [i for i in playlist.items if i.id != item_id]
    return playlist


@router.post("/{session_id}/complete/{item_id}", response_model=Playlist)
async def mark_done(session_id: str, item_id: str) -> Playlist:
    try:
        UUID(session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    return await playlist_service.mark_item_done(session_id, item_id)
