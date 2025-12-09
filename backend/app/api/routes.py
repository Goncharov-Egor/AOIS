from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Annotated

from app.core.database import get_db
from app.services.opportunities import OpportunityService
from app.services.specs import SpecService
from app.services.pipeline import PipelineService
from app.domain.opportunity import OpportunityListItem, OpportunityDetail
from app.domain.spec import SpecRead

router = APIRouter()


# Health check
@router.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


# Opportunities
@router.get("/opportunities", response_model=list[OpportunityListItem])
async def get_opportunities(
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    category: str | None = Query(default=None),
    min_score: float | None = Query(default=None, ge=0, le=5),
):
    """Get opportunities feed with optional filters."""
    service = OpportunityService(db)
    return await service.get_opportunities(
        limit=limit,
        offset=offset,
        category=category,
        min_score=min_score,
    )


@router.get("/opportunities/{opportunity_id}", response_model=OpportunityDetail)
async def get_opportunity(
    opportunity_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get detailed opportunity information."""
    service = OpportunityService(db)
    detail = await service.get_opportunity_detail(opportunity_id)
    
    if not detail:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return detail


# Specs
@router.get("/opportunities/{opportunity_id}/spec", response_model=SpecRead)
async def get_spec(
    opportunity_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get existing spec for an opportunity."""
    service = SpecService(db)
    spec = await service.get_spec(opportunity_id)
    
    if not spec:
        raise HTTPException(status_code=404, detail="Spec not found")
    
    return spec


@router.post("/opportunities/{opportunity_id}/spec", response_model=SpecRead)
async def generate_spec(
    opportunity_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Generate spec for an opportunity (or return existing one)."""
    # Check if opportunity exists
    opp_service = OpportunityService(db)
    opportunity = await opp_service.get_opportunity_by_id(opportunity_id)
    
    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    spec_service = SpecService(db)
    spec = await spec_service.get_or_generate_spec(opportunity_id)
    
    if not spec:
        raise HTTPException(status_code=500, detail="Failed to generate spec")
    
    return spec


# Ingestion (dev endpoints)
@router.post("/ingestion/trigger")
async def trigger_ingestion(
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Manually trigger ingestion from all sources."""
    service = PipelineService(db)
    results = await service.run_ingestion_only()
    return {"status": "ok", "results": results}


@router.post("/pipeline/run")
async def run_pipeline(
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Run the full pipeline: ingestion → stories → opportunities."""
    service = PipelineService(db)
    results = await service.run_full_pipeline()
    return {"status": "ok", "results": results}


@router.post("/pipeline/process-stories")
async def process_stories(
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(default=50, ge=1, le=200),
):
    """Process unprocessed raw items into stories."""
    service = PipelineService(db)
    count = await service.process_stories_only(limit=limit)
    return {"status": "ok", "processed": count}


@router.post("/pipeline/generate-opportunities")
async def generate_opportunities(
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Generate opportunities from heavy stories."""
    service = PipelineService(db)
    count = await service.generate_opportunities_only()
    return {"status": "ok", "created": count}
