import uuid
from datetime import datetime
from sqlalchemy import (
    String, Text, Integer, Float, Boolean, DateTime, 
    ForeignKey, JSON, UniqueConstraint, Index
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base


class Source(Base):
    """Data source reference table."""
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    config: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationships
    raw_items: Mapped[list["RawItem"]] = relationship(back_populates="source")


class RawItem(Base):
    """Raw ingested items from various sources."""
    __tablename__ = "raw_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    source_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("sources.id"), nullable=False
    )
    external_id: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    language: Mapped[str | None] = mapped_column(String(10), nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    processed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    source: Mapped["Source"] = relationship(back_populates="raw_items")
    story_items: Mapped[list["StoryItem"]] = relationship(back_populates="raw_item")

    __table_args__ = (
        UniqueConstraint("source_id", "external_id", name="uq_source_external_id"),
        Index("ix_raw_items_processed", "processed"),
        Index("ix_raw_items_ingested_at", "ingested_at"),
    )


class Story(Base):
    """Aggregated story/narrative from multiple raw items."""
    __tablename__ = "stories"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    story_key: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    main_entity: Mapped[str | None] = mapped_column(String(200), nullable=True)
    segment: Mapped[str | None] = mapped_column(String(100), nullable=True)
    geo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    signals_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    sources_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    story_items: Mapped[list["StoryItem"]] = relationship(back_populates="story")
    opportunities: Mapped[list["Opportunity"]] = relationship(back_populates="story")

    __table_args__ = (
        Index("ix_stories_story_key", "story_key"),
        Index("ix_stories_signals_sources", "signals_count", "sources_count"),
    )


class StoryItem(Base):
    """Junction table linking stories to raw items."""
    __tablename__ = "story_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    story_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stories.id"), nullable=False
    )
    raw_item_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("raw_items.id"), nullable=False
    )

    # Relationships
    story: Mapped["Story"] = relationship(back_populates="story_items")
    raw_item: Mapped["RawItem"] = relationship(back_populates="story_items")

    __table_args__ = (
        UniqueConstraint("story_id", "raw_item_id", name="uq_story_raw_item"),
    )


class Opportunity(Base):
    """Business opportunity derived from a story."""
    __tablename__ = "opportunities"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    story_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stories.id"), nullable=False
    )
    
    # Descriptive fields
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    problem: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_solution: Mapped[str] = mapped_column(Text, nullable=False)
    target_segment: Mapped[str] = mapped_column(String(200), nullable=False)
    geo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    
    # Category (8 types)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    
    # Scoring
    score_speed: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    score_complexity: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    score_market_size: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    score_risk: Mapped[int] = mapped_column(Integer, default=3, nullable=False)
    score_support: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    score_total: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    
    # Status
    status: Mapped[str] = mapped_column(String(20), default="new", nullable=False)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    story: Mapped["Story"] = relationship(back_populates="opportunities")
    spec: Mapped["Spec | None"] = relationship(back_populates="opportunity", uselist=False)
    outcome: Mapped["Outcome | None"] = relationship(back_populates="opportunity", uselist=False)

    __table_args__ = (
        Index("ix_opportunities_category", "category"),
        Index("ix_opportunities_score_total", "score_total"),
        Index("ix_opportunities_created_at", "created_at"),
        Index("ix_opportunities_status", "status"),
    )


class Spec(Base):
    """Generated specification/TZ for an opportunity."""
    __tablename__ = "specs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    opportunity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("opportunities.id"), unique=True, nullable=False
    )
    
    # Spec content
    problem: Mapped[str] = mapped_column(Text, nullable=False)
    solution_idea: Mapped[str] = mapped_column(Text, nullable=False)
    target_user: Mapped[str] = mapped_column(Text, nullable=False)
    mvp_scope: Mapped[str] = mapped_column(Text, nullable=False)
    tech_stack_hint: Mapped[str] = mapped_column(Text, nullable=False)
    success_metrics: Mapped[str] = mapped_column(Text, nullable=False)
    risks: Mapped[str] = mapped_column(Text, nullable=False)
    gtm_plan: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Timestamp
    generated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Relationships
    opportunity: Mapped["Opportunity"] = relationship(back_populates="spec")


class Outcome(Base):
    """Feedback loop - team decisions and results for opportunities."""
    __tablename__ = "outcomes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    opportunity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("opportunities.id"), unique=True, nullable=False
    )
    
    # Decision
    decision: Mapped[str] = mapped_column(String(20), nullable=False)  # launched, skipped, rejected
    
    # Results (filled later)
    got_traction: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    revenue: Mapped[float | None] = mapped_column(Float, nullable=True)
    users_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    # Timestamps
    decided_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Relationships
    opportunity: Mapped["Opportunity"] = relationship(back_populates="outcome")
