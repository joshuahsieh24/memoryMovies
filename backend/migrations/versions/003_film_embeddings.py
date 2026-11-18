"""Add film_embeddings with an HNSW index for semantic film search

Revision ID: 003
Revises: 002
Create Date: 2026-11-17 00:00:00.000000
"""
from alembic import op

revision = "003"
down_revision = "002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.execute(
        """
        CREATE TABLE film_embeddings (
            film_id UUID PRIMARY KEY REFERENCES films(id) ON DELETE CASCADE,
            embedding vector(384) NOT NULL,
            model_version VARCHAR(100) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
        """
    )
    # Vectors are L2-normalised, so cosine distance is the ranking metric.
    # m / ef_construction are the pgvector defaults, written out so they are
    # visible and tunable here.
    op.execute(
        """
        CREATE INDEX ix_film_embeddings_embedding_hnsw
        ON film_embeddings
        USING hnsw (embedding vector_cosine_ops)
        WITH (m = 16, ef_construction = 64)
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS film_embeddings")
