from datetime import datetime
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, distinct

from app.db.models import Story, StoryItem, RawItem, Source
from app.domain.story import StoryMeta, StoryRead
from app.core.config import settings


class StoryService:
    """Service for managing stories."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_or_update_story(
        self,
        raw_item: RawItem,
        story_meta: StoryMeta,
    ) -> Story:
        """Create or update a story based on story_key and link raw_item."""
        # Find existing story
        result = await self.db.execute(
            select(Story).where(Story.story_key == story_meta.story_key)
        )
        story = result.scalar_one_or_none()
        
        now = datetime.utcnow()
        item_time = raw_item.published_at or raw_item.ingested_at
        
        if story:
            # Update existing story
            story.last_seen_at = max(story.last_seen_at, item_time)
            story.first_seen_at = min(story.first_seen_at, item_time)
            
            # Update title if new one is better (longer)
            if len(story_meta.title) > len(story.title):
                story.title = story_meta.title
            
            # Update optional fields if provided
            if story_meta.main_entity and not story.main_entity:
                story.main_entity = story_meta.main_entity
            if story_meta.segment and not story.segment:
                story.segment = story_meta.segment
            if story_meta.geo and not story.geo:
                story.geo = story_meta.geo
            
            story.updated_at = now
        else:
            # Create new story
            story = Story(
                story_key=story_meta.story_key,
                title=story_meta.title,
                main_entity=story_meta.main_entity,
                segment=story_meta.segment,
                geo=story_meta.geo,
                first_seen_at=item_time,
                last_seen_at=item_time,
                signals_count=0,
                sources_count=0,
                created_at=now,
                updated_at=now,
            )
            self.db.add(story)
            await self.db.flush()
        
        # Link raw_item to story
        await self._link_raw_item(story, raw_item)
        
        # Update aggregated counts
        await self._update_story_counts(story)
        
        return story
    
    async def _link_raw_item(self, story: Story, raw_item: RawItem) -> None:
        """Link a raw item to a story if not already linked."""
        result = await self.db.execute(
            select(StoryItem).where(
                StoryItem.story_id == story.id,
                StoryItem.raw_item_id == raw_item.id,
            )
        )
        existing = result.scalar_one_or_none()
        
        if not existing:
            story_item = StoryItem(
                story_id=story.id,
                raw_item_id=raw_item.id,
            )
            self.db.add(story_item)
    
    async def _update_story_counts(self, story: Story) -> None:
        """Update signals_count and sources_count for a story."""
        # Count signals
        signals_result = await self.db.execute(
            select(func.count(StoryItem.id)).where(StoryItem.story_id == story.id)
        )
        story.signals_count = signals_result.scalar() or 0
        
        # Count distinct sources
        sources_result = await self.db.execute(
            select(func.count(distinct(RawItem.source_id)))
            .select_from(StoryItem)
            .join(RawItem, StoryItem.raw_item_id == RawItem.id)
            .where(StoryItem.story_id == story.id)
        )
        story.sources_count = sources_result.scalar() or 0
    
    async def get_heavy_stories(self) -> list[Story]:
        """Get stories that meet threshold for opportunity generation."""
        result = await self.db.execute(
            select(Story).where(
                Story.signals_count >= settings.min_signals_for_opportunity,
                Story.sources_count >= settings.min_sources_for_opportunity,
            )
        )
        return list(result.scalars().all())
    
    async def get_story_raw_items(
        self,
        story_id: UUID,
        limit: int = 10,
    ) -> list[RawItem]:
        """Get raw items for a story."""
        result = await self.db.execute(
            select(RawItem)
            .join(StoryItem, StoryItem.raw_item_id == RawItem.id)
            .where(StoryItem.story_id == story_id)
            .order_by(RawItem.published_at.desc().nullslast())
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_story_by_id(self, story_id: UUID) -> Story | None:
        """Get a story by ID."""
        result = await self.db.execute(
            select(Story).where(Story.id == story_id)
        )
        return result.scalar_one_or_none()
