from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class StoryMeta(BaseModel):
    """Output from StoryMetaAgent - metadata for a story."""
    story_key: str
    title: str
    main_entity: str | None = None
    segment: str | None = None
    geo: str | None = None


class StoryRead(BaseModel):
    """Full story data."""
    id: UUID
    story_key: str
    title: str
    main_entity: str | None = None
    segment: str | None = None
    geo: str | None = None
    first_seen_at: datetime
    last_seen_at: datetime
    signals_count: int
    sources_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StorySummary(BaseModel):
    """Brief story summary for opportunity context."""
    id: UUID
    story_key: str
    title: str
    segment: str | None = None
    geo: str | None = None
    first_seen_at: datetime
    last_seen_at: datetime
    signals_count: int
    sources_count: int

    class Config:
        from_attributes = True
