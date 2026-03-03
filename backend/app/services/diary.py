import uuid
from sqlalchemy.orm import Session
from ..repositories.diary import DiaryRepository
from ..repositories.film import FilmRepository
from ..models.diary_entry import DiaryEntry, DiaryEntryTag
from ..schemas.diary import DiaryEntryCreate, DiaryEntryUpdate, DiaryEntryRead, DiaryEntryWithFilm, TagRead, LifeChapterRead
from ..schemas.film import FilmRead
from ..services.film import poster_url
from typing import Optional
from fastapi import HTTPException


class DiaryService:
    def __init__(self, db: Session):
        self.repo = DiaryRepository(db)
        self.film_repo = FilmRepository(db)
        self.db = db

    def create_entry(self, user_id: uuid.UUID, data: DiaryEntryCreate) -> DiaryEntryRead:
        film = self.film_repo.get_by_id(data.film_id)
        if not film:
            raise HTTPException(status_code=404, detail="Film not found")
        entry = self.repo.create(user_id, data)
        self.db.commit()
        self.db.refresh(entry)
        return self._to_read(entry)

    def update_entry(self, entry_id: uuid.UUID, user_id: uuid.UUID, data: DiaryEntryUpdate) -> DiaryEntryRead:
        entry = self.repo.get_by_id(entry_id, user_id)
        if not entry:
            raise HTTPException(status_code=404, detail="Entry not found")
        updated = self.repo.update(entry, data)
        self.db.commit()
        self.db.refresh(updated)
        return self._to_read(updated)

    def delete_entry(self, entry_id: uuid.UUID, user_id: uuid.UUID) -> None:
        entry = self.repo.get_by_id(entry_id, user_id)
        if not entry:
            raise HTTPException(status_code=404, detail="Entry not found")
        self.repo.delete(entry)
        self.db.commit()

    def get_entry(self, entry_id: uuid.UUID, user_id: uuid.UUID) -> DiaryEntryWithFilm:
        entry = self.repo.get_by_id(entry_id, user_id)
        if not entry:
            raise HTTPException(status_code=404, detail="Entry not found")
        return self._to_read_with_film(entry)

    def list_for_film(self, film_id: uuid.UUID, user_id: uuid.UUID) -> list[DiaryEntryRead]:
        entries = self.repo.list_for_film(film_id, user_id)
        return [self._to_read(e) for e in entries]

    def list_recent(self, user_id: uuid.UUID) -> list[DiaryEntryWithFilm]:
        entries = self.repo.list_for_user(user_id)
        return [self._to_read_with_film(e) for e in entries]

    def get_tags(self, user_id: uuid.UUID) -> list[TagRead]:
        tags = self.repo.get_all_tags_for_user(user_id)
        return [TagRead(id=t.id, name=t.name) for t in tags]

    def get_life_chapters(self, user_id: uuid.UUID) -> list[LifeChapterRead]:
        chapters = self.repo.get_life_chapters_for_user(user_id)
        return [LifeChapterRead(id=c.id, name=c.name, start_date=c.start_date, end_date=c.end_date) for c in chapters]

    def _to_read(self, entry: DiaryEntry) -> DiaryEntryRead:
        tags = [TagRead(id=et.tag.id, name=et.tag.name) for et in entry.entry_tags if et.tag]
        chapter = None
        if entry.life_chapter:
            chapter = LifeChapterRead(
                id=entry.life_chapter.id,
                name=entry.life_chapter.name,
                start_date=entry.life_chapter.start_date,
                end_date=entry.life_chapter.end_date,
            )
        return DiaryEntryRead(
            id=entry.id,
            film_id=entry.film_id,
            watched_on=entry.watched_on,
            short_note=entry.short_note,
            reflection_text=entry.reflection_text,
            what_stayed_with_you=entry.what_stayed_with_you,
            why_now=entry.why_now,
            watched_with=entry.watched_with,
            location_note=entry.location_note,
            life_chapter_id=entry.life_chapter_id,
            life_chapter=chapter,
            rating=float(entry.rating) if entry.rating is not None else None,
            rewatch_number=entry.rewatch_number,
            tags=tags,
            created_at=str(entry.created_at) if entry.created_at else "",
        )

    def _to_read_with_film(self, entry: DiaryEntry) -> DiaryEntryWithFilm:
        base = self._to_read(entry)
        film_read = None
        if entry.film:
            film_read = FilmRead(
                id=entry.film.id,
                tmdb_id=entry.film.tmdb_id,
                title=entry.film.title,
                original_title=entry.film.original_title,
                overview=entry.film.overview,
                poster_path=entry.film.poster_path,
                backdrop_path=entry.film.backdrop_path,
                release_date=entry.film.release_date,
                runtime=entry.film.runtime,
                director=entry.film.director,
                genres=entry.film.genres,
                language=entry.film.language,
                cast_summary=entry.film.cast_summary,
                keywords=entry.film.keywords,
                entry_count=0,
                poster_url=poster_url(entry.film.poster_path),
            )
        return DiaryEntryWithFilm(**base.model_dump(), film=film_read)
