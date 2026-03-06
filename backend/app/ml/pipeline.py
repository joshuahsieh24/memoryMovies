"""
Full analysis pipeline. Runs as a FastAPI background task.

Steps:
1. Load all diary entries for user
2. Generate/update embeddings for entries missing them
3. Run theme extraction
4. Run taste clustering
5. Generate personal read
6. Run memory resurfacing (all strategies)
7. Persist results to analysis_snapshots and resurfaced_memories
"""

from __future__ import annotations
import uuid
import logging
from datetime import date
from sqlalchemy.orm import Session

from .embeddings import build_entry_text, embed_single, embed_texts
from .themes import extract_themes_for_user
from .clustering import auto_cluster, generate_cluster_description
from .memory_resurfacing import (
    anniversary_memories,
    seasonal_memories,
    echo_memories,
    forgotten_memories,
    films_that_stayed,
)

logger = logging.getLogger(__name__)


def run_analysis_pipeline(user_id: uuid.UUID, db: Session) -> None:
    from ..repositories.diary import DiaryRepository
    from ..repositories.analysis import AnalysisRepository

    diary_repo = DiaryRepository(db)
    analysis_repo = AnalysisRepository(db)

    entries = diary_repo.list_for_user(user_id, limit=500)
    if not entries:
        logger.info("No entries for user %s, skipping pipeline", user_id)
        return

    logger.info("Running analysis pipeline for user %s (%d entries)", user_id, len(entries))

    # Build text + generate embeddings
    entry_dicts = []
    for entry in entries:
        film = entry.film
        tags = [et.tag.name for et in entry.entry_tags if et.tag]
        text = build_entry_text(
            short_note=entry.short_note,
            reflection_text=entry.reflection_text,
            what_stayed=entry.what_stayed_with_you,
            why_now=entry.why_now,
            tags=tags,
            film_title=film.title if film else None,
            film_overview=film.overview if film else None,
            genres=film.genres if film else None,
        )
        if not text.strip():
            text = film.title if film else "unknown"

        # Always recompute — entry text changes when notes are added/edited
        vector = embed_single(text)
        analysis_repo.save_embedding(entry.id, vector, "all-MiniLM-L6-v2")

        snippet_parts = [p for p in [entry.short_note, entry.what_stayed_with_you] if p]
        snippet = " ".join(snippet_parts)[:200]

        entry_dicts.append({
            "id": entry.id,
            "film_id": entry.film_id,
            "film_title": film.title if film else "",
            "watched_on": entry.watched_on,
            "short_note": entry.short_note or "",
            "what_stayed": entry.what_stayed_with_you or "",
            "reflection_text": entry.reflection_text or "",
            "rewatch_number": entry.rewatch_number,
            "rating": float(entry.rating) if entry.rating else None,
            "vector": vector,
            "text_snippet": snippet,
        })

    db.commit()

    # Theme extraction
    themes = extract_themes_for_user(entry_dicts)
    recurring_themes = [
        {
            "name": t.name,
            "score": t.score,
            "evidence_film_titles": t.film_titles,
            "evidence_snippets": t.snippets,
        }
        for t in themes
    ]

    # Clustering
    clusters = auto_cluster(entry_dicts)
    taste_clusters = []
    for cluster in clusters:
        desc = generate_cluster_description(cluster.label, cluster.film_titles)
        taste_clusters.append({
            "label": cluster.label,
            "film_titles": cluster.film_titles,
            "entry_count": cluster.entry_count,
            "description": desc,
        })

    # Personal read
    personal_read = _generate_personal_read(themes, entry_dicts)

    # Taste shift (placeholder for multi-period analysis)
    taste_shift = _generate_taste_shift(entry_dicts) if len(entry_dicts) >= 10 else None

    # Persist snapshot
    snapshot_data = {
        "entry_count": len(entry_dicts),
        "recurring_themes_json": recurring_themes,
        "emotional_patterns_json": {},
        "taste_clusters_json": taste_clusters,
        "taste_shift_summary": taste_shift,
        "personal_read_json": personal_read,
        "memory_lane_summary_json": {},
    }
    analysis_repo.save_snapshot(user_id, snapshot_data)

    # Memory resurfacing
    analysis_repo.clear_resurfaced_memories(user_id)
    today = date.today()
    memories = []
    memories += anniversary_memories(entry_dicts, user_id, today)
    memories += seasonal_memories(entry_dicts, user_id, today)
    memories += echo_memories(entry_dicts, user_id)
    memories += forgotten_memories(entry_dicts, user_id)
    memories += films_that_stayed(entry_dicts, user_id)

    for m in memories:
        m["user_id"] = user_id

    analysis_repo.bulk_save_resurfaced_memories(memories)
    db.commit()

    logger.info("Pipeline complete for user %s", user_id)


