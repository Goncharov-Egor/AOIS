from datetime import datetime
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import Spec, Opportunity, Story
from app.domain.spec import SpecRead, SpecCreate
from app.agents.spec import SpecAgent


class SpecService:
    """Service for managing specs (TZ/MVP plans)."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.spec_agent = SpecAgent()
    
    async def get_spec(self, opportunity_id: UUID) -> SpecRead | None:
        """Get existing spec for an opportunity."""
        result = await self.db.execute(
            select(Spec).where(Spec.opportunity_id == opportunity_id)
        )
        spec = result.scalar_one_or_none()
        
        if not spec:
            return None
        
        return SpecRead(
            id=spec.id,
            opportunity_id=spec.opportunity_id,
            problem=spec.problem,
            solution_idea=spec.solution_idea,
            target_user=spec.target_user,
            mvp_scope=spec.mvp_scope,
            tech_stack_hint=spec.tech_stack_hint,
            success_metrics=spec.success_metrics,
            risks=spec.risks,
            gtm_plan=spec.gtm_plan,
            generated_at=spec.generated_at,
        )
    
    async def get_or_generate_spec(self, opportunity_id: UUID) -> SpecRead | None:
        """Get existing spec or generate a new one."""
        # Check if spec already exists
        existing = await self.get_spec(opportunity_id)
        if existing:
            return existing
        
        # Get opportunity with story
        result = await self.db.execute(
            select(Opportunity, Story)
            .join(Story, Opportunity.story_id == Story.id)
            .where(Opportunity.id == opportunity_id)
        )
        row = result.first()
        
        if not row:
            return None
        
        opportunity, story = row
        
        # Generate spec using LLM
        spec_data = await self.spec_agent.generate_spec(
            title=opportunity.title,
            summary=opportunity.summary,
            problem=opportunity.problem,
            suggested_solution=opportunity.suggested_solution,
            target_segment=opportunity.target_segment,
            geo=opportunity.geo,
            category=opportunity.category,
            score_speed=opportunity.score_speed,
            score_complexity=opportunity.score_complexity,
            score_market_size=opportunity.score_market_size,
            score_risk=opportunity.score_risk,
            score_support=opportunity.score_support,
            story_context=f"{story.title} ({story.segment}, {story.geo})",
        )
        
        # Save spec to database
        spec = Spec(
            opportunity_id=opportunity_id,
            problem=spec_data.problem,
            solution_idea=spec_data.solution_idea,
            target_user=spec_data.target_user,
            mvp_scope=spec_data.mvp_scope,
            tech_stack_hint=spec_data.tech_stack_hint,
            success_metrics=spec_data.success_metrics,
            risks=spec_data.risks,
            gtm_plan=spec_data.gtm_plan,
            generated_at=datetime.utcnow(),
        )
        
        self.db.add(spec)
        await self.db.commit()
        
        return SpecRead(
            id=spec.id,
            opportunity_id=spec.opportunity_id,
            problem=spec.problem,
            solution_idea=spec.solution_idea,
            target_user=spec.target_user,
            mvp_scope=spec.mvp_scope,
            tech_stack_hint=spec.tech_stack_hint,
            success_metrics=spec.success_metrics,
            risks=spec.risks,
            gtm_plan=spec.gtm_plan,
            generated_at=spec.generated_at,
        )
    
    async def spec_exists(self, opportunity_id: UUID) -> bool:
        """Check if spec exists for an opportunity."""
        result = await self.db.execute(
            select(Spec.id).where(Spec.opportunity_id == opportunity_id)
        )
        return result.scalar_one_or_none() is not None
