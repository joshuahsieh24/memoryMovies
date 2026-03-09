"""
Memory resurfacing engine.

Four strategies for finding which past entries to surface:

1. anniversary   — same calendar week in past years
2. seasonal      — same season, different year
3. echo          — semantically similar to the most recent entry
4. forgotten     — entries with meaningful content that haven't been revisited

Each returns a list of dicts matching the ResurfacedMemory schema.
Strategies are independent and composable.
"""

from __future__ import annotations
from datetime import date, datetime
from typing import Optional
import numpy as np
import uuid

from .embeddings import cosine_similarity

SEASON_MAP = {1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
              6: "summer", 7: "summer", 8: "summer", 9: "autumn", 10: "autumn",
              11: "autumn", 12: "winter"}


def _parse_date(date_str: str) -> Optional[date]:
    try:
        return date.fromisoformat(date_str)
    except (ValueError, TypeError):
        return None


def anniversary_memories(
    entries: list[dict],
    user_id: uuid.UUID,
    today: Optional[date] = None,
    week_window: int = 7,
) -> list[dict]:
    """
    Entries from the same calendar week in previous years.
    Week window ± days around today's month-day.
    """
    today = today or date.today()
    results = []

    for entry in entries:
        d = _parse_date(entry["watched_on"])
        if not d or d.year == today.year:
            continue
        same_month = d.month == today.month
        day_diff = abs(d.day - today.day)
        if same_month and day_diff <= week_window:
            years_ago = today.year - d.year
            label = f"{years_ago} year{'s' if years_ago != 1 else ''} ago"
            results.append({
                "user_id": user_id,
                "film_id": entry["film_id"],
                "diary_entry_id": entry["id"],
                "reason_type": "anniversary",
                "module_key": "this_week_past_years",
                "display_text": entry.get("short_note") or entry.get("what_stayed") or "Watched this week, another year.",
                "context_label": label,
            })

    return results[:5]


def seasonal_memories(
    entries: list[dict],
    user_id: uuid.UUID,
    today: Optional[date] = None,
    max_results: int = 4,
) -> list[dict]:
    """
    Entries from the same season in previous years.
    """
    today = today or date.today()
    current_season = SEASON_MAP[today.month]
    results = []

    for entry in entries:
        d = _parse_date(entry["watched_on"])
        if not d or d.year == today.year:
            continue
        if SEASON_MAP[d.month] == current_season:
            results.append({
                "user_id": user_id,
                "film_id": entry["film_id"],
                "diary_entry_id": entry["id"],
                "reason_type": "seasonal",
                "module_key": "seasons_of_taste",
                "display_text": entry.get("short_note") or entry.get("what_stayed") or "",
                "context_label": f"{current_season.capitalize()} {d.year}",
            })

    # Deduplicate by film, take most recent
    seen_films: set = set()
    deduped = []
    for r in sorted(results, key=lambda x: x["context_label"], reverse=True):
        fid = str(r.get("film_id"))
        if fid not in seen_films:
            seen_films.add(fid)
            deduped.append(r)
        if len(deduped) >= max_results:
            break

    return deduped


