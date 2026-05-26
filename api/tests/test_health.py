"""Health endpoint smoke test."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_returns_200(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "insurance-fsi-api"
    assert "version" in body


def test_version_endpoint(client: TestClient) -> None:
    resp = client.get("/api/version")
    assert resp.status_code == 200
    body = resp.json()
    assert "name" in body and "version" in body


def test_correlation_header_round_trips(client: TestClient) -> None:
    resp = client.get("/health", headers={"X-Correlation-ID": "abc-123"})
    assert resp.status_code == 200
    assert resp.headers.get("X-Correlation-ID") == "abc-123"
