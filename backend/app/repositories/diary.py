import uuid
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select, func
from ..models.diary_entry import DiaryEntry, DiaryEntryTag
from ..models.tag import Tag
from ..models.film import Film
from ..schemas.diary import DiaryEntryCreate, DiaryEntryUpdate
from typing import Optional


class DiaryRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, entry_id: uuid.UUID, user_id: uuid.UUID) -> Optional[DiaryEntry]:
        return self.db.execute(
            select(DiaryEntry)
            .options(
                joinedload(DiaryEntry.film),
                joinedload(DiaryEntry.entry_tags).joinedload(DiaryEntryTag.tag),
                joinedload(DiaryEntry.life_chapter),
            )
            .where(DiaryEntry.id == entry_id, DiaryEntry.user_id == user_id)
        ).unique().scalar_one_or_none()

    def list_for_film(self, film_id: uuid.UUID, user_id: uuid.UUID) -> list[DiaryEntry]:
        return list(
            self.db.execute(
                select(DiaryEntry)
                .options(
                    joinedload(DiaryEntry.entry_tags).joinedload(DiaryEntryTag.tag),
                    joinedload(DiaryEntry.life_chapter),
                )
                .where(DiaryEntry.film_id == film_id, DiaryEntry.user_id == user_id)
                .order_by(DiaryEntry.watched_on.asc())
            ).unique().scalars().all()
        )

    def list_for_user(self, user_id: uuid.UUID, limit: int = 500) -> list[DiaryEntry]:
        return list(
            self.db.execute(
                select(DiaryEntry)
                .options(
                    joinedload(DiaryEntry.film),
                    joinedload(DiaryEntry.entry_tags).joinedload(DiaryEntryTag.tag),
                )
                .where(DiaryEntry.user_id == user_id)
                .order_by(DiaryEntry.watched_on.desc())
                .limit(limit)
            ).unique().scalars().all()
        )

    def create(self, user_id: uuid.UUID, data: DiaryEntryCreate) -> DiaryEntry:
        entry = DiaryEntry(
            user_id=user_id,
            film_id=data.film_id,
            watched_on=data.watched_on,
            short_note=data.short_note,
            reflection_text=data.reflection_text,
            what_stayed_with_you=data.what_stayed_with_you,
            why_now=data.why_now,
            watched_with=data.watched_with,
            location_note=data.location_note,
            life_chapter_id=data.life_chapter_id,
            rating=data.rating,
            rewatch_number=data.rewatch_number,
        )
        self.db.add(entry)
        self.db.flush()
        self._sync_tags(entry, user_id, data.tag_names)
        self.db.flush()
        return entry

    def update(self, entry: DiaryEntry, data: DiaryEntryUpdate) -> DiaryEntry:
        for field, value in data.model_dump(exclude_none=True, exclude={"tag_names"}).items():
            setattr(entry, field, value)
        if data.tag_names is not None:
            self._sync_tags(entry, entry.user_id, data.tag_names)
        self.db.flush()
        return entry

    def delete(self, entry: DiaryEntry) -> None:
        self.db.delete(entry)
        self.db.flush()

    def _sync_tags(self, entry: DiaryEntry, user_id: uuid.UUID, tag_names: list[str]) -> None:
        entry.entry_tags.clear()
        for name in set(tag_names):
            name = name.strip().lower()
            if not name:
                continue
            tag = self.db.execute(
                select(Tag).where(Tag.user_id == user_id, Tag.name == name)
            ).scalar_one_or_none()
            if not tag:
                tag = Tag(user_id=user_id, name=name)
                self.db.add(tag)
                self.db.flush()
            entry.entry_tags.append(DiaryEntryTag(diary_entry_id=entry.id, tag_id=tag.id))

    def get_all_tags_for_user(self, user_id: uuid.UUID) -> list[Tag]:
        return list(
            self.db.execute(
                select(Tag).where(Tag.user_id == user_id).order_by(Tag.name)
            ).scalars().all()
        )

    def get_life_chapters_for_user(self, user_id: uuid.UUID):
        from ..models.life_chapter import LifeChapter
        return list(
            self.db.execute(
                select(LifeChapter).where(LifeChapter.user_id == user_id).order_by(LifeChapter.start_date)
            ).scalars().all()
        )
