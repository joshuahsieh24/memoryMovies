def test_metrics_endpoint_exposes_request_latency_histogram(client):
    assert client.get("/api/search/semantic", params={"q": "a boxer"}).status_code == 200
    assert client.get("/api/search/semantic").status_code == 422

    response = client.get("/metrics")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    body = response.text

    # Labelled by route template, not raw URL.
    assert 'http_request_duration_seconds_bucket{le="0.1",method="GET",path="/api/search/semantic"}' in body
    assert 'http_requests_total{method="GET",path="/api/search/semantic",status="200"}' in body
    assert 'http_requests_total{method="GET",path="/api/search/semantic",status="422"}' in body
    assert 'still_semantic_search_stage_seconds_count{stage="embed"}' in body
    assert 'still_semantic_search_stage_seconds_count{stage="db"}' in body
    # The scrape itself is not counted.
    assert 'path="/metrics"' not in body
