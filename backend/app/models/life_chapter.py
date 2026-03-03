import uuid
from sqlalchemy import String, Text, Date, ForeignKey
from sqlalchemy.orm import mapped_column, Mapped, relationship
from .base import Base, TimestampMixin


class LifeChapter(Base, TimestampMixin):
    __tablename__ = "life_chapters"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    start_date: Mapped[str | None] = mapped_column(String(10))
    end_date: Mapped[str | None] = mapped_column(String(10))
    description: Mapped[str | None] = mapped_column(Text)

    user = relationship("User", back_populates="life_chapters")
    diary_entries = relationship("DiaryEntry", back_populates="life_chapter")
