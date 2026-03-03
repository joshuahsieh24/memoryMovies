import uuid
from pydantic import BaseModel, ConfigDict, field_validator
from typing import Optional
from .film import FilmRead


class TagRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str


class LifeChapterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None


class LifeChapterCreate(BaseModel):
    name: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None


class DiaryEntryCreate(BaseModel):
    film_id: uuid.UUID
    watched_on: str
    short_note: Optional[str] = None
    reflection_text: Optional[str] = None
    what_stayed_with_you: Optional[str] = None
    why_now: Optional[str] = None
    watched_with: Optional[str] = None
    location_note: Optional[str] = None
    life_chapter_id: Optional[uuid.UUID] = None
    rating: Optional[float] = None
    rewatch_number: int = 1
    tag_names: list[str] = []

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and not (0 <= v <= 10):
            raise ValueError("Rating must be between 0 and 10")
        return v


class DiaryEntryUpdate(BaseModel):
    watched_on: Optional[str] = None
    short_note: Optional[str] = None
    reflection_text: Optional[str] = None
    what_stayed_with_you: Optional[str] = None
    why_now: Optional[str] = None
    watched_with: Optional[str] = None
    location_note: Optional[str] = None
    life_chapter_id: Optional[uuid.UUID] = None
    rating: Optional[float] = None
    tag_names: Optional[list[str]] = None


class DiaryEntryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    film_id: uuid.UUID
    watched_on: str
    short_note: Optional[str] = None
    reflection_text: Optional[str] = None
    what_stayed_with_you: Optional[str] = None
    why_now: Optional[str] = None
    watched_with: Optional[str] = None
    location_note: Optional[str] = None
    life_chapter_id: Optional[uuid.UUID] = None
    life_chapter: Optional[LifeChapterRead] = None
    rating: Optional[float] = None
    rewatch_number: int
    tags: list[TagRead] = []
    created_at: str = ""


class DiaryEntryWithFilm(DiaryEntryRead):
    film: Optional[FilmRead] = None
