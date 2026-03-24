import asyncio
from datetime import datetime
from typing import List
from uuid import uuid4

from models.schemas import LearningPath, LearningPathDay, LearningPathRequest
from services.article_service import article_service
from services.ollama_service import ollama_service
from services.vector_service import vector_service
from services.youtube_service import youtube_service


class LearningPathService:
    async def generate_learning_path(self, request: LearningPathRequest, session_id: str) -> LearningPath:
        outline = await ollama_service.generate_learning_path_structure(
            request.topic, request.duration_days, request.skill_level, request.daily_minutes
        )
        days = outline.get("days", [])[: request.duration_days]
        if not days:
            days = [
                {
                    "day": i + 1,
                    "title": f"Day {i+1}: {request.topic}",
                    "objectives": [f"Understand core concept {i+1}"],
                    "topics": [request.topic],
                }
                for i in range(request.duration_days)
            ]
        sem = asyncio.Semaphore(3)

        async def build_day(day_def: dict) -> LearningPathDay:
            async with sem:
                objectives = day_def.get("objectives", [])
                queries = await ollama_service.generate_search_queries(request.topic, objectives)
                q = queries[0] if queries else f"{request.topic} tutorial"
                vids, arts = await asyncio.gather(
                    youtube_service.search_videos(q, 2), article_service.search_articles(q, 1)
                )
                items = (vids + arts)[:3]
                est = max(10, sum([(i.duration_seconds or 600) for i in items]) // 60)
                return LearningPathDay(
                    day=int(day_def.get("day", 1)),
                    title=day_def.get("title", f"Day {day_def.get('day', 1)}"),
                    description=", ".join(day_def.get("topics", [request.topic])),
                    content_items=items,
                    estimated_minutes=est,
                    learning_objectives=objectives or [f"Progress on {request.topic}"],
                )

        built: List[LearningPathDay] = []
        for i in range(0, len(days), 5):
            chunk = days[i : i + 5]
            built.extend(await asyncio.gather(*[build_day(d) for d in chunk]))
        path = LearningPath(
            id=str(uuid4()),
            topic=request.topic,
            duration_days=request.duration_days,
            days=sorted(built, key=lambda d: d.day),
            created_at=datetime.utcnow(),
            progress_day=0,
        )
        await vector_service.upsert_document(f"learning-path-{path.id}", path.model_dump(mode="json"))
        return path

    async def get_day_content(self, path_id: str, day: int) -> LearningPathDay:
        doc = await vector_service.get_document(f"learning-path-{path_id}")
        if not doc:
            raise ValueError("Learning path not found")
        path = LearningPath.model_validate(doc)
        for d in path.days:
            if d.day == day:
                return d
        raise ValueError("Day not found")

    async def advance_progress(self, path_id: str, session_id: str) -> LearningPath:
        _ = session_id
        doc = await vector_service.get_document(f"learning-path-{path_id}")
        if not doc:
            raise ValueError("Learning path not found")
        path = LearningPath.model_validate(doc)
        path.progress_day = min(path.duration_days, path.progress_day + 1)
        await vector_service.upsert_document(f"learning-path-{path.id}", path.model_dump(mode="json"))
        return path


learning_path_service = LearningPathService()
