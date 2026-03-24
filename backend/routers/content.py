from fastapi import APIRouter

from models.schemas import ContentItem, SearchRequest, SummaryRequest
from services.curator_service import curator_service
from services.summarizer_service import summarizer_service
from services.vector_service import vector_service

router = APIRouter()


@router.post("/content/search")
async def search_content(req: SearchRequest):
    return await curator_service.search_and_rank(req.query, "anonymous", req.content_types, req.max_results, req.mood_filter)


@router.post("/content/summarize")
async def summarize(req: SummaryRequest):
    return {"summary": await summarizer_service.summarize(req)}


@router.post("/content/questions")
async def questions(content_item: ContentItem):
    return {"questions": await summarizer_service.generate_discussion_questions(content_item)}


@router.post("/content/feedback")
async def feedback(payload: dict):
    session_id = payload.get("session_id", "anonymous")
    content_id = payload.get("content_id")
    liked = bool(payload.get("liked", False))
    profile = await vector_service.get_user_profile(session_id)
    if not profile:
        from models.schemas import UserProfile

        profile = UserProfile(session_id=session_id)
    if content_id:
        if liked and content_id not in profile.liked_ids:
            profile.liked_ids.append(content_id)
        if (not liked) and content_id not in profile.disliked_ids:
            profile.disliked_ids.append(content_id)
    await vector_service.upsert_user_profile(session_id, [0.0] * 384, profile)
    return {"ok": True}
