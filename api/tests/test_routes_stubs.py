"""Phase 2 route availability tests."""
from __future__ import annotations
from fastapi.testclient import TestClient

def test_list_claims_implemented(client: TestClient) -> None:
    resp = client.get("/api/claims")
    assert resp.status_code == 200
    assert "items" in resp.json()

def test_list_policies_implemented(client: TestClient) -> None:
    resp = client.get("/api/policies")
    assert resp.status_code == 200

def test_underwriting_analyze_validates_missing_app(client: TestClient) -> None:
    resp = client.post("/api/underwriting/analyze", json={"application_id": "00000000-0000-0000-0000-000000000001"})
    assert resp.status_code == 404

def test_reference_data_unknown_system_404(client: TestClient) -> None:
    resp = client.get("/api/reference-data/madeup-system")
    assert resp.status_code == 404

def test_openapi_lists_all_routers(client: TestClient) -> None:
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    paths = resp.json()["paths"]
    for needle in ("/health", "/api/version", "/api/claims", "/api/policies", "/api/underwriting/analyze", "/api/payments", "/api/reference-data", "/api/mortgage/applications", "/api/underwriting/mortgage/evaluate"):
        assert needle in paths, f"missing route: {needle}"
