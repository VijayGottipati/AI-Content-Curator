from typing import List

from models.schemas import ContentItem, ContentType, SummaryRequest
from services.article_service import article_service
from services.ollama_service import ollama_service
from services.youtube_service import youtube_service
from utils.text_utils import chunk_text


class SummarizerService:
    async def summarize(self, request: SummaryRequest) -> str:
        item = request.content_item
        text = ""
        if item.type == ContentType.VIDEO:
            text = await youtube_service.get_transcript(item.id) or ""
        else:
            text = await article_service.fetch_article_content(item.url) or ""
        text = text or item.transcript_preview or item.description
        if len(text) > 6000:
            chunk_summaries: List[str] = []
            for ch in chunk_text(text):
                chunk_summaries.append(await ollama_service.summarize_content(item.title, ch, "brief"))
            text = "\n".join(chunk_summaries)
        summary = await ollama_service.summarize_content(item.title, text, request.summary_type)
        questions = await self.generate_discussion_questions(item)
        return f"{summary}\n\nDiscussion questions:\n" + "\n".join([f"- {q}" for q in questions[:3]])

    async def generate_discussion_questions(self, content_item: ContentItem) -> List[str]:
        text = content_item.transcript_preview or content_item.description
        raw = await ollama_service.summarize_content(content_item.title, text, "discussion")
        lines = [ln.strip("- ").strip() for ln in raw.splitlines() if ln.strip()]
        if not lines:
            lines = [
                "What key assumption does this content make?",
                "Which point do you agree with most, and why?",
                "What would change your mind about the main claim?",
                "How can this idea apply in real projects?",
                "What is one counterargument worth exploring?",
            ]
        return lines[:5]


summarizer_service = SummarizerService()
