from pydantic import BaseModel
from datetime import datetime
from uuid import UUID


class SpecCreate(BaseModel):
    """Output from SpecAgent - full spec for MVP."""
    problem: str
    solution_idea: str
    target_user: str
    mvp_scope: str
    tech_stack_hint: str
    success_metrics: str
    risks: str
    gtm_plan: str


class SpecRead(BaseModel):
    """Full spec data."""
    id: UUID
    opportunity_id: UUID
    problem: str
    solution_idea: str
    target_user: str
    mvp_scope: str
    tech_stack_hint: str
    success_metrics: str
    risks: str
    gtm_plan: str
    generated_at: datetime

    class Config:
        from_attributes = True
