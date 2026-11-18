"""
Seed the film index: load a few thousand films into `films`, embed each one
with all-MiniLM-L6-v2 and store the vectors in `film_embeddings` (pgvector,
HNSW index).

No TMDb key is needed. The films come from a public export of TMDb metadata
hosted on Hugging Face:

    https://huggingface.co/datasets/HenryWaltson/TMDB-IMDB-Movies-Dataset

The dataset carries no licence, so nothing from it is committed to this repo;
the script streams the CSV at run time and stops reading as soon as it has
enough rows. The file is ordered by TMDb vote count, so the first N rows are
the N most-voted films (about 1 MB of download per 1,000 films).

Usage (from backend/, after `alembic upgrade head`):

    python -m scripts.seed_films                 # 5,000 films
    python -m scripts.seed_films --limit 2500
    python -m scripts.seed_films --csv path/to/local.csv

Safe to re-run: existing films are left untouched (matched on tmdb_id) and
only films without an embedding are embedded.
"""

from __future__ import annotations

import argparse
import csv
import io
import sys
import time
import urllib.request
from typing import Iterable, Iterator, Optional

from sqlalchemy import select, text
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.ml.embeddings import MODEL_NAME, embed_texts
from app.models.film import Film
from app.models.film_embedding import FilmEmbedding

# Pinned to a dataset revision so every clone seeds the same films.
DATASET_REVISION = "620ea877e884bfc96eb56a988ffc57f4586cc9b0"
DATASET_URL = (
    "https://huggingface.co/datasets/HenryWaltson/TMDB-IMDB-Movies-Dataset/resolve/"
    f"{DATASET_REVISION}/TMDB%20%20IMDB%20Movies%20Dataset.csv"
)

DEFAULT_LIMIT = 5000
MIN_OVERVIEW_CHARS = 40
EMBED_BATCH = 256


# ── Reading the source ───────────────────────────────────────────────────────

def _split(value: Optional[str], max_items: Optional[int] = None) -> list[str]:
    items = [v.strip() for v in (value or "").split(",") if v.strip()]
    return items[:max_items] if max_items else items


def _fit(value: str, max_len: int) -> str:
    """Trim a comma-separated string to whole items within a column width."""
    if len(value) <= max_len:
        return value
    out = ""
    for item in _split(value):
        candidate = f"{out}, {item}" if out else item
        if len(candidate) > max_len:
            break
        out = candidate
    return out or value[:max_len]


def _row_to_film(row: dict) -> Optional[dict]:
    """Map one CSV row onto the `films` columns; None if the row is unusable."""
    try:
        tmdb_id = int(row["id"])
    except (KeyError, TypeError, ValueError):
        return None
    title = (row.get("title") or "").strip()
    overview = (row.get("overview") or "").strip()
    if not title or len(overview) < MIN_OVERVIEW_CHARS:
        return None
    if (row.get("adult") or "").strip().lower() == "true":
        return None
    if (row.get("status") or "Released").strip() != "Released":
        return None

    runtime: Optional[int]
    try:
        runtime = int(float(row.get("runtime") or 0)) or None
    except ValueError:
        runtime = None

    release_date = (row.get("release_date") or "").strip()[:10] or None
    director = _fit((row.get("directors") or "").strip(), 255) or None
    cast = _split(row.get("cast"), 5)

    return {
        "tmdb_id": tmdb_id,
        "title": title[:500],
        "original_title": (row.get("original_title") or "").strip()[:500] or None,
        "overview": overview,
        "poster_path": (row.get("poster_path") or "").strip()[:255] or None,
        "backdrop_path": (row.get("backdrop_path") or "").strip()[:255] or None,
        "release_date": release_date,
        "runtime": runtime,
        "director": director,
        "genres": _split(row.get("genres")),
        "language": (row.get("original_language") or "").strip()[:10] or None,
        "cast_summary": ", ".join(cast) if cast else None,
        "keywords": _split(row.get("keywords"), 20),
    }


def read_films(rows: Iterable[dict], limit: int) -> list[dict]:
    """First `limit` usable, distinct films in file order."""
    films: list[dict] = []
    seen: set[int] = set()
    for row in rows:
        film = _row_to_film(row)
        if film is None or film["tmdb_id"] in seen:
            continue
        seen.add(film["tmdb_id"])
        films.append(film)
        if len(films) >= limit:
            break
    return films


