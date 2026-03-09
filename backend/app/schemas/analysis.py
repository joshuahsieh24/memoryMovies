import uuid
from pydantic import BaseModel
from typing import Optional, Any


class ThemeRead(BaseModel):
    name: str
    score: float
    evidence_film_titles: list[str] = []
    evidence_snippets: list[str] = []


class TasteClusterRead(BaseModel):
    label: str
    film_titles: list[str] = []
    entry_count: int = 0
    description: Optional[str] = None


class PersonalReadRead(BaseModel):
    summary: str
    supporting_films: list[str] = []
    confidence: str  # "grounded" | "inferred"


class AnalysisSnapshotRead(BaseModel):
    id: uuid.UUID
    generated_at: str
    entry_count: int
    recurring_themes: list[ThemeRead] = []
    taste_clusters: list[TasteClusterRead] = []
    taste_shift_summary: Optional[str] = None
    personal_read: Optional[PersonalReadRead] = None
    is_stale: bool = False


class ResurfacedMemoryRead(BaseModel):
    id: uuid.UUID
    film_id: Optional[uuid.UUID] = None
    diary_entry_id: Optional[uuid.UUID] = None
    reason_type: str
    module_key: Optional[str] = None
    display_text: str
    context_label: Optional[str] = None
    film_title: Optional[str] = None
    film_poster_url: Optional[str] = None
    film_year: Optional[str] = None
    entry_excerpt: Optional[str] = None
    watched_on: Optional[str] = None


class MemoryLaneModuleRead(BaseModel):
    key: str
    title: str
    subtitle: Optional[str] = None
    memories: list[ResurfacedMemoryRead] = []


class MemoryLaneRead(BaseModel):
    modules: list[MemoryLaneModuleRead] = []
    generated_at: Optional[str] = None
    is_stale: bool = False
