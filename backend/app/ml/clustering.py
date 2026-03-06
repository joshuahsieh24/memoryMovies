"""
Taste clustering via K-means over diary entry embeddings.

Selects k automatically using silhouette score (k=2..5).
Cluster labels are derived by finding the closest theme anchor
to each cluster centroid — no manual labeling required.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
import numpy as np

from .themes import _anchor_vectors, THEME_ANCHORS
from .embeddings import cosine_similarity


@dataclass
class TasteCluster:
    label: str
    film_titles: list[str] = field(default_factory=list)
    entry_ids: list[str] = field(default_factory=list)
    entry_count: int = 0
    description: Optional[str] = None
    centroid: Optional[np.ndarray] = None


def auto_cluster(
    entries: list[dict],  # each: {id, vector, film_title}
    min_entries: int = 4,
) -> list[TasteCluster]:
    """
    Cluster entries and return labeled groups.
    Returns [] if there are too few entries to cluster meaningfully.
    """
    if len(entries) < min_entries:
        return []

    try:
        from sklearn.cluster import KMeans
        from sklearn.metrics import silhouette_score
    except ImportError:
        return []

    vectors = np.array([e["vector"] for e in entries])
    max_k = min(6, len(entries) // 2)

    if max_k < 2:
        return []

    best_k, best_score = 2, -1.0
    for k in range(2, max_k + 1):
        km = KMeans(n_clusters=k, random_state=42, n_init="auto")
        labels = km.fit_predict(vectors)
        if len(set(labels)) < 2:
            continue
        score = silhouette_score(vectors, labels)
        if score > best_score:
            best_score = score
            best_k = k

    km = KMeans(n_clusters=best_k, random_state=42, n_init="auto")
    labels = km.fit_predict(vectors)
    centroids = km.cluster_centers_

    anchors = _anchor_vectors()
    clusters: list[TasteCluster] = []

    for cluster_idx in range(best_k):
        centroid = centroids[cluster_idx]
        # Find closest theme anchor
        theme_sims = {name: cosine_similarity(centroid, vec) for name, vec in anchors.items()}
        cluster_label = max(theme_sims, key=theme_sims.get)

        member_entries = [e for e, lbl in zip(entries, labels) if lbl == cluster_idx]
        film_titles = list(dict.fromkeys(
            e["film_title"] for e in member_entries if e.get("film_title")
        ))

        clusters.append(TasteCluster(
            label=cluster_label,
            film_titles=film_titles[:8],
            entry_ids=[str(e["id"]) for e in member_entries],
            entry_count=len(member_entries),
            centroid=centroid,
        ))

    clusters.sort(key=lambda c: c.entry_count, reverse=True)
    return clusters


def generate_cluster_description(label: str, film_titles: list[str]) -> str:
    """
    Generate a one-sentence description for a cluster.
    Purely heuristic — no LLM required.
    """
    film_list = ", ".join(film_titles[:3])
    descriptions = {
        "longing": f"Films marked by distance and desire — {film_list}.",
        "tenderness": f"A recurring pull toward intimacy and care — {film_list}.",
        "grief": f"Films that sit with loss — {film_list}.",
        "ambition": f"The cost and drive of becoming something — {film_list}.",
        "becoming": f"Films about self-formation and change — {film_list}.",
        "home": f"Belonging, roots, and return — {film_list}.",
        "memory": f"Films preoccupied with the past — {film_list}.",
        "beauty": f"Attention to beauty and the visible world — {film_list}.",
        "faith": f"Films in search of meaning and ground — {film_list}.",
        "loneliness": f"Solitude and disconnection — {film_list}.",
        "quiet resilience": f"Films about endurance without spectacle — {film_list}.",
        "complexity of love": f"Love as it actually feels — {film_list}.",
    }
    return descriptions.get(label, f"A recurring preoccupation — {film_list}.")
