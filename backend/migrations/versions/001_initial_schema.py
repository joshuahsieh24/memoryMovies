"""Initial schema

Revision ID: 001
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, ARRAY
import uuid

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable pgvector extension
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')

    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("email", sa.String(255), unique=True, nullable=False),
        sa.Column("display_name", sa.String(100)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "films",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("tmdb_id", sa.Integer, unique=True, nullable=False, index=True),
        sa.Column("title", sa.String(500), nullable=False),
        sa.Column("original_title", sa.String(500)),
        sa.Column("overview", sa.Text),
        sa.Column("poster_path", sa.String(255)),
        sa.Column("backdrop_path", sa.String(255)),
        sa.Column("release_date", sa.String(10)),
        sa.Column("runtime", sa.Integer),
        sa.Column("director", sa.String(255)),
        sa.Column("genres", ARRAY(sa.String)),
        sa.Column("language", sa.String(10)),
        sa.Column("cast_summary", sa.Text),
        sa.Column("keywords", ARRAY(sa.String)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "life_chapters",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("start_date", sa.String(10)),
        sa.Column("end_date", sa.String(10)),
        sa.Column("description", sa.Text),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "diary_entries",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("film_id", UUID(as_uuid=True), sa.ForeignKey("films.id", ondelete="CASCADE"), nullable=False),
        sa.Column("life_chapter_id", UUID(as_uuid=True), sa.ForeignKey("life_chapters.id", ondelete="SET NULL")),
        sa.Column("watched_on", sa.String(10), nullable=False),
        sa.Column("short_note", sa.Text),
        sa.Column("reflection_text", sa.Text),
        sa.Column("what_stayed_with_you", sa.Text),
        sa.Column("why_now", sa.Text),
        sa.Column("watched_with", sa.String(255)),
        sa.Column("location_note", sa.String(255)),
        sa.Column("rating", sa.Numeric(3, 1)),
        sa.Column("rewatch_number", sa.Integer, nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.CheckConstraint("rating >= 0 AND rating <= 10", name="rating_range"),
        sa.CheckConstraint("rewatch_number >= 1", name="rewatch_positive"),
    )
    op.create_index("ix_diary_entries_user_id", "diary_entries", ["user_id"])
    op.create_index("ix_diary_entries_film_id", "diary_entries", ["film_id"])
    op.create_index("ix_diary_entries_watched_on", "diary_entries", ["watched_on"])

    op.create_table(
        "tags",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(50), nullable=False),
        sa.UniqueConstraint("user_id", "name", name="uq_user_tag"),
    )

    op.create_table(
        "diary_entry_tags",
        sa.Column("diary_entry_id", UUID(as_uuid=True), sa.ForeignKey("diary_entries.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("tag_id", UUID(as_uuid=True), sa.ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
    )

    op.create_table(
        "entry_embeddings",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("diary_entry_id", UUID(as_uuid=True), sa.ForeignKey("diary_entries.id", ondelete="CASCADE"), unique=True, nullable=False),
        sa.Column("embedding", sa.Text),  # stored as pgvector — type adjusted via raw SQL below
        sa.Column("model_version", sa.String(100)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    # Replace Text column with actual vector(384)
    op.execute("ALTER TABLE entry_embeddings ALTER COLUMN embedding TYPE vector(384) USING NULL")

    op.create_table(
        "extracted_themes",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("theme_name", sa.String(100), nullable=False),
        sa.Column("score", sa.Float),
        sa.Column("evidence_entry_ids", sa.JSON),
        sa.Column("evidence_film_titles", sa.JSON),
        sa.Column("evidence_snippets", sa.JSON),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    op.create_table(
        "analysis_snapshots",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("entry_count", sa.Integer),
        sa.Column("recurring_themes_json", sa.JSON),
        sa.Column("emotional_patterns_json", sa.JSON),
        sa.Column("taste_clusters_json", sa.JSON),
        sa.Column("taste_shift_summary", sa.Text),
        sa.Column("personal_read_json", sa.JSON),
        sa.Column("memory_lane_summary_json", sa.JSON),
    )

    op.create_table(
        "resurfaced_memories",
        sa.Column("id", UUID(as_uuid=True), primary_key=True, default=uuid.uuid4),
        sa.Column("user_id", UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("film_id", UUID(as_uuid=True), sa.ForeignKey("films.id", ondelete="SET NULL")),
        sa.Column("diary_entry_id", UUID(as_uuid=True), sa.ForeignKey("diary_entries.id", ondelete="SET NULL")),
        sa.Column("reason_type", sa.String(50), nullable=False),
        sa.Column("module_key", sa.String(50)),
        sa.Column("display_text", sa.Text, nullable=False),
        sa.Column("context_label", sa.String(100)),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("resurfaced_memories")
    op.drop_table("analysis_snapshots")
    op.drop_table("extracted_themes")
    op.drop_table("entry_embeddings")
    op.drop_table("diary_entry_tags")
    op.drop_table("tags")
    op.drop_table("diary_entries")
    op.drop_table("life_chapters")
    op.drop_table("films")
    op.drop_table("users")
