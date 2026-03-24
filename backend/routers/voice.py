from fastapi import APIRouter, File, UploadFile
from fastapi.responses import Response

from services.voice_service import voice_service

router = APIRouter()


@router.post("/voice/transcribe")
async def transcribe(file: UploadFile = File(...)):
    data = await file.read()
    ext = (file.filename or "audio.webm").split(".")[-1]
    text = await voice_service.transcribe_audio(data, format=ext)
    return {"text": text}


@router.post("/voice/speak")
async def speak(payload: dict):
    audio = await voice_service.text_to_speech(payload.get("text", ""))
    if not audio:
        return {"audio": None, "message": "ElevenLabs disabled"}
    return Response(content=audio, media_type="audio/mpeg")
