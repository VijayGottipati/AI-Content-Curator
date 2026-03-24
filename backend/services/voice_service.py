import tempfile
from functools import lru_cache
from typing import Optional

from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs
from faster_whisper import WhisperModel

from config import get_settings


@lru_cache(maxsize=1)
def get_whisper_model() -> WhisperModel:
    return WhisperModel("base")


class VoiceService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def transcribe_audio(self, audio_bytes: bytes, format: str = "webm") -> str:
        with tempfile.NamedTemporaryFile(suffix=f".{format}", delete=True) as f:
            f.write(audio_bytes)
            f.flush()
            model = get_whisper_model()
            segments, _ = model.transcribe(f.name)
            return " ".join([s.text for s in segments]).strip()

    async def text_to_speech(self, text: str) -> Optional[bytes]:
        if not self.settings.ELEVENLABS_API_KEY:
            return None
        client = ElevenLabs(api_key=self.settings.ELEVENLABS_API_KEY)
        audio = client.text_to_speech.convert(
            voice_id="21m00Tcm4TlvDq8ikWAM",
            text=text[:500],
            model_id="eleven_multilingual_v2",
            voice_settings=VoiceSettings(stability=0.4, similarity_boost=0.8),
        )
        return b"".join(audio)


voice_service = VoiceService()
