from functools import lru_cache
from typing import List

from sentence_transformers import SentenceTransformer

from config import get_settings


class EmbeddingService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self._model: SentenceTransformer | None = None

    def initialize(self) -> None:
        if self._model is None:
            self._model = SentenceTransformer(self.settings.EMBEDDING_MODEL)

    def embed_text(self, text: str) -> List[float]:
        self.initialize()
        assert self._model is not None
        emb = self._model.encode(text or "", normalize_embeddings=True)
        return emb.tolist()

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        self.initialize()
        assert self._model is not None
        arr = self._model.encode(texts, normalize_embeddings=True)
        return [row.tolist() for row in arr]


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()