def _open_rows(csv_path: Optional[str]) -> Iterator[dict]:
    csv.field_size_limit(10_000_000)
    if csv_path:
        with open(csv_path, encoding="utf-8", newline="") as fh:
            yield from csv.DictReader(fh)
        return
    request = urllib.request.Request(DATASET_URL, headers={"User-Agent": "still-seed/1.0"})
    with urllib.request.urlopen(request, timeout=60) as resp:
        # Streamed: the caller stops iterating once it has enough rows, which
        # closes the connection long before the full file is transferred.
        yield from csv.DictReader(io.TextIOWrapper(resp, encoding="utf-8", newline=""))


# ── Writing to Postgres ──────────────────────────────────────────────────────

def build_film_text(title: str, overview: Optional[str], genres: Optional[list[str]]) -> str:
    """The text that represents a film in the index: title, genres, overview."""
    parts = [title]
    if genres:
        parts.append(", ".join(genres))
    if overview:
        parts.append(overview)
    return ". ".join(p.strip().rstrip(".") for p in parts if p and p.strip())


def insert_films(db: Session, films: list[dict]) -> int:
    """Insert films, skipping any tmdb_id already present. Returns rows added."""
    added = 0
    for start in range(0, len(films), 500):
        chunk = films[start:start + 500]
        stmt = (
            pg_insert(Film)
            .values(chunk)
            .on_conflict_do_nothing(index_elements=["tmdb_id"])
            .returning(Film.id)
        )
        added += len(db.execute(stmt).all())
    db.commit()
    return added


def index_films(db: Session, reembed: bool = False, log=print) -> int:
    """
    Embed every film that has no vector yet (or all of them with `reembed`)
    and upsert into film_embeddings. Returns the number of films embedded.
    """
    stmt = select(Film.id, Film.title, Film.overview, Film.genres)
    if not reembed:
        stmt = stmt.outerjoin(FilmEmbedding, FilmEmbedding.film_id == Film.id).where(
            FilmEmbedding.film_id.is_(None)
        )
    pending = db.execute(stmt.order_by(Film.tmdb_id)).all()

    done = 0
    for start in range(0, len(pending), EMBED_BATCH):
        batch = pending[start:start + EMBED_BATCH]
        vectors = embed_texts([build_film_text(t, o, g) for _, t, o, g in batch])
        values = [
            {"film_id": row[0], "embedding": vec.tolist(), "model_version": MODEL_NAME}
            for row, vec in zip(batch, vectors)
        ]
        upsert = pg_insert(FilmEmbedding).values(values)
        db.execute(
            upsert.on_conflict_do_update(
                index_elements=["film_id"],
                set_={
                    "embedding": upsert.excluded.embedding,
                    "model_version": upsert.excluded.model_version,
                },
            )
        )
        db.commit()
        done += len(batch)
        log(f"  embedded {done}/{len(pending)}")

    # Fresh planner statistics so the index scan is costed against real row counts.
    db.execute(text("ANALYZE film_embeddings"))
    db.execute(text("ANALYZE films"))
    db.commit()
    return done


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Seed and embed the film index.")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="films to load (default 5000)")
    parser.add_argument("--csv", help="read a local copy of the dataset instead of downloading")
    parser.add_argument("--reembed", action="store_true", help="recompute every embedding")
    args = parser.parse_args(argv)

    db = SessionLocal()
    try:
        if db.execute(text("SELECT to_regclass('film_embeddings')")).scalar() is None:
            print("film_embeddings does not exist. Run `alembic upgrade head` first.", file=sys.stderr)
            return 1

        t0 = time.perf_counter()
        source = args.csv or DATASET_URL
        print(f"Reading up to {args.limit} films from {source}")
        films = read_films(_open_rows(args.csv), args.limit)
        print(f"  {len(films)} usable films read in {time.perf_counter() - t0:.1f}s")
        if not films:
            print("No films read; nothing to do.", file=sys.stderr)
            return 1

        added = insert_films(db, films)
        print(f"  {added} new rows in films ({len(films) - added} already present)")

        t1 = time.perf_counter()
        print(f"Embedding with {MODEL_NAME}")
        embedded = index_films(db, reembed=args.reembed)
        print(f"  {embedded} films embedded in {time.perf_counter() - t1:.1f}s")

        total_films = db.execute(text("SELECT count(*) FROM films")).scalar_one()
        total_indexed = db.execute(text("SELECT count(*) FROM film_embeddings")).scalar_one()
        print(f"Done. films: {total_films}  film_embeddings (indexed): {total_indexed}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())
