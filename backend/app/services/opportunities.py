from datetime import datetime
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.db.models import Opportunity, Story, StoryItem, RawItem, Source, Spec
from app.domain.opportunity import (
    OpportunityDraft,
    OpportunityScore,
    OpportunityListItem,
    OpportunityDetail,
)
from app.domain.story import StorySummary
from app.domain.raw_item import RawItemSummary
from app.domain.enums import OpportunityCategory
from app.agents.scoring import compute_support_strength, compute_total_score


class OpportunityService:
    """Service for managing opportunities."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_opportunity(
        self,
        story: Story,
        draft: OpportunityDraft,
        score: OpportunityScore,
    ) -> Opportunity:
        """Create a new opportunity from a draft and score."""
        # Calculate support strength
        days_span = (story.last_seen_at - story.first_seen_at).days
        support_strength = compute_support_strength(
            story.signals_count,
            story.sources_count,
            days_span,
        )
        
        # Calculate total score
        total_score = compute_total_score(score, support_strength)
        
        now = datetime.utcnow()
        
        opportunity = Opportunity(
            story_id=story.id,
            title=draft.title,
            summary=draft.summary,
            problem=draft.problem,
            suggested_solution=draft.suggested_solution,
            target_segment=draft.target_segment,
            geo=draft.geo or story.geo,
            category=draft.category,
            score_speed=score.speed_to_market,
            score_complexity=score.mvp_complexity,
            score_market_size=score.market_size,
            score_risk=score.risk_level,
            score_support=support_strength,
            score_total=total_score,
            status="new",
            created_at=now,
            updated_at=now,
        )
        
        self.db.add(opportunity)
        await self.db.flush()
        
        return opportunity
    
    async def get_opportunities(
        self,
        limit: int = 20,
        offset: int = 0,
        category: str | None = None,
        min_score: float | None = None,
    ) -> list[OpportunityListItem]:
        """Get opportunities for the feed."""
        query = (
            select(Opportunity, Story, Spec)
            .join(Story, Opportunity.story_id == Story.id)
            .outerjoin(Spec, Spec.opportunity_id == Opportunity.id)
            .order_by(Opportunity.score_total.desc(), Opportunity.created_at.desc())
        )
        
        if category:
            query = query.where(Opportunity.category == category)
        
        if min_score is not None:
            query = query.where(Opportunity.score_total >= min_score)
        
        query = query.offset(offset).limit(limit)
        
        result = await self.db.execute(query)
        rows = result.all()
        
        items = []
        for opp, story, spec in rows:
            items.append(
                OpportunityListItem(
                    id=opp.id,
                    title=opp.title,
                    summary=opp.summary,
                    category=OpportunityCategory(opp.category),
                    geo=opp.geo,
                    score_total=opp.score_total,
                    score_support=opp.score_support,
                    signals_count=story.signals_count,
                    sources_count=story.sources_count,
                    created_at=opp.created_at,
                    has_spec=spec is not None,
                )
            )
        
        return items
    
    async def get_opportunity_detail(
        self,
        opportunity_id: UUID,
    ) -> OpportunityDetail | None:
        """Get detailed opportunity with story context and raw items."""
        # Get opportunity with story
        result = await self.db.execute(
            select(Opportunity, Story, Spec)
            .join(Story, Opportunity.story_id == Story.id)
            .outerjoin(Spec, Spec.opportunity_id == Opportunity.id)
            .where(Opportunity.id == opportunity_id)
        )
        row = result.first()
        
        if not row:
            return None
        
        opp, story, spec = row
        
        # Get raw items with source names
        raw_items_result = await self.db.execute(
            select(RawItem, Source.name)
            .join(Source, RawItem.source_id == Source.id)
            .join(StoryItem, StoryItem.raw_item_id == RawItem.id)
            .where(StoryItem.story_id == story.id)
            .order_by(RawItem.published_at.desc().nullslast())
            .limit(10)
        )
        raw_items_rows = raw_items_result.all()
        
        raw_items = [
            RawItemSummary(
                id=item.id,
                title=item.title,
                source_name=source_name,
                published_at=item.published_at,
                url=item.url,
            )
            for item, source_name in raw_items_rows
        ]
        
        story_summary = StorySummary(
            id=story.id,
            story_key=story.story_key,
            title=story.title,
            segment=story.segment,
            geo=story.geo,
            first_seen_at=story.first_seen_at,
            last_seen_at=story.last_seen_at,
            signals_count=story.signals_count,
            sources_count=story.sources_count,
        )
        
        return OpportunityDetail(
            id=opp.id,
            title=opp.title,
            summary=opp.summary,
            problem=opp.problem,
            suggested_solution=opp.suggested_solution,
            target_segment=opp.target_segment,
            geo=opp.geo,
            category=OpportunityCategory(opp.category),
            score_speed=opp.score_speed,
            score_complexity=opp.score_complexity,
            score_market_size=opp.score_market_size,
            score_risk=opp.score_risk,
            score_support=opp.score_support,
            score_total=opp.score_total,
            status=opp.status,
            created_at=opp.created_at,
            updated_at=opp.updated_at,
            has_spec=spec is not None,
            story=story_summary,
            raw_items=raw_items,
        )
    
    async def get_opportunity_by_id(self, opportunity_id: UUID) -> Opportunity | None:
        """Get opportunity by ID."""
        result = await self.db.execute(
            select(Opportunity).where(Opportunity.id == opportunity_id)
        )
        return result.scalar_one_or_none()
    
    async def count_opportunities(
        self,
        category: str | None = None,
        min_score: float | None = None,
    ) -> int:
        """Count opportunities matching filters."""
        query = select(func.count(Opportunity.id))
        
        if category:
            query = query.where(Opportunity.category == category)
        
        if min_score is not None:
            query = query.where(Opportunity.score_total >= min_score)
        
        result = await self.db.execute(query)
        return result.scalar() or 0
