# Still

A personal cinema archive for memory, meaning, and taste over time.

---

Still is built around a simple idea: films don't just get watched and rated. They attach themselves to specific chapters of life — who you were when you first saw something, why a particular film found you at a particular time, what stayed with you years later on a rewatch. Still is a private archive that holds all of that.

It is not a review site, not a social network, not a recommendation engine. It is a film journal with a real ML layer for understanding your taste.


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
| Film index | pgvector HNSW over 5,000 film embeddings | Search by description, ranked in SQL |
| Observability | Prometheus, Grafana | Request rate, latency, errors from `/metrics` |
| Infrastructure | Docker Compose locally; Terraform + Kubernetes manifests for AWS EKS | Reproducible stack (EKS config validated, not deployed) |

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
├── backend/
│   ├── app/
│   │   ├── api/routes/    FastAPI route handlers (thin)
│   │   ├── services/      Business logic layer
│   │   ├── repositories/  Data access layer (no raw SQL in routes)
│   │   ├── models/        SQLAlchemy ORM models
│   │   ├── schemas/       Pydantic request/response schemas
│   │   ├── ml/            Embedding, theme, clustering, resurfacing pipelines
│   │   └── metrics.py     Prometheus middleware and /metrics
│   ├── scripts/           seed_films.py (film index), benchmark_search.py (latency)
│   ├── tests/             pytest suite for semantic search and metrics
│   └── migrations/        Alembic version-controlled migrations
│
├── monitoring/            Prometheus scrape config, Grafana datasource + dashboard
├── infra/terraform/       VPC, EKS cluster + node group, ECR (validated, not deployed)
└── k8s/                   Kubernetes manifests: backend, frontend, Postgres, Prometheus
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
film_embeddings  — 384-dim pgvector embeddings of film title + genres + overview, HNSW-indexed
extracted_themes — theme scores per entry (longing, tenderness, grief, becoming, ...)
analysis_snapshots — full taste analysis output, stored as JSONB
resurfaced_memories — pre-computed memory lane items with reason_type and display_text
```

Full schema in `backend/migrations/versions/` (`001_initial_schema.py` onwards).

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

### Quick start with Docker Compose

```bash
cp .env.example .env            # TMDB_API_KEY is optional for semantic search
docker compose up -d            # db, backend, frontend, prometheus, grafana
docker compose exec backend alembic upgrade head
docker compose exec backend python -m scripts.seed_films   # builds the film index
```

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| API docs | http://localhost:8000/api/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3001 |

The manual setup below does the same without Docker.

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+ with pgvector extension
- TMDb API key (free at themoviedb.org) — needed for title search and for saving films that are not in the local index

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
| GET | `/api/search/semantic` | Search the local film index by description (`q`, `limit`) |
| GET | `/api/search/semantic/stats` | Size of the film index, model, index type |
| POST | `/api/films/` | Save a film to the archive |
| GET | `/api/films/` | List archived films |
| GET | `/api/films/{id}` | Film detail with diary entries |
| POST | `/api/diary/` | Create a diary entry |
| PUT | `/api/diary/{id}` | Update a diary entry |
| GET | `/api/memory-lane/` | All memory lane modules |
| GET | `/api/taste/` | Latest analysis snapshot |
| POST | `/api/taste/generate` | Trigger ML analysis pipeline |
| GET | `/api/tags/` | List user tags |
| GET | `/metrics` | Prometheus metrics |

---

## Semantic film search

TMDb search finds a film when you know its title. The local index finds it when you only remember what it was about: *"samurai defend a village from bandits"* returns Seven Samurai, *"two people fall in love over one night walking around Vienna"* returns Before Sunrise.

**What it is**

- `backend/scripts/seed_films.py` loads 5,000 films into `films` and embeds each one (title, genres, overview) with the same `all-MiniLM-L6-v2` model the diary pipeline uses. Vectors go into `film_embeddings` as `vector(384)`.
- Migration `003` creates an HNSW index on that column (`vector_cosine_ops`, `m = 16`, `ef_construction = 64`).
- `GET /api/search/semantic?q=...&limit=20` embeds the query and ranks in Postgres with `ORDER BY embedding <=> :query LIMIT :k`, with `hnsw.ef_search = 100`. Nothing is ranked in Python. `EXPLAIN ANALYZE` on the application's statement shows an index scan on the HNSW index.
- On the Search page, switch from **By title** to **By description**. Results can be saved to the archive like any other film, and this path makes no TMDb call.

**Where the films come from.** No TMDb key is needed. The seed script streams a public export of TMDb metadata from Hugging Face ([`HenryWaltson/TMDB-IMDB-Movies-Dataset`](https://huggingface.co/datasets/HenryWaltson/TMDB-IMDB-Movies-Dataset), pinned to one revision). That dataset declares no licence, so none of it is committed here; the script downloads it at run time and stops once it has enough rows. The file is ordered by TMDb vote count, so the index holds the 5,000 most-voted films. The underlying metadata is TMDb's; this project uses it but is not endorsed or certified by TMDb.

**Run it**

```bash
docker compose exec backend alembic upgrade head
docker compose exec backend python -m scripts.seed_films            # --limit N to change the size
curl "http://localhost:8000/api/search/semantic?q=astronauts+travel+through+a+wormhole&limit=5"
docker compose exec backend pytest
```

**Measured** (2026-11-17, on the machine described under Latency)

- Seed: 5,000 films read and inserted, 5,000 embedded in 45.7 s on CPU. `GET /api/search/semantic/stats` reports `films_indexed: 5000`.
- Tests: 17 passed. They run against a real Postgres with pgvector, in a throwaway `still_test` database that is migrated with Alembic and dropped afterwards. They cover ranking, ordering, limits, validation, the saved flag, the index definition and `/metrics`.

It is a small general-purpose model, and it shows: *"a lonely robot cleaning up an abandoned Earth"* ranks WALL·E fourteenth. The search is good at subject matter and weaker at tone.

---

## Latency

`backend/scripts/benchmark_search.py` times the semantic search endpoint from the client side: HTTP round trip, query embedding, the pgvector query and JSON serialisation.

| Clients | Requests | p50 | p95 | p99 |
|---|---|---|---|---|
| 1 (sequential) | 500 | 11.9 ms | 14.3 ms | 16.4 ms |
| 4 concurrent | 500 | 52.0 ms | 59.1 ms | 76.7 ms |

**Method**

- 5,000 films in the index, `limit=20`.
- 500 measured requests after 30 warm-up requests. Every query is different (generated from a fixed seed, none repeated, warm-up included), and nothing in the request path caches results.
- Percentiles are nearest-rank over the per-request wall times. No errors in either run.
- Hardware: AMD Ryzen 9 9900X (12 cores / 24 threads), 32 GB RAM, Windows 11. The stack ran in Docker Engine 29.5 inside WSL2 (20 vCPUs visible to containers). CPU inference, no GPU. The backend was the single uvicorn process from `docker-compose.yml`; the benchmark client ran on the same machine over localhost.
- Measured on 2026-11-17. Two earlier sequential runs gave p95 of 16.1 ms and 14.3 ms.

```bash
python backend/scripts/benchmark_search.py                    # sequential
python backend/scripts/benchmark_search.py --concurrency 4
```

Almost all of the time is the query embedding. The pgvector query itself executes in under a millisecond (0.65 ms in `EXPLAIN ANALYZE`). Throughput stayed between 72 and 82 requests per second however many clients there were, because one process embeds one query at a time on the CPU; that is why latency rises with concurrency. These are local numbers from one machine, not from a deployed cluster.

---

## Observability

The backend exposes Prometheus metrics at `/metrics` (`backend/app/metrics.py`):

- `http_requests_total{method, path, status}` — request count. `path` is the route template, so cardinality stays bounded.
- `http_request_duration_seconds{method, path}` — request latency histogram.
- `still_semantic_search_stage_seconds{stage}` — time spent embedding the query vs querying pgvector.

`docker compose up` also starts Prometheus (scraping the backend every 5 s, config in `monitoring/prometheus/`) and Grafana with a provisioned datasource and dashboard (`monitoring/grafana/`). The **Still API** dashboard shows request rate, p50/p95/p99 latency, p95 by route, 4xx/5xx error rate, responses by status, and semantic search time per stage.

```bash
docker compose up -d
# http://localhost:9090/targets   still-backend should be UP
# http://localhost:3001           Grafana, no login needed locally; Still API is the home dashboard
```

Checked on 2026-11-17: both Prometheus targets were `up`, the dashboard loaded with data in all ten panels under benchmark load, and failing requests showed up in the error-rate query.

---

## Infrastructure (AWS EKS)

**This infrastructure is validated but has not been deployed.** No `terraform plan` or `apply` has been run against an AWS account, and no cluster has ever run these manifests. What follows is configuration that passes static checks.

**What is there**

- `infra/terraform/` — a VPC (two public and two private subnets across two AZs, one NAT gateway), an EKS cluster with a managed node group in the private subnets, IAM roles, an OIDC provider, the EBS CSI add-on, and ECR repositories for the backend and frontend images. Plain `aws_*` resources, no third-party modules.
- `k8s/` — Kustomize manifests for the backend (migrations as an init container, two replicas, health probes), the frontend, Postgres with pgvector as a StatefulSet on a gp3 volume, and Prometheus with a pod-discovery scrape config that picks up the backend through `prometheus.io/*` annotations. Secrets are not in the repo; `k8s/configmap.yaml` shows the `kubectl create secret` command.

**How it was checked** (2026-11-17, no AWS credentials involved)

```bash
cd infra/terraform
docker run --rm -v "$PWD:/workspace" -w /workspace hashicorp/terraform:1.9.8 fmt -check -recursive
docker run --rm -v "$PWD:/workspace" -w /workspace hashicorp/terraform:1.9.8 init -backend=false
docker run --rm -v "$PWD:/workspace" -w /workspace hashicorp/terraform:1.9.8 validate
cd ../..
kubectl kustomize k8s | docker run --rm -i ghcr.io/yannh/kubeconform:v0.6.7 -strict -summary -kubernetes-version 1.34.0 -
```

- `terraform fmt -check`: no changes needed. `terraform validate` (AWS provider 5.100.0): `Success! The configuration is valid.`
- `kubectl kustomize` renders 15 objects; kubeconform: `Valid: 15, Invalid: 0, Errors: 0`.
- The production frontend image (`frontend/Dockerfile`) builds.

**What a real deployment would still need:** an AWS account and a remote state backend, images pushed to ECR, a supported `kubernetes_version`, an ingress with TLS in place of the two plain load balancers, and probably RDS for PostgreSQL instead of the in-cluster database (see the note in `k8s/postgres.yaml`). Grafana is only in the Compose stack.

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
