import asyncio
import re
from datetime import datetime
from typing import List, Optional

from googleapiclient.discovery import build
from youtubesearchpython import VideosSearch
from youtube_transcript_api import YouTubeTranscriptApi

from config import get_settings
from models.schemas import ContentItem, ContentType
from utils.text_utils import clean_text, safe_preview


def parse_duration(iso_duration: str) -> int:
    h = int(re.search(r"(\d+)H", iso_duration).group(1)) if "H" in iso_duration else 0
    m = int(re.search(r"(\d+)M", iso_duration).group(1)) if "M" in iso_duration else 0
    s = int(re.search(r"(\d+)S", iso_duration).group(1)) if "S" in iso_duration else 0
    return h * 3600 + m * 60 + s


class YouTubeService:
    def __init__(self) -> None:
        self.settings = get_settings()

    async def get_transcript(self, video_id: str) -> Optional[str]:
        try:
            entries = await asyncio.to_thread(YouTubeTranscriptApi.get_transcript, video_id, languages=["en"])
            text = " ".join([e.get("text", "") for e in entries])
            return clean_text(text)[:8000]
        except Exception:
            return None

    async def get_video_details(self, video_id: str) -> Optional[dict]:
        if not self.settings.YOUTUBE_API_KEY:
            return None
        try:
            api = build("youtube", "v3", developerKey=self.settings.YOUTUBE_API_KEY)
            resp = await asyncio.to_thread(
                lambda: api.videos().list(part="snippet,contentDetails", id=video_id).execute()
            )
            items = resp.get("items", [])
            if not items:
                return None
            item = items[0]
            return {
                "snippet": item.get("snippet", {}),
                "duration_seconds": parse_duration(item.get("contentDetails", {}).get("duration", "PT0S")),
            }
        except Exception:
            return None

    async def search_videos(self, query: str, max_results: int = 5) -> List[ContentItem]:
        try:
            raw = await asyncio.to_thread(lambda: VideosSearch(query, limit=max_results).result())
            results = raw.get("result", [])
        except Exception:
            results = []
        out: List[ContentItem] = []
        for v in results:
            try:
                vid = v.get("id")
                if not vid:
                    continue
                details = await self.get_video_details(vid)
                duration = details["duration_seconds"] if details else None
                if duration is None:
                    duration_text = v.get("duration") or "0:00"
                    parts = [int(x) for x in duration_text.split(":")]
                    duration = parts[-1] + (parts[-2] * 60 if len(parts) > 1 else 0) + (parts[-3] * 3600 if len(parts) > 2 else 0)
                transcript = await self.get_transcript(vid)
                mood = 0.8 if duration < 600 else (0.5 if duration <= 1800 else 0.2)
                out.append(
                    ContentItem(
                        id=vid,
                        type=ContentType.VIDEO,
                        title=v.get("title", ""),
                        url=f"https://www.youtube.com/watch?v={vid}",
                        thumbnail_url=(v.get("thumbnails") or [{}])[0].get("url"),
                        channel_or_source=(v.get("channel") or {}).get("name", "YouTube"),
                        duration_seconds=duration,
                        published_at=datetime.utcnow(),
                        description=safe_preview(v.get("descriptionSnippet", [{}])[0].get("text", "")),
                        transcript_preview=safe_preview(transcript or ""),
                        tags=[query],
                        mood_score=mood,
                    )
                )
            except Exception:
                continue
        return out


youtube_service = YouTubeService()
