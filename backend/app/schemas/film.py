import uuid
from pydantic import BaseModel, ConfigDict
from typing import Optional


class FilmBase(BaseModel):
    tmdb_id: int
    title: str
    original_title: Optional[str] = None
    overview: Optional[str] = None
    poster_path: Optional[str] = None
    backdrop_path: Optional[str] = None
    release_date: Optional[str] = None
    runtime: Optional[int] = None
    director: Optional[str] = None
    genres: Optional[list[str]] = None
    language: Optional[str] = None
    cast_summary: Optional[str] = None
    keywords: Optional[list[str]] = None


class FilmCreate(FilmBase):
    pass


class FilmRead(FilmBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    entry_count: int = 0
    poster_url: Optional[str] = None


class FilmSearchResult(BaseModel):
    tmdb_id: int
    title: str
    original_title: Optional[str] = None
    overview: Optional[str] = None
    poster_path: Optional[str] = None
    poster_url: Optional[str] = None
    release_date: Optional[str] = None
    release_year: Optional[str] = None
    director: Optional[str] = None
    genres: Optional[list[str]] = None
    language: Optional[str] = None
    runtime: Optional[int] = None
    is_saved: bool = False
    saved_film_id: Optional[uuid.UUID] = None


class SemanticSearchResult(FilmSearchResult):
    """A film from the local index, ranked by cosine similarity to the query."""

    score: float


class SemanticIndexStats(BaseModel):
    films_indexed: int
    model: str
    dimensions: int
    index: str
