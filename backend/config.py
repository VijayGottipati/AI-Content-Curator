from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Load env from backend/.env first, then repo root ../.env (docker-compose puts keys there).
_BACKEND_DIR = Path(__file__).resolve().parent
_ENV_FILES = (
    _BACKEND_DIR / ".env",
    _BACKEND_DIR.parent / ".env",
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=[p for p in _ENV_FILES if p.exists()],
        env_file_encoding="utf-8",
    )

    YOUTUBE_API_KEY: str = ""
    NEWS_API_KEY: str = ""
    ELEVENLABS_API_KEY: str = ""

    QDRANT_HOST: str = "localhost"
    QDRANT_PORT: int = 6333
    QDRANT_COLLECTION_NAME: str = "content_curator"

    OLLAMA_HOST: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "phi3.5"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"

    MAX_SEARCH_RESULTS: int = 10
    CORS_ORIGINS: List[str] = Field(default_factory=lambda: ["http://localhost:5173"])


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
