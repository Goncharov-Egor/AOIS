from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import RawItem, Story
from app.services.stories import StoryService
from app.services.opportunities import OpportunityService
from app.ingestion.service import IngestionService
from app.agents.story_meta import StoryMetaAgent
from app.agents.cluster_to_opportunity import ClusterToOpportunityAgent
from app.agents.scoring import ScoringAgent


class PipelineService:
    """Service for running the full data processing pipeline."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.story_service = StoryService(db)
        self.opportunity_service = OpportunityService(db)
        self.ingestion_service = IngestionService(db)
        
        # Agents
        self.story_meta_agent = StoryMetaAgent()
        self.cluster_agent = ClusterToOpportunityAgent()
        self.scoring_agent = ScoringAgent()
    
    async def run_full_pipeline(self) -> dict:
        """Run the complete pipeline: ingestion → stories → opportunities."""
        results = {
            "ingestion": {},
            "stories_processed": 0,
            "opportunities_created": 0,
            "errors": [],
        }
        
        # Step 1: Ingestion
        try:
            results["ingestion"] = await self.ingestion_service.run_ingestion()
        except Exception as e:
            results["errors"].append(f"Ingestion error: {str(e)}")
        
        # Step 2: Process raw items into stories
        try:
            unprocessed = await self.ingestion_service.get_unprocessed_items(limit=50)
            
            for raw_item in unprocessed:
                try:
                    await self._process_raw_item(raw_item)
                    results["stories_processed"] += 1
                except Exception as e:
                    results["errors"].append(f"Story processing error: {str(e)}")
            
            await self.db.commit()
        except Exception as e:
            results["errors"].append(f"Story batch error: {str(e)}")
        
        # Step 3: Generate opportunities from heavy stories
        try:
            heavy_stories = await self.story_service.get_heavy_stories()
            
            for story in heavy_stories:
                try:
                    count = await self._generate_opportunities_for_story(story)
                    results["opportunities_created"] += count
                except Exception as e:
                    results["errors"].append(f"Opportunity generation error: {str(e)}")
            
            await self.db.commit()
        except Exception as e:
            results["errors"].append(f"Opportunity batch error: {str(e)}")
        
        return results
    
    async def _process_raw_item(self, raw_item: RawItem) -> None:
        """Process a single raw item: extract story meta and link to story."""
        # Extract story metadata using LLM
        story_meta = await self.story_meta_agent.extract_story_meta(
            title=raw_item.title,
            content=raw_item.content,
        )
        
        # Create or update story
        await self.story_service.create_or_update_story(raw_item, story_meta)
        
        # Mark as processed
        raw_item.processed = True
    
    async def _generate_opportunities_for_story(self, story: Story) -> int:
        """Generate opportunities for a story."""
        # Get raw items for context
        raw_items = await self.story_service.get_story_raw_items(story.id, limit=10)
        
        if not raw_items:
            return 0
        
        # Prepare signals for agent
        signals = [
            {"title": item.title, "content": item.content}
            for item in raw_items
        ]
        
        # Generate opportunity drafts
        drafts = await self.cluster_agent.generate_opportunities(
            story_title=story.title,
            story_geo=story.geo,
            story_segment=story.segment,
            signals=signals,
        )
        
        created_count = 0
        
        for draft in drafts:
            # Score the opportunity
            score = await self.scoring_agent.score_opportunity(
                title=draft.title,
                summary=draft.summary,
                problem=draft.problem,
                suggested_solution=draft.suggested_solution,
                target_segment=draft.target_segment,
                geo=draft.geo,
                category=draft.category,
            )
            
            # Create opportunity
            await self.opportunity_service.create_opportunity(
                story=story,
                draft=draft,
                score=score,
            )
            created_count += 1
        
        return created_count
    
    async def run_ingestion_only(self) -> dict:
        """Run only the ingestion step."""
        return await self.ingestion_service.run_ingestion()
    
    async def process_stories_only(self, limit: int = 50) -> int:
        """Process unprocessed raw items into stories."""
        unprocessed = await self.ingestion_service.get_unprocessed_items(limit=limit)
        processed_count = 0
        
        for raw_item in unprocessed:
            try:
                await self._process_raw_item(raw_item)
                processed_count += 1
            except Exception:
                continue
        
        await self.db.commit()
        return processed_count
    
    async def generate_opportunities_only(self) -> int:
        """Generate opportunities from heavy stories."""
        heavy_stories = await self.story_service.get_heavy_stories()
        total_created = 0
        
        for story in heavy_stories:
            try:
                count = await self._generate_opportunities_for_story(story)
                total_created += count
            except Exception:
                continue
        
        await self.db.commit()
        return total_created
