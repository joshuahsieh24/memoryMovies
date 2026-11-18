import time
import uuid
import httpx
from sqlalchemy.orm import Session
from ..repositories.film import FilmRepository
from ..schemas.film import FilmCreate, FilmRead, FilmSearchResult, SemanticSearchResult, SemanticIndexStats
from ..config import get_settings
from ..ml.embeddings import MODEL_NAME, embed_single
from ..metrics import SEARCH_STAGE_SECONDS
from typing import Optional

settings = get_settings()

TMDB_IMAGE_SIZES = {"poster": "w500", "backdrop": "w1280", "small": "w185"}


def poster_url(path: Optional[str], size: str = "w500") -> Optional[str]:
    if not path:
        return None
    return f"{settings.tmdb_image_base_url}/{size}{path}"


class FilmService:
    def __init__(self, db: Session):
        self.repo = FilmRepository(db)
        self.db = db

    def _tmdb_headers(self) -> dict:
        return {"Authorization": f"Bearer {settings.tmdb_api_key}"}

    async def search_tmdb(self, query: str, page: int = 1, user_id: Optional[uuid.UUID] = None) -> list[FilmSearchResult]:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{settings.tmdb_base_url}/search/movie",
                params={"query": query, "page": page, "include_adult": False},
                headers=self._tmdb_headers(),
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()

        results = []
        for item in data.get("results", [])[:20]:
            tmdb_id = item["id"]
            saved_film = self.repo.get_by_tmdb_id(tmdb_id)
            is_saved = (
                saved_film is not None and user_id is not None
                and self.repo.is_saved_by_user(saved_film.id, user_id)
            )
            year = (item.get("release_date") or "")[:4] or None

            results.append(FilmSearchResult(
                tmdb_id=tmdb_id,
                title=item.get("title", ""),
                original_title=item.get("original_title"),
                overview=item.get("overview"),
                poster_path=item.get("poster_path"),
                poster_url=poster_url(item.get("poster_path")),
                release_date=item.get("release_date"),
                release_year=year,
                language=item.get("original_language"),
                is_saved=is_saved,
                saved_film_id=saved_film.id if saved_film else None,
            ))
        return results

    def search_semantic(
        self, query: str, limit: int = 20, user_id: Optional[uuid.UUID] = None
    ) -> list[SemanticSearchResult]:
        """
        Semantic search over the local film index: embed the query with the
        same MiniLM model used for the films, then rank by cosine distance in
        pgvector. No TMDb call, so it works without an API key.
        """
        t0 = time.perf_counter()
        vector = embed_single(query)
        t1 = time.perf_counter()
        rows = self.repo.semantic_search(vector, user_id, limit=limit)
        t2 = time.perf_counter()
        SEARCH_STAGE_SECONDS.labels(stage="embed").observe(t1 - t0)
        SEARCH_STAGE_SECONDS.labels(stage="db").observe(t2 - t1)

        return [
            SemanticSearchResult(
                tmdb_id=film.tmdb_id,
                title=film.title,
                original_title=film.original_title,
                overview=film.overview,
                poster_path=film.poster_path,
                poster_url=poster_url(film.poster_path),
                release_date=film.release_date,
                release_year=(film.release_date or "")[:4] or None,
                director=film.director,
                genres=film.genres,
                language=film.language,
                runtime=film.runtime,
                is_saved=is_saved,
                saved_film_id=film.id,
                score=round(score, 4),
            )
            for film, score, is_saved in rows
        ]

    def semantic_index_stats(self) -> SemanticIndexStats:
        return SemanticIndexStats(
            films_indexed=self.repo.count_indexed(),
            model=MODEL_NAME,
            dimensions=384,
            index="hnsw (vector_cosine_ops)",
        )

    async def fetch_and_save(self, tmdb_id: int, user_id: Optional[uuid.UUID] = None) -> FilmRead:
        demo_user = user_id or uuid.UUID("00000000-0000-0000-0000-000000000001")
        existing = self.repo.get_by_tmdb_id(tmdb_id)
        if existing:
            self.repo.save_for_user(existing.id, demo_user)
            self.db.commit()
            count = self.repo.get_entry_count(existing.id, demo_user)
            return self._to_read(existing, count)

        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{settings.tmdb_base_url}/movie/{tmdb_id}",
                params={"append_to_response": "credits,keywords"},
                headers=self._tmdb_headers(),
                timeout=10,
            )
            resp.raise_for_status()
            data = resp.json()

        director = next(
            (p["name"] for p in data.get("credits", {}).get("crew", []) if p["job"] == "Director"),
            None,
        )
        top_cast = [a["name"] for a in data.get("credits", {}).get("cast", [])[:5]]
        genres = [g["name"] for g in data.get("genres", [])]
        keywords = [k["name"] for k in data.get("keywords", {}).get("keywords", [])[:20]]

        film_data = FilmCreate(
            tmdb_id=tmdb_id,
            title=data["title"],
            original_title=data.get("original_title"),
            overview=data.get("overview"),
            poster_path=data.get("poster_path"),
            backdrop_path=data.get("backdrop_path"),
            release_date=data.get("release_date"),
            runtime=data.get("runtime"),
            director=director,
            genres=genres,
            language=data.get("original_language"),
            cast_summary=", ".join(top_cast) if top_cast else None,
            keywords=keywords,
        )
        film = self.repo.create(film_data)
        self.repo.save_for_user(film.id, demo_user)
        self.db.commit()
        return self._to_read(film, 0)

    def get_film_read(self, film_id: uuid.UUID, user_id: uuid.UUID) -> Optional[FilmRead]:
        film = self.repo.get_by_id(film_id)
        if not film:
            return None
        count = self.repo.get_entry_count(film_id, user_id)
        return self._to_read(film, count)

    def list_archive(self, user_id: uuid.UUID, sort: str = "recently_watched") -> list[FilmRead]:
        films = self.repo.list_for_user(user_id, sort=sort)
        return [self._to_read(f, self.repo.get_entry_count(f.id, user_id)) for f in films]

    def _to_read(self, film, count: int) -> FilmRead:
        return FilmRead(
            id=film.id,
            tmdb_id=film.tmdb_id,
            title=film.title,
            original_title=film.original_title,
            overview=film.overview,
            poster_path=film.poster_path,
            backdrop_path=film.backdrop_path,
            release_date=film.release_date,
            runtime=film.runtime,
            director=film.director,
            genres=film.genres,
            language=film.language,
            cast_summary=film.cast_summary,
            keywords=film.keywords,
            entry_count=count,
            poster_url=poster_url(film.poster_path),
        )
