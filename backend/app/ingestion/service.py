from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from datetime import datetime, timezone

from app.db.models import Source, RawItem
from app.domain.raw_item import RawItemCreate
from app.ingestion.base import IngestionProvider
from app.ingestion.providers.mock import MockNewsProvider
from app.ingestion.providers.newsapi import NewsAPIProvider
from app.ingestion.providers.reddit import RedditProvider
from app.ingestion.providers.hackernews import HackerNewsProvider
from app.ingestion.providers.rss_feeds import RSSFeedsProvider
from app.ingestion.providers.producthunt import ProductHuntProvider
from app.ingestion.providers.github_trending import GitHubTrendingProvider
from app.ingestion.providers.devto import DevToProvider
from app.core.config import settings


class IngestionService:
    """Service for managing data ingestion from various sources."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self._providers: list[IngestionProvider] = []
    
    async def initialize_providers(self) -> None:
        """Initialize all registered providers with their source IDs."""
        # Ensure sources exist in DB
        sources_config = [
            {"name": "mock_news", "type": "news"},
            {"name": "newsapi", "type": "news"},
            {"name": "reddit", "type": "social"},
            {"name": "hackernews", "type": "news"},
            {"name": "rss_feeds", "type": "news"},
            {"name": "producthunt", "type": "trend"},
            {"name": "github_trending", "type": "trend"},
            {"name": "devto", "type": "social"},
        ]
        
        for config in sources_config:
            source = await self._get_or_create_source(config["name"], config["type"])
            
            if config["name"] == "mock_news":
                self._providers.append(MockNewsProvider(source.id))
            elif config["name"] == "newsapi" and settings.newsapi_key:
                self._providers.append(NewsAPIProvider(source.id))
            elif config["name"] == "reddit":
                self._providers.append(RedditProvider(source.id))
            elif config["name"] == "hackernews":
                self._providers.append(HackerNewsProvider(source.id))
            elif config["name"] == "rss_feeds":
                self._providers.append(RSSFeedsProvider(source.id))
            elif config["name"] == "producthunt" and settings.producthunt_token:
                self._providers.append(ProductHuntProvider(source.id))
            elif config["name"] == "github_trending":
                self._providers.append(GitHubTrendingProvider(source.id))
            elif config["name"] == "devto":
                self._providers.append(DevToProvider(source.id))
    
    async def _get_or_create_source(self, name: str, source_type: str) -> Source:
        """Get existing source or create new one."""
        result = await self.db.execute(
            select(Source).where(Source.name == name)
        )
        source = result.scalar_one_or_none()
        
        if not source:
            source = Source(name=name, type=source_type)
            self.db.add(source)
            await self.db.flush()
        
        return source
    
    async def run_ingestion(self) -> dict[str, int]:
        """Run ingestion from all providers."""
        await self.initialize_providers()
        
        results: dict[str, int] = {}
        
        for provider in self._providers:
            try:
                items = await provider.fetch_new_items()
                saved_count = await self._save_items(items)
                results[provider.source_name] = saved_count
            except Exception as e:
                results[provider.source_name] = 0
                # Log error in production
                print(f"Error in provider {provider.source_name}: {e}")
        
        await self.db.commit()
        return results
    
    async def _save_items(self, items: list[RawItemCreate]) -> int:
        """Save raw items to database, skipping duplicates."""
        saved_count = 0
        
        for item in items:
            try:
                # Check if item already exists
                result = await self.db.execute(
                    select(RawItem).where(
                        RawItem.source_id == item.source_id,
                        RawItem.external_id == item.external_id,
                    )
                )
                existing = result.scalar_one_or_none()
                
                if not existing:
                    # Normalize published_at to naive UTC
                    published_at = item.published_at
                    if published_at and published_at.tzinfo is not None:
                        published_at = published_at.astimezone(timezone.utc).replace(tzinfo=None)
                    
                    # Truncate language to 10 chars (DB limit)
                    language = item.language[:10] if item.language else None
                    
                    raw_item = RawItem(
                        source_id=item.source_id,
                        external_id=item.external_id,
                        title=item.title[:500] if item.title else "",
                        content=item.content,
                        url=item.url[:2000] if item.url else None,
                        published_at=published_at,
                        ingested_at=datetime.utcnow(),
                        language=language,
                        meta=item.meta,
                        processed=False,
                    )
                    self.db.add(raw_item)
                    await self.db.flush()  # Flush each item to catch duplicates early
                    saved_count += 1
            except Exception:
                # Skip duplicates or other errors
                await self.db.rollback()
                continue
        
        return saved_count
    
    async def get_unprocessed_items(self, limit: int = 100) -> list[RawItem]:
        """Get unprocessed raw items for pipeline processing."""
        result = await self.db.execute(
            select(RawItem)
            .where(RawItem.processed == False)
            .order_by(RawItem.ingested_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def mark_as_processed(self, item_ids: list) -> None:
        """Mark items as processed."""
        for item_id in item_ids:
            result = await self.db.execute(
                select(RawItem).where(RawItem.id == item_id)
            )
            item = result.scalar_one_or_none()
            if item:
                item.processed = True
        
        await self.db.commit()
