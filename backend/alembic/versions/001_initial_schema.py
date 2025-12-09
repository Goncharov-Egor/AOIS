"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Sources table
    op.create_table(
        'sources',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('type', sa.String(length=50), nullable=False),
        sa.Column('config', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )

    # Raw items table
    op.create_table(
        'raw_items',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('external_id', sa.String(length=255), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('url', sa.String(length=2000), nullable=True),
        sa.Column('published_at', sa.DateTime(), nullable=True),
        sa.Column('ingested_at', sa.DateTime(), nullable=False),
        sa.Column('language', sa.String(length=10), nullable=True),
        sa.Column('meta', sa.JSON(), nullable=True),
        sa.Column('processed', sa.Boolean(), nullable=False, default=False),
        sa.ForeignKeyConstraint(['source_id'], ['sources.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('source_id', 'external_id', name='uq_source_external_id')
    )
    op.create_index('ix_raw_items_processed', 'raw_items', ['processed'])
    op.create_index('ix_raw_items_ingested_at', 'raw_items', ['ingested_at'])

    # Stories table
    op.create_table(
        'stories',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('story_key', sa.String(length=200), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('main_entity', sa.String(length=200), nullable=True),
        sa.Column('segment', sa.String(length=100), nullable=True),
        sa.Column('geo', sa.String(length=50), nullable=True),
        sa.Column('first_seen_at', sa.DateTime(), nullable=False),
        sa.Column('last_seen_at', sa.DateTime(), nullable=False),
        sa.Column('signals_count', sa.Integer(), nullable=False, default=1),
        sa.Column('sources_count', sa.Integer(), nullable=False, default=1),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('story_key')
    )
    op.create_index('ix_stories_story_key', 'stories', ['story_key'])
    op.create_index('ix_stories_signals_sources', 'stories', ['signals_count', 'sources_count'])

    # Story items junction table
    op.create_table(
        'story_items',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('story_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('raw_item_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.ForeignKeyConstraint(['story_id'], ['stories.id']),
        sa.ForeignKeyConstraint(['raw_item_id'], ['raw_items.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('story_id', 'raw_item_id', name='uq_story_raw_item')
    )

    # Opportunities table
    op.create_table(
        'opportunities',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('story_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('problem', sa.Text(), nullable=False),
        sa.Column('suggested_solution', sa.Text(), nullable=False),
        sa.Column('target_segment', sa.String(length=200), nullable=False),
        sa.Column('geo', sa.String(length=50), nullable=True),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('score_speed', sa.Integer(), nullable=False, default=3),
        sa.Column('score_complexity', sa.Integer(), nullable=False, default=3),
        sa.Column('score_market_size', sa.Integer(), nullable=False, default=3),
        sa.Column('score_risk', sa.Integer(), nullable=False, default=3),
        sa.Column('score_support', sa.Integer(), nullable=False, default=1),
        sa.Column('score_total', sa.Float(), nullable=False, default=0.0),
        sa.Column('status', sa.String(length=20), nullable=False, default='new'),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['story_id'], ['stories.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_opportunities_category', 'opportunities', ['category'])
    op.create_index('ix_opportunities_score_total', 'opportunities', ['score_total'])
    op.create_index('ix_opportunities_created_at', 'opportunities', ['created_at'])
    op.create_index('ix_opportunities_status', 'opportunities', ['status'])

    # Specs table
    op.create_table(
        'specs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('problem', sa.Text(), nullable=False),
        sa.Column('solution_idea', sa.Text(), nullable=False),
        sa.Column('target_user', sa.Text(), nullable=False),
        sa.Column('mvp_scope', sa.Text(), nullable=False),
        sa.Column('tech_stack_hint', sa.Text(), nullable=False),
        sa.Column('success_metrics', sa.Text(), nullable=False),
        sa.Column('risks', sa.Text(), nullable=False),
        sa.Column('gtm_plan', sa.Text(), nullable=False),
        sa.Column('generated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['opportunity_id'], ['opportunities.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('opportunity_id')
    )

    # Outcomes table (feedback loop)
    op.create_table(
        'outcomes',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('decision', sa.String(length=20), nullable=False),
        sa.Column('got_traction', sa.Boolean(), nullable=True),
        sa.Column('revenue', sa.Float(), nullable=True),
        sa.Column('users_count', sa.Integer(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('decided_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['opportunity_id'], ['opportunities.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('opportunity_id')
    )


def downgrade() -> None:
    op.drop_table('outcomes')
    op.drop_table('specs')
    op.drop_table('opportunities')
    op.drop_table('story_items')
    op.drop_table('stories')
    op.drop_table('raw_items')
    op.drop_table('sources')
