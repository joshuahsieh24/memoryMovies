"""
Embedding pipeline for diary entries.

Uses sentence-transformers all-MiniLM-L6-v2 to produce 384-dim vectors
from the concatenation of user-written fields. Model is lazy-loaded and
cached so the FastAPI process only pays the load cost once.
"""

from __future__ import annotations
from functools import lru_cache
from typing import Optional
import numpy as np

MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL_NAME)


def build_entry_text(
    short_note: Optional[str],
    reflection_text: Optional[str],
    what_stayed: Optional[str],
    why_now: Optional[str],
    tags: list[str],
    film_title: Optional[str] = None,
    film_overview: Optional[str] = None,
    genres: Optional[list[str]] = None,
) -> str:
    """
    Concatenate user-authored fields into a single text for embedding.
    User text is weighted first; film metadata is appended as secondary context.
    """
    user_parts = [p for p in [short_note, reflection_text, what_stayed, why_now] if p]
    tag_str = " ".join(tags) if tags else ""
    if tag_str:
        user_parts.append(tag_str)

    film_parts = []
    if film_title:
        film_parts.append(film_title)
    if genres:
        film_parts.append(" ".join(genres))
    if film_overview:
        film_parts.append(film_overview[:300])

    parts = user_parts + film_parts
    return " ".join(parts).strip()


def embed_texts(texts: list[str]) -> np.ndarray:
    """Encode a list of strings. Returns shape (N, 384)."""
    model = _load_model()
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False)


def embed_single(text: str) -> list[float]:
    """Convenience wrapper returning a Python list for pgvector storage."""
    if not text.strip():
        return [0.0] * 384
    vecs = embed_texts([text])
    return vecs[0].tolist()


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine similarity between two normalized vectors."""
    return float(np.dot(a, b))