def echo_memories(
    entries: list[dict],
    user_id: uuid.UUID,
    similarity_threshold: float = 0.65,
    max_results: int = 3,
    min_days_apart: int = 30,
) -> list[dict]:
    """
    Entries semantically similar to the most recent entry.
    Requires at least min_days_apart to avoid surfacing films watched around the same time.
    """
    entries_with_vectors = [e for e in entries if e.get("vector")]
    if len(entries_with_vectors) < 2:
        return []

    sorted_entries = sorted(entries_with_vectors, key=lambda x: x.get("watched_on", ""), reverse=True)
    anchor = sorted_entries[0]
    anchor_vec = np.array(anchor["vector"])
    anchor_date = _parse_date(anchor["watched_on"])

    results = []
    for entry in sorted_entries[1:]:
        entry_date = _parse_date(entry["watched_on"])
        if anchor_date and entry_date:
            days_apart = abs((anchor_date - entry_date).days)
            if days_apart < min_days_apart:
                continue
        else:
            continue

        vec = np.array(entry["vector"])
        sim = cosine_similarity(anchor_vec, vec)
        if sim >= similarity_threshold:
            years_apart = abs(anchor_date.year - entry_date.year) if anchor_date and entry_date else 0
            if years_apart >= 1:
                label = f"{years_apart} year{'s' if years_apart != 1 else ''} earlier"
            else:
                months_apart = days_apart // 30
                label = f"{months_apart} month{'s' if months_apart != 1 else ''} earlier"

            results.append({
                "user_id": user_id,
                "film_id": entry["film_id"],
                "diary_entry_id": entry["id"],
                "reason_type": "echo",
                "module_key": "echoes_across_years",
                "display_text": entry.get("short_note") or entry.get("what_stayed") or "",
                "context_label": label,
            })

        if len(results) >= max_results:
            break

    return results


def forgotten_memories(
    entries: list[dict],
    user_id: uuid.UUID,
    months_forgotten: int = 6,
    max_results: int = 4,
) -> list[dict]:
    """
    Entries with meaningful content that haven't been revisited or referenced recently.
    'Meaningful' = has user text (not just title), no rewatch in archive.

    These are films that deserved more attention.
    """
    today = date.today()
    results = []

    # Track films with multiple entries (rewatched)
    rewatched_films: set = set()
    film_entry_count: dict = {}
    for e in entries:
        fid = str(e.get("film_id"))
        film_entry_count[fid] = film_entry_count.get(fid, 0) + 1
    rewatched_films = {fid for fid, count in film_entry_count.items() if count > 1}

    for entry in entries:
        d = _parse_date(entry["watched_on"])
        if not d:
            continue
        months_ago = (today.year - d.year) * 12 + (today.month - d.month)
        if months_ago < months_forgotten:
            continue
        fid = str(entry.get("film_id"))
        if fid in rewatched_films:
            continue
        has_meaning = any([
            entry.get("short_note"),
            entry.get("what_stayed"),
            entry.get("reflection_text"),
        ])
        if not has_meaning:
            continue

        results.append({
            "user_id": user_id,
            "film_id": entry["film_id"],
            "diary_entry_id": entry["id"],
            "reason_type": "forgotten",
            "module_key": "forgotten_but_meaningful",
            "display_text": entry.get("what_stayed") or entry.get("short_note") or "",
            "context_label": f"Last watched {d.strftime('%b %Y')}",
        })

    # Sort by oldest first (most forgotten)
    results.sort(key=lambda x: x["context_label"])
    return results[:max_results]


def films_that_stayed(
    entries: list[dict],
    user_id: uuid.UUID,
    max_results: int = 6,
) -> list[dict]:
    """
    Films with 'what_stayed_with_you' written, or rewatched, or high rating.
    These are the films the user clearly valued.
    """
    scored = []
    for entry in entries:
        score = 0
        if entry.get("what_stayed"):
            score += 3
        if entry.get("reflection_text"):
            score += 2
        if (entry.get("rewatch_number") or 1) > 1:
            score += 2
        if entry.get("rating") and float(entry.get("rating", 0)) >= 8:
            score += 1
        if score > 0:
            scored.append((score, entry))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    seen_films: set = set()
    for _, entry in scored:
        fid = str(entry.get("film_id"))
        if fid in seen_films:
            continue
        seen_films.add(fid)
        results.append({
            "user_id": user_id,
            "film_id": entry["film_id"],
            "diary_entry_id": entry["id"],
            "reason_type": "stayed",
            "module_key": "films_that_stayed",
            "display_text": entry.get("what_stayed") or entry.get("short_note") or "",
            "context_label": None,
        })
        if len(results) >= max_results:
            break
    return results
