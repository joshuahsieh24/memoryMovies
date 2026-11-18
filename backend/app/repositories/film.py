import uuid
from sqlalchemy.orm import Session
from sqlalchemy import select, func, text
from ..models.film import Film
from ..models.film_embedding import FilmEmbedding
from ..models.diary_entry import DiaryEntry
from ..models.user_film import UserFilm
from ..schemas.film import FilmCreate
from typing import Optional


class FilmRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, film_id: uuid.UUID) -> Optional[Film]:
        return self.db.get(Film, film_id)

    def get_by_tmdb_id(self, tmdb_id: int) -> Optional[Film]:
        return self.db.execute(select(Film).where(Film.tmdb_id == tmdb_id)).scalar_one_or_none()

    def is_saved_by_user(self, film_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        return self.db.execute(
            select(UserFilm).where(UserFilm.film_id == film_id, UserFilm.user_id == user_id)
        ).scalar_one_or_none() is not None

    def save_for_user(self, film_id: uuid.UUID, user_id: uuid.UUID) -> None:
        if not self.is_saved_by_user(film_id, user_id):
            self.db.add(UserFilm(user_id=user_id, film_id=film_id))
            self.db.flush()

    def list_for_user(
        self,
        user_id: uuid.UUID,
        sort: str = "recently_watched",
        genre: Optional[str] = None,
    ) -> list[Film]:
        # Films saved via user_films, ordered by latest diary entry date or save date
        entry_sub = (
            select(
                DiaryEntry.film_id,
                func.max(DiaryEntry.watched_on).label("last_watched"),
            )
            .where(DiaryEntry.user_id == user_id)
            .group_by(DiaryEntry.film_id)
            .subquery()
        )
        stmt = (
            select(Film)
            .join(UserFilm, (UserFilm.film_id == Film.id) & (UserFilm.user_id == user_id))
            .outerjoin(entry_sub, entry_sub.c.film_id == Film.id)
        )
        if genre:
            stmt = stmt.where(Film.genres.any(genre))
        if sort == "recently_watched":
            # Films with entries sort by last watched; unseen films sort by saved_at
            stmt = stmt.order_by(
                entry_sub.c.last_watched.desc().nullslast(),
                UserFilm.saved_at.desc(),
            )
        elif sort == "title":
            stmt = stmt.order_by(Film.title.asc())
        return list(self.db.execute(stmt).scalars().all())

    def create(self, data: FilmCreate) -> Film:
        film = Film(**data.model_dump())
        self.db.add(film)
        self.db.flush()
        return film

    def get_entry_count(self, film_id: uuid.UUID, user_id: uuid.UUID) -> int:
        return self.db.execute(
            select(func.count(DiaryEntry.id))
            .where(DiaryEntry.film_id == film_id, DiaryEntry.user_id == user_id)
        ).scalar_one()

    # -- Semantic index -------------------------------------------------------

    def semantic_search(
        self,
        query_vector: list[float],
        user_id: Optional[uuid.UUID],
        limit: int = 20,
        ef_search: int = 100,
    ) -> list[tuple[Film, float, bool]]:
        """
        Nearest films to `query_vector` by cosine distance, ranked in Postgres.

        The inner query is the shape pgvector's HNSW index serves
        (ORDER BY embedding <=> $1 LIMIT k); it is materialised first so the
        joins to films / user_films only ever touch those k rows.
        Returns (film, similarity, is_saved_by_user) tuples, best first.
        """
        # HNSW returns at most ef_search candidates; keep it above the limit.
        self.db.execute(text(f"SET LOCAL hnsw.ef_search = {max(int(ef_search), int(limit))}"))

        distance = FilmEmbedding.embedding.cosine_distance(query_vector)
        nearest = (
            select(FilmEmbedding.film_id, distance.label("distance"))
            .order_by(distance)
            .limit(limit)
            .cte("nearest")
            .prefix_with("MATERIALIZED")
        )
        saved = (UserFilm.film_id.isnot(None)).label("is_saved")
        stmt = (
            select(Film, nearest.c.distance, saved)
            .join(nearest, nearest.c.film_id == Film.id)
            .outerjoin(
                UserFilm,
                (UserFilm.film_id == Film.id) & (UserFilm.user_id == user_id),
            )
            .order_by(nearest.c.distance)
        )
        return [
            (film, 1.0 - float(dist), bool(is_saved))
            for film, dist, is_saved in self.db.execute(stmt).all()
        ]

    def count_indexed(self) -> int:
        return self.db.execute(select(func.count(FilmEmbedding.film_id))).scalar_one()
