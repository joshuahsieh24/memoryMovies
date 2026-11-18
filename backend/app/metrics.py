"""
Prometheus instrumentation.

Every HTTP request is counted and timed, labelled by method, route template
(not the raw URL, so label cardinality stays bounded) and status code.
Semantic search additionally reports how long the embedding and the database
stages took, which is where its latency actually goes.
"""

from __future__ import annotations
import time

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.responses import Response

# Finer than the client defaults below 250 ms, where this API's requests live.
LATENCY_BUCKETS = (
    0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.15, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0,
)

REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "HTTP requests handled, by method, route template and status code.",
    ["method", "path", "status"],
)

REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds, by method and route template.",
    ["method", "path"],
    buckets=LATENCY_BUCKETS,
)

SEARCH_STAGE_SECONDS = Histogram(
    "still_semantic_search_stage_seconds",
    "Time spent in each stage of a semantic film search (embed, db).",
    ["stage"],
    buckets=(0.001, 0.0025, 0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 1.0),
)

_SKIP_PATHS = {"/metrics"}


class PrometheusMiddleware:
    """Pure ASGI middleware: one counter increment and one observation per request."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] in _SKIP_PATHS:
            await self.app(scope, receive, send)
            return

        status = 500  # what the client sees if the app raises before responding
        start = time.perf_counter()

        async def send_wrapper(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            elapsed = time.perf_counter() - start
            # The router stores the matched route on the scope; its path is the
            # template ("/api/films/{film_id}"). Unmatched requests share a label.
            route = scope.get("route")
            path = getattr(route, "path", None) or "unmatched"
            method = scope["method"]
            REQUESTS_TOTAL.labels(method=method, path=path, status=str(status)).inc()
            REQUEST_DURATION_SECONDS.labels(method=method, path=path).observe(elapsed)


def metrics_response() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
