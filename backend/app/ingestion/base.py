from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable
from datetime import datetime, timezone

from app.domain.raw_item import RawItemCreate


@runtime_checkable
class IngestionProvider(Protocol):
    """Protocol for ingestion providers."""
    
    @property
    def source_name(self) -> str:
        """Unique name of the data source."""
        ...
    
    @property
    def source_type(self) -> str:
        """Type of the data source (news, tender, regulation, etc.)."""
        ...
    
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch new items from the source."""
        ...


class BaseIngestionProvider(ABC):
    """Base class for ingestion providers with common functionality."""
    
    @property
    @abstractmethod
    def source_name(self) -> str:
        """Unique name of the data source."""
        pass
    
    @property
    @abstractmethod
    def source_type(self) -> str:
        """Type of the data source."""
        pass
    
    @abstractmethod
    async def fetch_new_items(self) -> list[RawItemCreate]:
        """Fetch new items from the source."""
        pass
    
    def _normalize_text(self, text: str | None) -> str:
        """Normalize text content."""
        if not text:
            return ""
        # Remove extra whitespace
        return " ".join(text.split())
    
    def _normalize_datetime(self, dt: datetime | None) -> datetime | None:
        """Normalize datetime to naive UTC."""
        if dt is None:
            return None
        # If timezone-aware, convert to UTC and make naive
        if dt.tzinfo is not None:
            dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
        return dt
