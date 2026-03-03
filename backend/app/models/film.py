import uuid
from sqlalchemy import String, Text, Integer, Date, ARRAY
from sqlalchemy.orm import mapped_column, Mapped, relationship
from .base import Base, TimestampMixin


class Film(Base, TimestampMixin):
    __tablename__ = "films"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    tmdb_id: Mapped[int] = mapped_column(Integer, unique=True, nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    original_title: Mapped[str | None] = mapped_column(String(500))
    overview: Mapped[str | None] = mapped_column(Text)
    poster_path: Mapped[str | None] = mapped_column(String(255))
    backdrop_path: Mapped[str | None] = mapped_column(String(255))
    release_date: Mapped[str | None] = mapped_column(String(10))
    runtime: Mapped[int | None] = mapped_column(Integer)
    director: Mapped[str | None] = mapped_column(String(255))
    genres: Mapped[list[str] | None] = mapped_column(ARRAY(String))
    language: Mapped[str | None] = mapped_column(String(10))
    cast_summary: Mapped[str | None] = mapped_column(Text)
    keywords: Mapped[list[str] | None] = mapped_column(ARRAY(String))

    diary_entries = relationship("DiaryEntry", back_populates="film")
    resurfaced_memories = relationship("ResurfacedMemory", back_populates="film")
    user_films = relationship("UserFilm", back_populates="film")
