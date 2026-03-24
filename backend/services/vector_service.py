import json
import logging
import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import Distance, FieldCondition, Filter, MatchValue, PointStruct, VectorParams

from config import get_settings
from models.schemas import ContentItem, UserProfile

logger = logging.getLogger(__name__)


class VectorService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.client = AsyncQdrantClient(host=self.settings.QDRANT_HOST, port=self.settings.QDRANT_PORT)
        self.namespace = uuid.UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8") # DNS namespace for uuid5

    def _get_point_id(self, key: str) -> str:
        return str(uuid.uuid5(self.namespace, key))

    async def initialize(self) -> None:
        try:
            collections = await self.client.get_collections()
            names = {c.name for c in collections.collections}
            if self.settings.QDRANT_COLLECTION_NAME not in names:
                await self.client.create_collection(
                    collection_name=self.settings.QDRANT_COLLECTION_NAME,
                    vectors_config=VectorParams(size=384, distance=Distance.COSINE),
                )
        except Exception as exc:
            logger.exception("Qdrant init failed: %s", exc)

    async def upsert_content(self, item: ContentItem, embedding: List[float]) -> None:
        payload = item.model_dump(mode="json")
        payload["entity_type"] = "content"
        try:
            point_id = self._get_point_id(f"content-{item.id}")
            await self.client.upsert(
                collection_name=self.settings.QDRANT_COLLECTION_NAME,
                points=[PointStruct(id=point_id, vector=embedding, payload=payload)],
            )
        except Exception as exc:
            logger.warning("Qdrant upsert_content failed: %s", exc)

    async def search_similar(self, query_embedding: List[float], limit: int, filters: dict) -> List[ContentItem]:
        try:
            must = [FieldCondition(key="entity_type", match=MatchValue(value="content"))]
            for key, value in (filters or {}).items():
                must.append(FieldCondition(key=key, match=MatchValue(value=value)))
            search_filter = Filter(must=must)
            points = await self.client.search(
                collection_name=self.settings.QDRANT_COLLECTION_NAME,
                query_vector=query_embedding,
                limit=limit,
                query_filter=search_filter,
            )
            items = []
            for p in points:
                payload = dict(p.payload or {})
                payload.pop("entity_type", None)
                payload["relevance_score"] = float(p.score)
                items.append(ContentItem.model_validate(payload))
            return items
        except Exception as exc:
            logger.warning("Qdrant search failed: %s", exc)
            return []

    async def upsert_user_profile(self, session_id: str, interest_embedding: List[float], profile: UserProfile) -> None:
        payload = profile.model_dump(mode="json")
        payload["entity_type"] = "profile"
        payload["user_session"] = session_id
        try:
            point_id = self._get_point_id(f"profile-{session_id}")
            await self.client.upsert(
                collection_name=self.settings.QDRANT_COLLECTION_NAME,
                points=[PointStruct(id=point_id, vector=interest_embedding, payload=payload)],
            )
        except Exception as exc:
            logger.warning("Qdrant upsert profile failed: %s", exc)

    async def get_user_profile(self, session_id: str) -> Optional[UserProfile]:
        try:
            point_id = self._get_point_id(f"profile-{session_id}")
            points = await self.client.retrieve(
                collection_name=self.settings.QDRANT_COLLECTION_NAME,
                ids=[point_id],
                with_payload=True,
            )
            if not points:
                return None
            payload = dict(points[0].payload or {})
            payload.pop("entity_type", None)
            payload.pop("user_session", None)
            return UserProfile.model_validate(payload)
        except Exception:
            return None

    async def mark_watched(self, session_id: str, content_id: str) -> None:
        profile = await self.get_user_profile(session_id) or UserProfile(session_id=session_id)
        if content_id not in profile.watched_ids:
            profile.watched_ids.append(content_id)
        await self.upsert_user_profile(session_id, [0.0] * 384, profile)

    async def get_watch_history(self, session_id: str) -> List[str]:
        profile = await self.get_user_profile(session_id)
        return profile.watched_ids if profile else []

    async def upsert_document(self, doc_id: str, payload: Dict[str, Any]) -> None:
        try:
            vector = [0.0] * 384
            serial = json.loads(json.dumps(payload, default=str))
            serial["entity_type"] = "document"
            serial["updated_at"] = datetime.utcnow().isoformat()
            point_id = self._get_point_id(f"document-{doc_id}")
            await self.client.upsert(
                collection_name=self.settings.QDRANT_COLLECTION_NAME,
                points=[PointStruct(id=point_id, vector=vector, payload=serial)],
            )
        except Exception as exc:
            logger.warning("Qdrant upsert document failed: %s", exc)

    async def get_document(self, doc_id: str) -> Optional[Dict[str, Any]]:
        try:
            point_id = self._get_point_id(f"document-{doc_id}")
            points = await self.client.retrieve(
                collection_name=self.settings.QDRANT_COLLECTION_NAME, ids=[point_id], with_payload=True
            )
            if not points:
                return None
            payload = dict(points[0].payload or {})
            payload.pop("entity_type", None)
            return payload
        except Exception:
            return None


vector_service = VectorService()
