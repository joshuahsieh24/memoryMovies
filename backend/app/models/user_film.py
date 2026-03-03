import uuid
from sqlalchemy import ForeignKey, DateTime, func
from sqlalchemy.orm import mapped_column, Mapped, relationship
from .base import Base


class UserFilm(Base):
    __tablename__ = "user_films"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    film_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("films.id", ondelete="CASCADE"), primary_key=True)
    saved_at: Mapped[str] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    film = relationship("Film", back_populates="user_films")
    user = relationship("User", back_populates="user_films")
