import uuid
from sqlalchemy import String, Text, Integer, ForeignKey, JSON, Float, DateTime, func
from sqlalchemy.orm import mapped_column, Mapped, relationship
from pgvector.sqlalchemy import Vector
from .base import Base


class EntryEmbedding(Base):
    __tablename__ = "entry_embeddings"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    diary_entry_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("diary_entries.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384))
    model_version: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())

    diary_entry = relationship("DiaryEntry", back_populates="embedding")


class ExtractedTheme(Base):
    __tablename__ = "extracted_themes"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    theme_name: Mapped[str] = mapped_column(String(100), nullable=False)
    score: Mapped[float | None] = mapped_column(Float)
    evidence_entry_ids: Mapped[list | None] = mapped_column(JSON)
    evidence_film_titles: Mapped[list | None] = mapped_column(JSON)
    evidence_snippets: Mapped[list | None] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AnalysisSnapshot(Base):
    __tablename__ = "analysis_snapshots"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    generated_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())
    entry_count: Mapped[int | None] = mapped_column(Integer)
    recurring_themes_json: Mapped[dict | None] = mapped_column(JSON)
    emotional_patterns_json: Mapped[dict | None] = mapped_column(JSON)
    taste_clusters_json: Mapped[dict | None] = mapped_column(JSON)
    taste_shift_summary: Mapped[str | None] = mapped_column(Text)
    personal_read_json: Mapped[dict | None] = mapped_column(JSON)
    memory_lane_summary_json: Mapped[dict | None] = mapped_column(JSON)

    user = relationship("User", back_populates="analysis_snapshots")


class ResurfacedMemory(Base):
    __tablename__ = "resurfaced_memories"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    film_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("films.id", ondelete="SET NULL"))
    diary_entry_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("diary_entries.id", ondelete="SET NULL"))
    reason_type: Mapped[str] = mapped_column(String(50), nullable=False)
    module_key: Mapped[str | None] = mapped_column(String(50))
    display_text: Mapped[str] = mapped_column(Text, nullable=False)
    context_label: Mapped[str | None] = mapped_column(String(100))
    created_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="resurfaced_memories")
    film = relationship("Film", back_populates="resurfaced_memories")
    diary_entry = relationship("DiaryEntry", back_populates="resurfaced_memories")
