"""initial_schema

Revision ID: acd48e3321ca
Revises:
Create Date: 2026-04-30

"""
from collections.abc import Sequence
from typing import Union

import sqlalchemy as sa
from alembic import op

revision: str = "acd48e3321ca"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "newssource",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("url", sa.String(), nullable=False),
        sa.Column("source_type", sa.String(), nullable=False, server_default="rss"),
        sa.Column("category", sa.String(), nullable=False),
        sa.Column("reliability_score", sa.Float(), nullable=False, server_default="0.8"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="1"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "article",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("source_id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("url", sa.String(), nullable=False),
        sa.Column("content", sa.String(), nullable=True),
        sa.Column("published_at", sa.DateTime(), nullable=True),
        sa.Column("fetched_at", sa.DateTime(), nullable=False),
        sa.Column("category", sa.String(), nullable=False),
        sa.Column("content_hash", sa.String(), nullable=False, server_default=""),
        sa.Column("story_group_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["source_id"], ["newssource.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "story",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("category", sa.String(), nullable=False),
        sa.Column("rank_score", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("neutral_headline", sa.String(), nullable=False, server_default=""),
        sa.Column("summary", sa.String(), nullable=False, server_default=""),
        sa.Column("why_it_matters", sa.String(), nullable=False, server_default=""),
        sa.Column("key_facts", sa.String(), nullable=False, server_default=""),
        sa.Column("sources_json", sa.String(), nullable=False, server_default=""),
        sa.Column("confidence_level", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("bias_warning", sa.String(), nullable=True),
        sa.Column("sensitive_topic", sa.Boolean(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "briefing",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("run_at", sa.DateTime(), nullable=False),
        sa.Column("story_ids_json", sa.String(), nullable=False, server_default=""),
        sa.Column("status", sa.String(), nullable=False, server_default="draft"),
        sa.Column("approved_by", sa.String(), nullable=True),
        sa.Column("approved_at", sa.DateTime(), nullable=True),
        sa.Column("rejection_reason", sa.String(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "carouseldraft",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("briefing_id", sa.Integer(), nullable=False),
        sa.Column("story_id", sa.Integer(), nullable=False),
        sa.Column("cover_slide", sa.String(), nullable=False, server_default=""),
        sa.Column("slides_json", sa.String(), nullable=False, server_default=""),
        sa.Column("caption", sa.String(), nullable=False, server_default=""),
        sa.Column("hashtags", sa.String(), nullable=False, server_default=""),
        sa.Column("export_path", sa.String(), nullable=True),
        sa.Column("wp_draft_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["briefing_id"], ["briefing.id"]),
        sa.ForeignKeyConstraint(["story_id"], ["story.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("carouseldraft")
    op.drop_table("briefing")
    op.drop_table("story")
    op.drop_table("article")
    op.drop_table("newssource")
