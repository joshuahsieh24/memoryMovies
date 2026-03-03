import uuid
from sqlalchemy import String, Text, Integer, Numeric, ForeignKey, CheckConstraint
from sqlalchemy.orm import mapped_column, Mapped, relationship
from .base import Base, TimestampMixin


class DiaryEntry(Base, TimestampMixin):
    __tablename__ = "diary_entries"
    __table_args__ = (
        CheckConstraint("rating >= 0 AND rating <= 10", name="rating_range"),
        CheckConstraint("rewatch_number >= 1", name="rewatch_positive"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    film_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("films.id", ondelete="CASCADE"), nullable=False)
    life_chapter_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("life_chapters.id", ondelete="SET NULL"))

    watched_on: Mapped[str] = mapped_column(String(10), nullable=False)
    short_note: Mapped[str | None] = mapped_column(Text)
    reflection_text: Mapped[str | None] = mapped_column(Text)
    what_stayed_with_you: Mapped[str | None] = mapped_column(Text)
    why_now: Mapped[str | None] = mapped_column(Text)
    watched_with: Mapped[str | None] = mapped_column(String(255))
    location_note: Mapped[str | None] = mapped_column(String(255))
    rating: Mapped[float | None] = mapped_column(Numeric(3, 1))
    rewatch_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    user = relationship("User", back_populates="diary_entries")
    film = relationship("Film", back_populates="diary_entries")
    life_chapter = relationship("LifeChapter", back_populates="diary_entries")
    entry_tags = relationship("DiaryEntryTag", back_populates="diary_entry", cascade="all, delete-orphan")
    embedding = relationship("EntryEmbedding", back_populates="diary_entry", uselist=False, cascade="all, delete-orphan")
    resurfaced_memories = relationship("ResurfacedMemory", back_populates="diary_entry")


class DiaryEntryTag(Base):
    __tablename__ = "diary_entry_tags"

    diary_entry_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("diary_entries.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True
    )

    diary_entry = relationship("DiaryEntry", back_populates="entry_tags")
    tag = relationship("Tag", back_populates="diary_entry_tags")
