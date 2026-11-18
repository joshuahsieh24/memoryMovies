"""
Integration fixtures: the tests run against a real Postgres with pgvector,
because the thing under test is a pgvector distance query.

A throwaway database (`<name>_test`) is created next to the configured one,
migrated with Alembic, and dropped afterwards. The dev database is never
touched. Run with the `db` service up:

    docker compose exec backend pytest
"""

import os
import pathlib
import uuid

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

BACKEND_DIR = pathlib.Path(__file__).resolve().parents[1]

_base_url = make_url(os.environ.get("DATABASE_URL", "postgresql://still:still@localhost:5432/still"))
_test_url = _base_url.set(database=f"{_base_url.database}_test")

# Must happen before anything imports app.config / app.database.
os.environ["DATABASE_URL"] = _test_url.render_as_string(hide_password=False)

# Small on purpose: enough distinct subjects that the right film is unambiguous.
FILMS = [
    (900001, "Event Horizon Run", "1998-05-01", ["Science Fiction", "Adventure"],
     "A crew of astronauts pilots a spacecraft through a wormhole near Saturn to find a new home for humanity."),
    (900002, "The Copper Kettle", "2004-09-12", ["Comedy", "Romance"],
     "A shy baker and a food critic fall in love over one summer in a small seaside town."),
    (900003, "Vault Nine", "2011-03-03", ["Crime", "Thriller"],
     "A retired safecracker assembles a crew to rob a casino vault during a championship boxing match."),
    (900004, "Hollow Pines", "2016-10-21", ["Horror"],
     "A family moves into an isolated farmhouse where a ghost torments the children at night."),
    (900005, "Ringside", "1989-02-17", ["Drama", "Sport"],
     "An ageing boxer trains for one last title fight while trying to repair things with his son."),
    (900006, "Paws Across the Prairie", "1995-06-30", ["Family", "Adventure"],
     "A lost dog crosses mountains and rivers to find its way back to the family that loves it."),
    (900007, "The Last Dispatch", "1962-11-08", ["War", "Drama"],
     "Soldiers hold a bridge against overwhelming odds in the final winter of the Second World War."),
    (900008, "Ledger", "2019-01-25", ["Drama"],
     "A journalist uncovers a bribery scandal reaching from city hall to the office of the governor."),
]


@pytest.fixture(scope="session")
def migrated_db():
    admin = create_engine(_base_url, isolation_level="AUTOCOMMIT")
    name = _test_url.database
    with admin.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        conn.execute(text(f'CREATE DATABASE "{name}"'))

    from alembic import command
    from alembic.config import Config

    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    command.upgrade(cfg, "head")  # env.py reads DATABASE_URL, i.e. the test database

    yield

    from app.database import engine

    engine.dispose()
    with admin.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
    admin.dispose()


@pytest.fixture(scope="session")
def seeded(migrated_db):
    """Insert the fixture films and index them with the real embedding model."""
    from app.database import SessionLocal
    from app.models.film import Film
    from scripts.seed_films import index_films

    db = SessionLocal()
    try:
        for tmdb_id, title, released, genres, overview in FILMS:
            db.add(Film(id=uuid.uuid4(), tmdb_id=tmdb_id, title=title, release_date=released,
                        genres=genres, overview=overview))
        db.commit()
        assert index_films(db, log=lambda _msg: None) == len(FILMS)
    finally:
        db.close()


@pytest.fixture()
def db(migrated_db):
    from app.database import SessionLocal

    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(scope="session")
def client(seeded):
    from fastapi.testclient import TestClient
    from app.main import app

    with TestClient(app) as test_client:
        yield test_client
