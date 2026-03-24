import asyncio
from datetime import datetime
from typing import List, Optional

import httpx
from newsapi import NewsApiClient
from newspaper import Article

from config import get_settings
from models.schemas import ContentItem, ContentType
from utils.text_utils import safe_preview


class ArticleService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def fetch_article_content(self, url: str) -> Optional[str]:
        try:
            article = Article(url=url)
            await asyncio.to_thread(article.download)
            await asyncio.to_thread(article.parse)
            return (article.text or "")[:8000]
        except Exception:
            return None

    async def search_articles(self, query: str, max_results: int = 5) -> List[ContentItem]:
        urls: List[dict] = []
        if self.settings.NEWS_API_KEY:
            try:
                api = NewsApiClient(api_key=self.settings.NEWS_API_KEY)
                news = await asyncio.to_thread(api.get_everything, q=query, page_size=max_results, language="en")
                urls.extend(news.get("articles", []))
            except Exception:
                pass
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                r = await client.get(
                    "https://hn.algolia.com/api/v1/search",
                    params={"query": query, "tags": "story", "hitsPerPage": max_results},
                )
                for hit in r.json().get("hits", []):
                    if hit.get("url"):
                        urls.append(
                            {
                                "url": hit["url"],
                                "title": hit.get("title", "HackerNews Story"),
                                "source": {"name": "HackerNews"},
                                "publishedAt": datetime.utcnow().isoformat(),
                            }
                        )
        except Exception:
            pass
        items: List[ContentItem] = []
        seen = set()
        for article in urls:
            url = article.get("url")
            if not url or url in seen:
                continue
            seen.add(url)
            text = await self.fetch_article_content(url)
            if not text:
                continue
            words = len(text.split())
            read_minutes = max(1, words // 200)
            mood = 0.8 if read_minutes < 5 else (0.5 if read_minutes <= 15 else 0.2)
            items.append(
                ContentItem(
                    id=url[-64:],
                    type=ContentType.ARTICLE,
                    title=article.get("title", "Untitled article"),
                    url=url,
                    thumbnail_url=None,
                    channel_or_source=(article.get("source") or {}).get("name", "Web"),
                    duration_seconds=read_minutes * 60,
                    published_at=datetime.utcnow(),
                    description=safe_preview(text, 300),
                    transcript_preview=safe_preview(text, 500),
                    tags=[query],
                    mood_score=mood,
                )
            )
            if len(items) >= max_results:
                break
        return items


article_service = ArticleService()
