import uuid
from datetime import timezone
from sqlalchemy.orm import Session
from ..repositories.analysis import AnalysisRepository
from ..repositories.diary import DiaryRepository
from ..repositories.film import FilmRepository
from ..schemas.analysis import MemoryLaneRead, MemoryLaneModuleRead, ResurfacedMemoryRead
from ..services.film import poster_url

MODULE_META = {
    "this_week_past_years": {
        "title": "This week, past years",
        "subtitle": "Films you watched around this time before.",
    },
    "films_that_stayed": {
        "title": "Films that stayed",
        "subtitle": "What left something behind.",
    },
    "echoes_across_years": {
        "title": "Echoes across years",
        "subtitle": "An earlier entry that feels related to something recent.",
    },
    "seasons_of_taste": {
        "title": "This season, another year",
        "subtitle": None,
    },
    "forgotten_but_meaningful": {
        "title": "Quiet but not gone",
        "subtitle": "Films you wrote about and haven't returned to.",
    },
}


def _utc(dt):
    if dt is None:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


class MemoryLaneService:
    def __init__(self, db: Session):
        self.analysis_repo = AnalysisRepository(db)
        self.film_repo = FilmRepository(db)
        self.diary_repo = DiaryRepository(db)
        self.db = db

    def get_memory_lane(self, user_id: uuid.UUID) -> MemoryLaneRead:
        raw_memories = self.analysis_repo.get_resurfaced_memories(user_id)
        entries = self.diary_repo.list_for_user(user_id, limit=500)

        # Stale when entries exist but no memories yet, or when an entry was
        # modified after the last pipeline run (memories were last created).
        is_stale = False
        if entries:
            try:
                latest_entry_update = max(
                    _utc(e.updated_at) for e in entries if e.updated_at
                )
                if not raw_memories:
                    is_stale = True
                else:
                    latest_memory_ts = max(
                        _utc(m.created_at) for m in raw_memories if m.created_at
                    )
                    is_stale = latest_entry_update > latest_memory_ts
            except Exception:
                pass

        # Group by module_key
        grouped: dict[str, list] = {}
        for m in raw_memories:
            key = m.module_key or m.reason_type
            grouped.setdefault(key, []).append(m)

        modules = []
        for key, meta in MODULE_META.items():
            memories_for_module = grouped.get(key, [])
            if not memories_for_module:
                continue

            memory_reads = []
            for m in memories_for_module:
                film = self.film_repo.get_by_id(m.film_id) if m.film_id else None
                entry_excerpt = None
                watched_on = None

                if m.diary_entry:
                    parts = [p for p in [m.diary_entry.short_note, m.diary_entry.what_stayed_with_you] if p]
                    entry_excerpt = parts[0][:160] if parts else None
                    watched_on = m.diary_entry.watched_on

                memory_reads.append(ResurfacedMemoryRead(
                    id=m.id,
                    film_id=m.film_id,
                    diary_entry_id=m.diary_entry_id,
                    reason_type=m.reason_type,
                    module_key=key,
                    display_text=m.display_text,
                    context_label=m.context_label,
                    film_title=film.title if film else None,
                    film_poster_url=poster_url(film.poster_path) if film else None,
                    film_year=(film.release_date or "")[:4] or None if film else None,
                    entry_excerpt=entry_excerpt,
                    watched_on=watched_on,
                ))

            modules.append(MemoryLaneModuleRead(
                key=key,
                title=meta["title"],
                subtitle=meta.get("subtitle"),
                memories=memory_reads,
            ))

        return MemoryLaneRead(modules=modules, is_stale=is_stale)
