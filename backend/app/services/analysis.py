import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from ..repositories.analysis import AnalysisRepository
from ..repositories.diary import DiaryRepository
from ..schemas.analysis import AnalysisSnapshotRead, ThemeRead, TasteClusterRead, PersonalReadRead
from typing import Optional


class AnalysisService:
    def __init__(self, db: Session):
        self.repo = AnalysisRepository(db)
        self.diary_repo = DiaryRepository(db)
        self.db = db

    def get_latest(self, user_id: uuid.UUID) -> Optional[AnalysisSnapshotRead]:
        snapshot = self.repo.get_latest_snapshot(user_id)
        if not snapshot:
            return None

        entries = self.diary_repo.list_for_user(user_id, limit=500)
        entry_count = len(entries)

        # Stale if count changed OR any entry was modified after the snapshot was generated
        is_stale = snapshot.entry_count is not None and snapshot.entry_count < entry_count
        if not is_stale and entries and snapshot.generated_at:
            try:
                def _utc(dt: datetime) -> datetime:
                    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
                latest_update = max(_utc(e.updated_at) for e in entries)
                is_stale = latest_update > _utc(snapshot.generated_at)
            except Exception:
                pass

        themes = [
            ThemeRead(
                name=t["name"],
                score=t["score"],
                evidence_film_titles=t.get("evidence_film_titles", []),
                evidence_snippets=t.get("evidence_snippets", []),
            )
            for t in (snapshot.recurring_themes_json or [])
        ]

        clusters = [
            TasteClusterRead(
                label=c["label"],
                film_titles=c.get("film_titles", []),
                entry_count=c.get("entry_count", 0),
                description=c.get("description"),
            )
            for c in (snapshot.taste_clusters_json or [])
        ]

        personal_read = None
        pr = snapshot.personal_read_json
        if pr:
            personal_read = PersonalReadRead(
                summary=pr.get("summary", ""),
                supporting_films=pr.get("supporting_films", []),
                confidence=pr.get("confidence", "inferred"),
            )

        return AnalysisSnapshotRead(
            id=snapshot.id,
            generated_at=str(snapshot.generated_at),
            entry_count=snapshot.entry_count or 0,
            recurring_themes=themes,
            taste_clusters=clusters,
            taste_shift_summary=snapshot.taste_shift_summary,
            personal_read=personal_read,
            is_stale=is_stale,
        )

    def trigger_pipeline(self, user_id: uuid.UUID) -> dict:
        from ..ml.pipeline import run_analysis_pipeline
        try:
            run_analysis_pipeline(user_id, self.db)
            return {"status": "complete"}
        except Exception as e:
            return {"status": "error", "detail": str(e)}
