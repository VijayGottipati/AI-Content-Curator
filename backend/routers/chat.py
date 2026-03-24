import json
from typing import Dict, List
from uuid import UUID

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from models.schemas import ChatMessage, ChatRequest
from services.curator_service import curator_service

router = APIRouter()
CHAT_HISTORY: Dict[str, List[ChatMessage]] = {}


@router.post("/chat")
async def chat(req: ChatRequest):
    try:
        UUID(req.session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    history = CHAT_HISTORY.setdefault(req.session_id, [])
    history.append(ChatMessage(role="user", content=req.message))

    async def event_stream():
        async for chunk in curator_service.process_chat_message(req.message, req.session_id, history):
            yield f"data: {json.dumps(chunk, default=str)}\n\n"
        history.append(ChatMessage(role="assistant", content="Response generated"))

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.get("/chat/history/{session_id}")
async def get_history(session_id: str):
    try:
        UUID(session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    return CHAT_HISTORY.get(session_id, [])


@router.delete("/chat/history/{session_id}")
async def clear_history(session_id: str):
    try:
        UUID(session_id)
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Invalid session_id UUID") from exc
    if session_id not in CHAT_HISTORY:
        raise HTTPException(status_code=404, detail="Session not found")
    CHAT_HISTORY.pop(session_id, None)
    return {"ok": True}
