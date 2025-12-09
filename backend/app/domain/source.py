from pydantic import BaseModel
from typing import Any


class SourceCreate(BaseModel):
    """Schema for creating a new source."""
    name: str
    type: str
    config: dict[str, Any] | None = None


class SourceRead(BaseModel):
    """Schema for reading a source."""
    id: int
    name: str
    type: str
    config: dict[str, Any] | None = None

    class Config:
        from_attributes = True
