from fastapi import APIRouter

from models.schemas import UserProfile
from services.vector_service import vector_service

router = APIRouter()


@router.get("/profile/{session_id}")
async def get_profile(session_id: str):
    return await vector_service.get_user_profile(session_id) or UserProfile(session_id=session_id)


@router.patch("/profile/{session_id}")
async def update_profile(session_id: str, payload: dict):
    profile = await vector_service.get_user_profile(session_id) or UserProfile(session_id=session_id)
    for key in ["interests", "preferred_duration", "mood"]:
        if key in payload:
            setattr(profile, key, payload[key])
    await vector_service.upsert_user_profile(session_id, [0.0] * 384, profile)
    return profile


@router.post("/profile/{session_id}/interests")
async def add_interests(session_id: str, payload: dict):
    profile = await vector_service.get_user_profile(session_id) or UserProfile(session_id=session_id)
    for interest in payload.get("interests", []):
        if interest not in profile.interests:
            profile.interests.append(interest)
    await vector_service.upsert_user_profile(session_id, [0.0] * 384, profile)
    return profile