_PERSONAL_READ_TEMPLATES = {
    # Two-theme templates — (theme1, theme2) → observation
    ("becoming", "grief"): "What runs through the archive is a preoccupation with what remains after something breaks — identity reassembled, not restored.",
    ("becoming", "loneliness"): "The films here tend to follow people in the middle of becoming something, often alone in that process.",
    ("becoming", "complexity of love"): "Recurring here: the cost of becoming someone. What it takes, what it requires you to leave.",
    ("becoming", "ambition"): "A consistent pull toward stories about what transformation costs — and whether the price was worth paying.",
    ("longing", "grief"): "The archive leans toward what's missing — desire that can't be satisfied, loss that can't be reversed.",
    ("longing", "tenderness"): "Something between wanting and warmth. Films that sit with longing rather than resolving it.",
    ("longing", "memory"): "A pull toward the past — not nostalgia exactly, but the ache of time and what it carries away.",
    ("longing", "loneliness"): "Films where distance is the condition: between people, between self and place, between what was and what is.",
    ("grief", "quiet resilience"): "Endurance under pressure. Films about absorbing loss without collapsing — the quiet, unglamorous kind of survival.",
    ("grief", "tenderness"): "There's a thread here between grief and gentleness — the way certain films hold sadness without dramatizing it.",
    ("grief", "memory"): "What stays, and what the keeping costs. The archive returns to loss and the weight of remembering.",
    ("ambition", "complexity of love"): "An interest in the collision between drive and attachment — what ambition does to relationships, and what it asks of them.",
    ("ambition", "becoming"): "Films about the price of wanting to be someone. The transformation is real, but so is what it costs.",
    ("beauty", "memory"): "A sensitivity to the world as it passes. Films that make you feel the weight of a moment just as it recedes.",
    ("beauty", "longing"): "An attention to what's beautiful precisely because it won't last.",
    ("faith", "grief"): "Films that ask what holds when everything else falls away.",
    ("faith", "quiet resilience"): "A recurring interest in how people bear the unbearable — not heroically, but stubbornly.",
    ("complexity of love", "loneliness"): "The archive keeps returning to love as a site of real difficulty — the space between people that intimacy can't quite close.",
    ("quiet resilience", "loneliness"): "What these films share is endurance: characters who go on, without applause, without much hope.",
    ("memory", "home"): "A pull toward origin — films that feel like returning to something half-remembered.",
    ("longing", "complexity of love"): "Films that sit with wanting — not just the desire, but what it costs and what it complicates.",
    ("longing", "ambition"): "A pull between reaching and wanting: the films here are about pursuit, and the price it carries.",
    ("ambition", "loneliness"): "What runs through the archive: people who want something badly enough to become isolated by it.",
    ("becoming", "longing"): "The archive moves between who someone is and who they want to be — the gap between the two.",
    ("grief", "becoming"): "Something about loss as the precondition for change. Films that find transformation in endings.",
    ("tenderness", "loneliness"): "Films about the distance between people — and the small gestures that briefly close it.",
    ("ambition", "grief"): "What gets lost in the drive to become. The films here understand that gain and loss travel together.",
}

_SINGLE_THEME_LINES = {
    "becoming": "The clearest pattern: transformation. Films about who someone is becoming, often through pressure rather than choice.",
    "longing": "What keeps coming back is longing — desire that runs ahead of what's possible.",
    "grief": "A recurring pull toward loss. Not grief as spectacle, but as a condition that simply persists.",
    "tenderness": "An attention to gentleness. Films that handle fragility carefully.",
    "ambition": "The archive returns to ambition — what the drive to become someone actually demands.",
    "memory": "Time as weight. Films that treat the past as something still present.",
    "beauty": "An eye for the world as it actually is — films that slow down enough to notice.",
    "faith": "A recurring interest in what holds when the center doesn't.",
    "loneliness": "Solitude as subject. Films that sit with disconnection rather than resolving it.",
    "quiet resilience": "A pull toward endurance — not heroism, but the quiet work of continuing.",
    "complexity of love": "Love as difficulty. Films that don't simplify what intimacy costs.",
    "home": "A recurring interest in belonging — where people come from, and what pulls them back.",
}


def _generate_personal_read(themes: list, entries: list[dict]) -> dict:
    """
    Compose a grounded personal read from theme evidence.
    Observant and restrained — not diagnostic, not horoscope.
    """
    if not themes:
        return {
            "summary": "Not enough to read yet. Add a few reflections and the picture starts to form.",
            "supporting_films": [],
            "confidence": "insufficient",
        }

    all_films = list(dict.fromkeys(
        title for t in themes[:3] for title in t.film_titles if title
    ))[:5]

    if len(themes) >= 2:
        t1_name, t2_name = themes[0].name, themes[1].name
        key = (t1_name, t2_name)
        alt_key = (t2_name, t1_name)
        summary = (
            _PERSONAL_READ_TEMPLATES.get(key)
            or _PERSONAL_READ_TEMPLATES.get(alt_key)
        )
        if not summary:
            summary = f"So far, the archive moves between {t1_name} and {t2_name}. Whether those are opposites or the same thing is unclear."
    else:
        summary = _SINGLE_THEME_LINES.get(
            themes[0].name,
            f"A consistent pull toward {themes[0].name}.",
        )

    return {
        "summary": summary,
        "supporting_films": all_films,
        "confidence": "grounded" if len(entries) >= 10 else "inferred",
    }


def _generate_taste_shift(entries: list[dict]) -> str | None:
    """
    Simple temporal analysis: compare top themes in first half vs second half of archive.
    """
    from .embeddings import embed_texts, cosine_similarity
    from .themes import _anchor_vectors
    import numpy as np

    sorted_entries = sorted(entries, key=lambda e: e.get("watched_on", ""))
    mid = len(sorted_entries) // 2
    first_half = sorted_entries[:mid]
    second_half = sorted_entries[mid:]

    if not first_half or not second_half:
        return None

    anchors = _anchor_vectors()

    def top_theme(half: list[dict]) -> str:
        vecs = np.array([e["vector"] for e in half if e.get("vector")])
        if not len(vecs):
            return "unclear"
        mean_vec = vecs.mean(axis=0)
        sims = {name: cosine_similarity(mean_vec, vec) for name, vec in anchors.items()}
        return max(sims, key=sims.get)

    early_theme = top_theme(first_half)
    recent_theme = top_theme(second_half)

    if early_theme == recent_theme:
        return f"Consistently drawn to {early_theme} across the archive."
    else:
        first_year = (first_half[0].get("watched_on") or "")[:4]
        return (
            f"Earlier entries lean toward {early_theme}; "
            f"more recent ones toward {recent_theme}. "
            f"A shift that may or may not mean something."
        )
