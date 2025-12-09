from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Any


class RawItemCreate(BaseModel):
    """Schema for creating a new raw item from ingestion."""
    source_id: int
    external_id: str
    title: str
    content: str
    url: str | None = None
    published_at: datetime | None = None
    language: str | None = None
    meta: dict[str, Any] | None = None


class RawItemRead(BaseModel):
    """Schema for reading a raw item."""
    id: UUID
    source_id: int
    external_id: str
    title: str
    content: str
    url: str | None = None
    published_at: datetime | None = None
    ingested_at: datetime
    language: str | None = None
    meta: dict[str, Any] | None = None
    processed: bool

    class Config:
        from_attributes = True


class RawItemSummary(BaseModel):
    """Brief summary of a raw item for display."""
    id: UUID
    title: str
    source_name: str
    published_at: datetime | None = None
    url: str | None = None

    class Config:
        from_attributes = True
