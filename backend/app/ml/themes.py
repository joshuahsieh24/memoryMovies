"""
Theme extraction via semantic similarity to anchored theme vectors.

Each theme is defined as a descriptive text phrase that captures its
emotional/conceptual core. Entry embeddings are compared against these
anchors using cosine similarity. Scores are aggregated per user to find
dominant themes, with actual entry text attached as supporting evidence.

This approach is:
- Explainable: every theme score traces back to specific entries
- Honest: scores reflect textual evidence, not metadata guessing
- Calibrated: we report the top themes with their evidence, not a complete personality profile
"""

from __future__ import annotations
from functools import lru_cache
from dataclasses import dataclass, field
from typing import Optional
import numpy as np

from .embeddings import embed_texts, cosine_similarity

THEME_ANCHORS: dict[str, str] = {
    "longing": (
        "longing desire yearning nostalgia separation wanting what cannot be had "
        "distance ache missing absence the gap between worlds"
    ),
    "tenderness": (
        "tenderness gentle love care warmth softness intimacy connection "
        "vulnerability fragility being known being held"
    ),
    "grief": (
        "grief loss mourning sorrow death absence letting go "
        "what remains after someone is gone the weight of ending"
    ),
    "ambition": (
        "ambition drive striving sacrifice achievement competition goal "
        "the cost of wanting to be someone the price of becoming"
    ),
    "becoming": (
        "becoming identity transformation growth self-discovery change "
        "who you are turning into the process of forming a self"
    ),
    "home": (
        "home belonging roots family comfort safety return familiar place "
        "where you come from the pull of origin"
    ),
    "memory": (
        "memory past remembering nostalgia time lost moments the weight of history "
        "what stays what fades holding the past"
    ),
    "beauty": (
        "beauty wonder aesthetic appreciation transcendence the world as it is "
        "attention stillness the pleasure of seeing"
    ),
    "faith": (
        "faith belief meaning purpose spiritual transcendence hope "
        "something larger than yourself the search for ground"
    ),
    "loneliness": (
        "loneliness isolation solitude alone disconnection withdrawn "
        "the distance between people the silence inside"
    ),
    "quiet resilience": (
        "endurance perseverance quiet strength surviving holding on "
        "bearing what cannot be changed continuing without applause"
    ),
    "complexity of love": (
        "love complexity ambivalence joy and pain together "
        "what love costs what it makes possible imperfect connection"
    ),
}


@dataclass
class ThemeEvidence:
    name: str
    score: float
    entry_ids: list[str] = field(default_factory=list)
    film_titles: list[str] = field(default_factory=list)
    snippets: list[str] = field(default_factory=list)


@lru_cache(maxsize=1)
def _anchor_vectors() -> dict[str, np.ndarray]:
    """Encode all theme anchors once and cache."""
    names = list(THEME_ANCHORS.keys())
    texts = [THEME_ANCHORS[n] for n in names]
    vecs = embed_texts(texts)
    return {name: vecs[i] for i, name in enumerate(names)}


def score_entry_against_themes(entry_vector: np.ndarray) -> dict[str, float]:
    anchors = _anchor_vectors()
    return {name: cosine_similarity(entry_vector, vec) for name, vec in anchors.items()}


def extract_themes_for_user(
    entries: list[dict],  # each: {id, vector, film_title, text_snippet}
    top_n: int = 6,
    min_score: float = 0.25,
) -> list[ThemeEvidence]:
    """
    Aggregate theme scores across all user entries.

    Returns top_n themes with their aggregate scores and supporting evidence.
    Only entries where score > min_score contribute evidence to a theme.
    """
    if not entries:
        return []

    anchors = _anchor_vectors()
    theme_scores: dict[str, list[float]] = {name: [] for name in anchors}
    theme_evidence: dict[str, list[dict]] = {name: [] for name in anchors}

    for entry in entries:
        vec = np.array(entry["vector"])
        for theme_name, anchor_vec in anchors.items():
            score = cosine_similarity(vec, anchor_vec)
            theme_scores[theme_name].append(score)
            if score > min_score:
                theme_evidence[theme_name].append({
                    "entry_id": str(entry["id"]),
                    "film_title": entry.get("film_title", ""),
                    "snippet": entry.get("text_snippet", "")[:150],
                    "score": score,
                })

    aggregated: list[ThemeEvidence] = []
    for name in anchors:
        scores = theme_scores[name]
        if not scores:
            continue
        # Use mean of top-third scores to avoid dilution by off-theme entries
        top_scores = sorted(scores, reverse=True)[: max(1, len(scores) // 3)]
        agg_score = float(np.mean(top_scores))

        evidence = sorted(theme_evidence[name], key=lambda x: x["score"], reverse=True)[:3]
        aggregated.append(ThemeEvidence(
            name=name,
            score=round(agg_score, 4),
            entry_ids=[e["entry_id"] for e in evidence],
            film_titles=list({e["film_title"] for e in evidence if e["film_title"]}),
            snippets=[e["snippet"] for e in evidence if e["snippet"]],
        ))

    aggregated.sort(key=lambda t: t.score, reverse=True)
    return [t for t in aggregated[:top_n] if t.score >= min_score]
