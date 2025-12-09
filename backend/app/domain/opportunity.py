from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Literal

from app.domain.enums import OpportunityCategory, OpportunityStatus
from app.domain.story import StorySummary
from app.domain.raw_item import RawItemSummary


class OpportunityDraft(BaseModel):
    """Output from ClusterToOpportunityAgent - draft opportunity."""
    title: str
    summary: str
    problem: str
    suggested_solution: str
    target_segment: str
    geo: str | None = None
    category: Literal[
        "regulatory", "geo", "competitor", "arbitrage",
        "trend", "underserved", "pain", "tender"
    ]


class OpportunityScore(BaseModel):
    """Output from ScoringAgent - opportunity scores."""
    speed_to_market: int      # 1-5
    mvp_complexity: int       # 1-5 (1 = easy)
    market_size: int          # 1-5
    risk_level: int           # 1-5


class OpportunityRead(BaseModel):
    """Full opportunity data."""
    id: UUID
    story_id: UUID
    title: str
    summary: str
    problem: str
    suggested_solution: str
    target_segment: str
    geo: str | None = None
    category: OpportunityCategory
    score_speed: int
    score_complexity: int
    score_market_size: int
    score_risk: int
    score_support: int
    score_total: float
    status: OpportunityStatus
    created_at: datetime
    updated_at: datetime
    has_spec: bool = False

    class Config:
        from_attributes = True


class OpportunityListItem(BaseModel):
    """Opportunity card for feed display."""
    id: UUID
    title: str
    summary: str
    category: OpportunityCategory
    geo: str | None = None
    score_total: float
    score_support: int
    signals_count: int
    sources_count: int
    created_at: datetime
    has_spec: bool = False

    class Config:
        from_attributes = True


class OpportunityDetail(BaseModel):
    """Detailed opportunity view with story context."""
    id: UUID
    title: str
    summary: str
    problem: str
    suggested_solution: str
    target_segment: str
    geo: str | None = None
    category: OpportunityCategory
    score_speed: int
    score_complexity: int
    score_market_size: int
    score_risk: int
    score_support: int
    score_total: float
    status: OpportunityStatus
    created_at: datetime
    updated_at: datetime
    has_spec: bool = False
    story: StorySummary
    raw_items: list[RawItemSummary]

    class Config:
        from_attributes = True
