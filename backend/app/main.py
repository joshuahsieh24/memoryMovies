from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import get_settings
from .api.routes import search, films, diary, memory_lane, taste
from .metrics import PrometheusMiddleware, metrics_response

settings = get_settings()

app = FastAPI(
    title="Still API",
    description="Personal cinema archive — memory, meaning, and taste over time.",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Added last so it wraps everything else and times the whole request.
app.add_middleware(PrometheusMiddleware)

app.include_router(search.router, prefix="/api")
app.include_router(films.router, prefix="/api")
app.include_router(diary.router, prefix="/api")
app.include_router(memory_lane.router, prefix="/api")
app.include_router(taste.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "still-api"}


@app.get("/metrics", include_in_schema=False)
def metrics():
    """Prometheus scrape endpoint."""
    return metrics_response()
