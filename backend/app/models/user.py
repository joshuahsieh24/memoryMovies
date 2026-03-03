import uuid
from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import mapped_column, Mapped, relationship
from .base import Base, TimestampMixin


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True, default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(100))

    diary_entries = relationship("DiaryEntry", back_populates="user", cascade="all, delete-orphan")
    life_chapters = relationship("LifeChapter", back_populates="user", cascade="all, delete-orphan")
    tags = relationship("Tag", back_populates="user", cascade="all, delete-orphan")
    analysis_snapshots = relationship("AnalysisSnapshot", back_populates="user", cascade="all, delete-orphan")
    resurfaced_memories = relationship("ResurfacedMemory", back_populates="user", cascade="all, delete-orphan")
    user_films = relationship("UserFilm", back_populates="user", cascade="all, delete-orphan")
