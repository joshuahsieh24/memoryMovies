"""
Latency benchmark for GET /api/search/semantic.

Sends a few hundred *different* natural-language queries (no query is sent
twice, warm-up included, so nothing can be answered from a cache), times each
request end to end from the client side, and prints p50 / p95 / p99.

Standard library only, so it runs from the host without installing anything:

    python backend/scripts/benchmark_search.py
    python backend/scripts/benchmark_search.py --queries 500 --warmup 30 --concurrency 4

Percentiles use the nearest-rank method on the sorted per-request latencies.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import platform
import random
import sys
import threading
import time
from urllib.parse import quote, urlsplit

MOODS = [
    "a quiet", "a tense", "a funny", "a heartbreaking", "a slow-burning", "a violent",
    "a dreamlike", "a nostalgic", "a bleak", "an uplifting", "a claustrophobic", "a romantic",
    "a darkly comic", "a melancholy", "a suspenseful", "a tender", "an epic", "a surreal",
    "a gritty", "a whimsical",
]
KINDS = [
    "drama", "thriller", "comedy", "science fiction story", "horror film", "love story",
    "war film", "western", "animated adventure", "crime saga", "mystery", "coming-of-age story",
    "road movie", "heist film", "family film", "documentary-style film", "fantasy epic",
    "courtroom drama", "sports film", "musical",
]
SUBJECTS = [
    "a father and daughter reconnecting", "astronauts stranded far from Earth",
    "a detective hunting a serial killer", "two strangers who meet on a train",
    "a robot learning what it means to be human", "soldiers behind enemy lines",
    "a small town hiding a dark secret", "a chef chasing perfection",
    "friends growing apart after school ends", "a woman starting over in a new city",
    "a crew planning one last robbery", "a child who can see ghosts",
    "survivors after the end of the world", "a musician on the edge of fame",
    "a family road trip that goes wrong", "a lawyer defending an innocent man",
    "a boxer making a comeback", "a spy who can trust no one",
    "an immigrant family building a new life", "a marriage quietly falling apart",
    "teenagers trapped in a time loop", "a journalist exposing corruption",
    "a king losing his grip on power", "pirates searching for lost treasure",
    "a scientist whose experiment goes too far", "a widow grieving her husband",
    "rival magicians obsessed with one trick", "a hacker who discovers reality is fake",
    "a dog finding its way home", "an old man looking back on his life",
    "a con artist falling for the mark", "a teacher who changes her students' lives",
    "a ship sinking in the north Atlantic", "a haunted house and the family inside it",
    "a prisoner planning an escape", "siblings fighting over an inheritance",
    "a monster terrorising a coastal town", "a dancer consumed by ambition",
    "a poor boy who enters a strange factory", "a soldier returning home from war",
]
SETTINGS = [
    "in Tokyo", "in rural France", "in 1970s New York", "during the Second World War",
    "in the distant future", "on a remote island", "in a snowbound hotel", "in the American South",
    "in medieval England", "aboard a spaceship", "in a single night", "over one long summer",
    "in the desert", "in post-war Italy", "under a dictatorship", "in a high school",
    "at sea", "in a crumbling mansion", "in Los Angeles", "in the Himalayas",
]
FREEFORM = [
    "movies like a fever dream you can't quite remember",
    "something to watch when you miss home",
    "films about memory and forgetting",
    "what it feels like to be young and lost",
    "the loneliness of big cities",
    "stories where the villain is right",
    "an unlikely friendship between a child and an outsider",
    "betrayal among old friends",
    "first love and the summer it ended",
    "people who can't say what they mean",
    "revenge that costs everything",
    "the last days of a dying town",
    "talking animals on a big adventure",
    "space battles and rebel alliances",
    "a wedding that goes horribly wrong",
    "obsession with a chess game",
    "the rise and fall of a gangster",
    "a virus wipes out most of humanity",
    "dinosaurs brought back to life",
    "artificial intelligence turns against its makers",
]


def build_queries(n: int, seed: int) -> list[str]:
    """`n` distinct queries: free-form ones first, then sampled combinations."""
    rng = random.Random(seed)
    queries = list(FREEFORM)
    seen = set(queries)
    while len(queries) < n:
        parts = [rng.choice(MOODS), rng.choice(KINDS), "about", rng.choice(SUBJECTS)]
        if rng.random() < 0.6:
            parts.append(rng.choice(SETTINGS))
        q = " ".join(parts)
        if q not in seen:
            seen.add(q)
            queries.append(q)
    rng.shuffle(queries)
    return queries[:n]


def percentile(sorted_values: list[float], pct: float) -> float:
    """Nearest-rank percentile."""
    if not sorted_values:
        return float("nan")
    rank = max(1, -(-len(sorted_values) * pct // 100))  # ceil
    return sorted_values[int(rank) - 1]


class Client:
    """One keep-alive HTTP connection."""

    def __init__(self, base_url: str):
        parts = urlsplit(base_url)
        self.host = parts.hostname or "localhost"
        self.port = parts.port or 80
        self.conn = http.client.HTTPConnection(self.host, self.port, timeout=60)

    def get(self, path: str) -> tuple[int, bytes, float]:
        start = time.perf_counter()
        self.conn.request("GET", path)
        resp = self.conn.getresponse()
        body = resp.read()
        return resp.status, body, time.perf_counter() - start

    def search(self, query: str, limit: int) -> tuple[int, int, float]:
        status, body, elapsed = self.get(f"/api/search/semantic?q={quote(query)}&limit={limit}")
        results = len(json.loads(body)) if status == 200 else 0
        return status, results, elapsed


def run(base_url: str, queries: list[str], limit: int, concurrency: int):
    latencies: list[float] = []
    errors: list[str] = []
    lock = threading.Lock()
    cursor = iter(queries)

    def worker():
        client = Client(base_url)
        while True:
            with lock:
                query = next(cursor, None)
            if query is None:
                return
            try:
                status, results, elapsed = client.search(query, limit)
            except Exception as exc:  # connection-level failure
                with lock:
                    errors.append(f"{query!r}: {exc}")
                client = Client(base_url)
                continue
            with lock:
                if status != 200 or results == 0:
                    errors.append(f"{query!r}: status={status} results={results}")
                else:
                    latencies.append(elapsed)

    start = time.perf_counter()
    threads = [threading.Thread(target=worker) for _ in range(concurrency)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return latencies, errors, time.perf_counter() - start


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark the semantic search endpoint.")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="backend base URL")
    parser.add_argument("--queries", type=int, default=500, help="measured requests (all distinct)")
    parser.add_argument("--warmup", type=int, default=30, help="unmeasured requests sent first")
    parser.add_argument("--concurrency", type=int, default=1, help="parallel client connections")
    parser.add_argument("--limit", type=int, default=20, help="results per query")
    parser.add_argument("--seed", type=int, default=7, help="query sampling seed")
    args = parser.parse_args()

    all_queries = build_queries(args.queries + args.warmup, args.seed)
    warmup, measured = all_queries[:args.warmup], all_queries[args.warmup:]
    assert len(set(all_queries)) == len(all_queries)

    client = Client(args.url)
    status, body, _ = client.get("/api/search/semantic/stats")
    if status != 200:
        print(f"Could not read index stats from {args.url} (HTTP {status}).", file=sys.stderr)
        return 1
    stats = json.loads(body)
    if stats["films_indexed"] == 0:
        print("The index is empty. Run the seed script first.", file=sys.stderr)
        return 1

    for q in warmup:  # loads the model and fills the connection pool
        client.search(q, args.limit)

    latencies, errors, wall = run(args.url, measured, args.limit, args.concurrency)
    ms = sorted(x * 1000 for x in latencies)

    print(f"endpoint      GET {args.url}/api/search/semantic?limit={args.limit}")
    print(f"index         {stats['films_indexed']} films, {stats['model']} ({stats['dimensions']}d), {stats['index']}")
    print(f"client        {platform.system()} {platform.release()}, {os.cpu_count()} logical CPUs, Python {platform.python_version()}")
    print(f"requests      {len(measured)} distinct queries after {len(warmup)} warm-up, concurrency {args.concurrency}")
    print(f"ok / errors   {len(ms)} / {len(errors)}")
    if ms:
        print(f"throughput    {len(ms) / wall:.1f} req/s")
        print(f"latency ms    min {ms[0]:.1f}  mean {sum(ms) / len(ms):.1f}  max {ms[-1]:.1f}")
        print(f"p50           {percentile(ms, 50):.1f} ms")
        print(f"p95           {percentile(ms, 95):.1f} ms")
        print(f"p99           {percentile(ms, 99):.1f} ms")
    for e in errors[:5]:
        print(f"error         {e}", file=sys.stderr)
    return 1 if errors or not ms else 0


if __name__ == "__main__":
    sys.exit(main())
