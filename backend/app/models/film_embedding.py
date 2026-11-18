import uuid
from sqlalchemy import String, ForeignKey, DateTime, func
from sqlalchemy.orm import mapped_column, Mapped
from pgvector.sqlalchemy import Vector
from .base import Base


class FilmEmbedding(Base):
    """
    384-dim embedding of a film's title, genres and overview.

    Kept apart from `films` so the catalogue row stays plain metadata. The
    HNSW index over `embedding` (cosine distance) is created in migration 003.
    """

    __tablename__ = "film_embeddings"

    film_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("films.id", ondelete="CASCADE"), primary_key=True
    )
    embedding: Mapped[list[float]] = mapped_column(Vector(384), nullable=False)
    model_version: Mapped[str] = mapped_column(String(100), nullable=False)
    created_at: Mapped[str] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
