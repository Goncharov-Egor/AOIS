from pydantic import BaseModel
from datetime import datetime
from uuid import UUID
from typing import Literal


class OutcomeCreate(BaseModel):
    """Schema for creating an outcome (feedback loop)."""
    opportunity_id: UUID
    decision: Literal["launched", "skipped", "rejected"]
    notes: str | None = None


class OutcomeUpdate(BaseModel):
    """Schema for updating an outcome with results."""
    got_traction: bool | None = None
    revenue: float | None = None
    users_count: int | None = None
    notes: str | None = None


class OutcomeRead(BaseModel):
    """Full outcome data."""
    id: UUID
    opportunity_id: UUID
    decision: str
    got_traction: bool | None = None
    revenue: float | None = None
    users_count: int | None = None
    notes: str | None = None
    decided_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
