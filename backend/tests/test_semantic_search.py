import pytest
from sqlalchemy import text

from .conftest import FILMS

URL = "/api/search/semantic"


def titles(response):
    return [film["title"] for film in response.json()]


@pytest.mark.parametrize(
    "query, expected",
    [
        ("astronauts travel through a wormhole to save mankind", "Event Horizon Run"),
        ("a crew plans a casino robbery", "Vault Nine"),
        ("haunted house terrorises a family", "Hollow Pines"),
        ("a pet finds its way home", "Paws Across the Prairie"),
        ("reporter exposes political corruption", "Ledger"),
    ],
)
def test_most_relevant_film_ranks_first(client, query, expected):
    response = client.get(URL, params={"q": query})
    assert response.status_code == 200
    assert titles(response)[0] == expected


def test_results_are_ordered_by_score_and_shaped_like_search_results(client):
    response = client.get(URL, params={"q": "an old fighter returns to the ring"})
    assert response.status_code == 200
    results = response.json()

    assert len(results) == len(FILMS)  # fewer films than the default limit
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)
    assert all(-1.0 <= s <= 1.0 for s in scores)

    top = results[0]
    assert top["title"] == "Ringside"
    assert top["tmdb_id"] == 900005
    assert top["release_year"] == "1989"
    assert top["genres"] == ["Drama", "Sport"]
    assert top["is_saved"] is False
    assert top["saved_film_id"]  # the film's id in the local index


def test_limit_is_respected(client):
    response = client.get(URL, params={"q": "war", "limit": 3})
    assert response.status_code == 200
    assert len(response.json()) == 3


@pytest.mark.parametrize(
    "params",
    [{}, {"q": ""}, {"q": "   "}, {"q": "war", "limit": 0}, {"q": "war", "limit": 51}, {"q": "x" * 501}],
)
def test_invalid_requests_are_rejected(client, params):
    assert client.get(URL, params=params).status_code == 422


def test_is_saved_reflects_the_users_archive(client, db):
    first = client.get(URL, params={"q": "romantic comedy by the sea", "limit": 1}).json()[0]
    assert first["title"] == "The Copper Kettle"
    assert first["is_saved"] is False

    # The request above created the demo user (get_current_user_id).
    db.execute(
        text(
            "INSERT INTO user_films (user_id, film_id) "
            "SELECT '00000000-0000-0000-0000-000000000001', id FROM films WHERE tmdb_id = :t"
        ),
        {"t": first["tmdb_id"]},
    )
    db.commit()
    try:
        again = client.get(URL, params={"q": "romantic comedy by the sea", "limit": 3}).json()
        assert again[0]["title"] == "The Copper Kettle"
        assert again[0]["is_saved"] is True
        assert all(r["is_saved"] is False for r in again[1:])
    finally:
        db.execute(text("DELETE FROM user_films"))
        db.commit()


def test_stats_report_the_index_size(client):
    response = client.get(f"{URL}/stats")
    assert response.status_code == 200
    body = response.json()
    assert body["films_indexed"] == len(FILMS)
    assert body["model"] == "all-MiniLM-L6-v2"
    assert body["dimensions"] == 384


def test_ranking_runs_on_the_hnsw_index(seeded, db):
    """The index exists with the cosine operator class, and the search query can use it."""
    indexdef = db.execute(
        text("SELECT indexdef FROM pg_indexes WHERE indexname = 'ix_film_embeddings_embedding_hnsw'")
    ).scalar_one()
    assert "USING hnsw" in indexdef and "vector_cosine_ops" in indexdef

    # With eight rows the planner would rather scan the table, so take that
    # option away and check the ORDER BY <=> ... LIMIT shape is index-servable.
    vector = "[" + ",".join(["0.05"] * 384) + "]"
    db.execute(text("SET LOCAL enable_seqscan = off"))
    plan = "\n".join(
        row[0]
        for row in db.execute(
            text(
                "EXPLAIN SELECT film_id FROM film_embeddings "
                "ORDER BY embedding <=> CAST(:v AS vector) LIMIT 5"
            ),
            {"v": vector},
        )
    )
    db.rollback()
    assert "ix_film_embeddings_embedding_hnsw" in plan
