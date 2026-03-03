import uuid
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select, delete
from ..models.analysis import AnalysisSnapshot, ResurfacedMemory, EntryEmbedding, ExtractedTheme
from typing import Optional


class AnalysisRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_latest_snapshot(self, user_id: uuid.UUID) -> Optional[AnalysisSnapshot]:
        return self.db.execute(
            select(AnalysisSnapshot)
            .where(AnalysisSnapshot.user_id == user_id)
            .order_by(AnalysisSnapshot.generated_at.desc())
            .limit(1)
        ).scalar_one_or_none()

    def save_snapshot(self, user_id: uuid.UUID, data: dict) -> AnalysisSnapshot:
        snapshot = AnalysisSnapshot(user_id=user_id, **data)
        self.db.add(snapshot)
        self.db.flush()
        return snapshot

    def save_embedding(self, diary_entry_id: uuid.UUID, embedding: list[float], model_version: str) -> EntryEmbedding:
        existing = self.db.execute(
            select(EntryEmbedding).where(EntryEmbedding.diary_entry_id == diary_entry_id)
        ).scalar_one_or_none()
        if existing:
            existing.embedding = embedding
            existing.model_version = model_version
            self.db.flush()
            return existing
        emb = EntryEmbedding(
            diary_entry_id=diary_entry_id,
            embedding=embedding,
            model_version=model_version,
        )
        self.db.add(emb)
        self.db.flush()
        return emb

    def get_embeddings_for_user(self, user_id: uuid.UUID) -> list[EntryEmbedding]:
        from ..models.diary_entry import DiaryEntry
        return list(
            self.db.execute(
                select(EntryEmbedding)
                .join(DiaryEntry, DiaryEntry.id == EntryEmbedding.diary_entry_id)
                .where(DiaryEntry.user_id == user_id)
            ).scalars().all()
        )

    def clear_resurfaced_memories(self, user_id: uuid.UUID) -> None:
        self.db.execute(
            delete(ResurfacedMemory).where(ResurfacedMemory.user_id == user_id)
        )

    def bulk_save_resurfaced_memories(self, memories: list[dict]) -> None:
        for m in memories:
            self.db.add(ResurfacedMemory(**m))
        self.db.flush()

    def get_resurfaced_memories(self, user_id: uuid.UUID) -> list[ResurfacedMemory]:
        return list(
            self.db.execute(
                select(ResurfacedMemory)
                .options(joinedload(ResurfacedMemory.diary_entry))
                .where(ResurfacedMemory.user_id == user_id)
                .order_by(ResurfacedMemory.created_at.desc())
            ).unique().scalars().all()
        )
