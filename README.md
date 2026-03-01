# Still

A personal cinema archive for memory, meaning, and taste over time.

---

Still is built around a simple idea: films don't just get watched and rated. They attach themselves to specific chapters of life — who you were when you first saw something, why a particular film found you at a particular time, what stayed with you years later on a rewatch. Still is a private archive that holds all of that.

It is not a review site, not a social network, not a recommendation engine. It is a film journal with a real ML layer for understanding your taste.

---

## Screenshots

> *Add screenshots here after running the project. Key screens: Search, Archive, Film Detail with entries, Memory Lane modules, Taste analysis.*

---

## What makes this project different

Most film apps are databases. Still is a memory system.

The distinction shows up in three ways:

1. **The diary model is designed around meaning, not metadata.** Fields like `what_stayed_with_you` and `why_now` are first-class — not afterthoughts. The schema treats a single rewatch as potentially more meaningful than ten new films.

2. **The ML layer earns its claims.** Theme extraction uses semantic similarity between diary text and anchored theme vectors. Taste clusters are produced by K-means over sentence-transformer embeddings with silhouette-score auto-selection of k. The system distinguishes between film-level inferences (from genre/overview) and user-level evidence (from actual written reflections). Nothing is invented.

3. **Memory Lane is the product centerpiece.** It surfaces entries by anniversary logic, seasonal patterns, semantic echo detection across time, and "forgotten but meaningful" scoring. It does this through a real resurfacing pipeline, not random selection.

---

## Tech stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | Next.js 14 (App Router), TypeScript, Tailwind CSS | Modern, type-safe, recruiter-legible |
| UI components | Custom + shadcn/ui | Consistent, unstyled base |
| Backend | FastAPI, Python 3.11 | Clean API layer, async-capable |
| ORM | SQLAlchemy 2.x | Strong typing, migration support |
| Database | PostgreSQL 15 + pgvector | Relational model + vector similarity |
| Migrations | Alembic | Version-controlled schema |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) | Fast, 384-dim, high quality |
| ML pipeline | PyTorch ecosystem, scikit-learn | Real clustering, similarity search |
| Movie data | TMDb API | Real posters, real metadata |

---

## Architecture

```
still/
├── frontend/          Next.js App Router application
│   ├── src/app/       Pages (search, archive, film/[id], memory-lane, taste)
│   ├── src/components/ FilmCard, DiaryEntryForm, MemoryModule, TasteInsightCard
│   ├── src/lib/       API client, utils, hooks
│   └── src/types/     Shared TypeScript types
│
└── backend/
    ├── app/
    │   ├── api/routes/    FastAPI route handlers (thin)
    │   ├── services/      Business logic layer
    │   ├── repositories/  Data access layer (no raw SQL in routes)
    │   ├── models/        SQLAlchemy ORM models
    │   ├── schemas/       Pydantic request/response schemas
    │   └── ml/            Embedding, theme, clustering, resurfacing pipelines
    └── migrations/        Alembic version-controlled migrations
```

The backend follows a strict three-layer architecture: routes call services, services call repositories, repositories call the ORM. ML pipelines run as background tasks triggered by the `/taste/generate` endpoint.

---

## Data model (key tables)

```
films            — cached TMDb metadata (tmdb_id, title, poster_path, genres, director, ...)
diary_entries    — the core (watched_on, short_note, reflection_text, what_stayed_with_you, why_now, ...)
life_chapters    — named time periods (college, first job, berlin year, ...)
tags             — user-defined labels
entry_embeddings — 384-dim pgvector embeddings of entry text
extracted_themes — theme scores per entry (longing, tenderness, grief, becoming, ...)
analysis_snapshots — full taste analysis output, stored as JSONB
resurfaced_memories — pre-computed memory lane items with reason_type and display_text
```

Full schema in `backend/migrations/versions/001_initial_schema.py`.

---

## ML pipeline

The analysis pipeline (`backend/app/ml/`) has four stages:

**1. Embedding** (`embeddings.py`)
Encodes the concatenation of `short_note + reflection_text + what_stayed_with_you + why_now + tags` for each diary entry using `all-MiniLM-L6-v2`. Vectors are stored in pgvector for fast retrieval.

**2. Theme extraction** (`themes.py`)
Defines 12 theme anchors as descriptive text (e.g., "longing desire yearning nostalgia separation wanting what cannot be had"). Each anchor is embedded once at startup. Per-entry theme scores are cosine similarities between the entry vector and each anchor vector. Scores are aggregated per user to find dominant themes, with supporting entry text attached as evidence. Film-level signals (genres, overview keywords) are used only as secondary evidence, clearly labeled.

**3. Clustering** (`clustering.py`)
Runs K-means (k=2..6) over user entry embeddings, selects k by silhouette score. Cluster labels are generated by finding the closest theme anchor to each cluster centroid. Members are listed with film titles and entry excerpts.

**4. Memory resurfacing** (`memory_resurfacing.py`)
Four resurfacing strategies:
- `anniversary`: entries from same calendar week in past years
- `seasonal`: entries with strong seasonal signal (month buckets) matching current season
- `echo`: semantically similar entries to the most recent entry (cosine > 0.72)
- `forgotten`: entries with high semantic richness but no recent rewatches or tags

Results are stored in `resurfaced_memories` with `reason_type` and a display string.

---

## Setup

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+ with pgvector extension
- TMDb API key (free at themoviedb.org)

### 1. Clone and configure

```bash
git clone <repo>
cd still
cp .env.example .env
# Fill in TMDB_API_KEY and DATABASE_URL
```

### 2. Database

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
```

### 3. Backend

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:3000`.

---

## API overview

| Method | Path | Description |
|---|---|---|
| GET | `/api/search/movies` | Search TMDb by query |
| POST | `/api/films/` | Save a film to the archive |
| GET | `/api/films/` | List archived films |
| GET | `/api/films/{id}` | Film detail with diary entries |
| POST | `/api/diary/` | Create a diary entry |
| PUT | `/api/diary/{id}` | Update a diary entry |
| GET | `/api/memory-lane/` | All memory lane modules |
| GET | `/api/taste/` | Latest analysis snapshot |
| POST | `/api/taste/generate` | Trigger ML analysis pipeline |
| GET | `/api/tags/` | List user tags |

---

## Tradeoffs and future work

**Deliberate scope cuts:**
- Single-user demo (no auth). The schema is multi-user ready — adding JWT auth is a one-day task.
- No real-time features. Memory Lane modules are pre-computed and cached.
- No social layer. This is intentional — the product is private by design.

**If I had more time:**
- Streaming analysis progress via SSE
- "Then vs now" drift detection using embedding distance between two entries for the same film
- A richer temporal visualization (year-on-year taste map)
- Fine-tuned theme anchors using a small labeled set of entries

---

## Why this project stands out

Film trackers are common. This one is architecturally different:

- The data model takes private meaning seriously as a first-class concern
- The ML layer is evidence-grounded and makes no claims it can't support
- The memory resurfacing engine is original product thinking, not a tutorial feature
- The design system prioritizes restraint over novelty — harder than it sounds
- The backend architecture (route → service → repository → model) is production-style, not hackathon-style

The project demonstrates product taste, backend depth, applied ML/NLP, and the ability to ship something that feels finished.
