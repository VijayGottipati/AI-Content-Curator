import json

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from models.schemas import LearningPathRequest
from services.learning_path_service import learning_path_service
from services.vector_service import vector_service

router = APIRouter()


@router.post("/learning-path/generate")
async def generate(payload: dict):
    req = LearningPathRequest.model_validate(payload)
    session_id = payload.get("session_id", "anonymous")

    async def stream():
        yield f"data: {json.dumps({'type': 'text', 'content': 'Building your path...'})}\n\n"
        path = await learning_path_service.generate_learning_path(req, session_id)
        for day in path.days[: min(10, len(path.days))]:
            yield f"data: {json.dumps({'type': 'progress', 'day': day.day, 'title': day.title})}\n\n"
        yield f"data: {json.dumps({'type': 'learning_path', 'path': path.model_dump(mode='json')}, default=str)}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return StreamingResponse(stream(), media_type="text/event-stream")


@router.get("/learning-path/{path_id}")
async def get_path(path_id: str):
    data = await vector_service.get_document(f"learning-path-{path_id}")
    if not data:
        raise HTTPException(status_code=404, detail="Not found")
    return data


@router.get("/learning-path/{path_id}/day/{day}")
async def get_day(path_id: str, day: int):
    return await learning_path_service.get_day_content(path_id, day)


@router.post("/learning-path/{path_id}/advance")
async def advance(path_id: str, payload: dict):
    return await learning_path_service.advance_progress(path_id, payload.get("session_id", "anonymous"))
