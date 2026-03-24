from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class ContentType(str, Enum):
    VIDEO = "VIDEO"
    ARTICLE = "ARTICLE"


class ContentItem(BaseModel):
    id: str
    type: ContentType
    title: str
    url: str
    thumbnail_url: Optional[str] = None
    channel_or_source: str
    duration_seconds: Optional[int] = None
    published_at: Optional[datetime] = None
    description: str
    transcript_preview: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    relevance_score: float = 0.0
    mood_score: float = 0.5


class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ChatRequest(BaseModel):
    message: str
    session_id: str
    include_content: bool = True


class LearningPathDay(BaseModel):
    day: int
    title: str
    description: str
    content_items: List[ContentItem]
    estimated_minutes: int
    learning_objectives: List[str]


class LearningPath(BaseModel):
    id: str
    topic: str
    duration_days: int
    days: List[LearningPathDay]
    created_at: datetime
    progress_day: int = 0


class Playlist(BaseModel):
    id: str
    name: str
    items: List[ContentItem]
    mood: float = 0.5
    created_at: datetime
    updated_at: datetime


class UserProfile(BaseModel):
    session_id: str
    interests: List[str] = Field(default_factory=list)
    watched_ids: List[str] = Field(default_factory=list)
    liked_ids: List[str] = Field(default_factory=list)
    disliked_ids: List[str] = Field(default_factory=list)
    mood: float = 0.5
    preferred_duration: str = "any"


class SearchRequest(BaseModel):
    query: str
    content_types: List[ContentType] = Field(default_factory=lambda: [ContentType.VIDEO, ContentType.ARTICLE])
    max_results: int = 10
    mood_filter: Optional[float] = None


class SummaryRequest(BaseModel):
    content_item: ContentItem
    summary_type: str = "brief"


class LearningPathRequest(BaseModel):
    topic: str
    duration_days: int = 7
    skill_level: str = "beginner"
    daily_minutes: int = 30
