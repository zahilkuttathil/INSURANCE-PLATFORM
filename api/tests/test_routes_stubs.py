"""Router stub tests — confirm endpoints exist and return 501."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_list_claims_stub(client: TestClient) -> None:
    resp = client.get("/api/claims")
    assert resp.status_code == 501
    body = resp.json()
    detail = body.get("detail")
    if isinstance(detail, dict):
        assert detail.get("error") == "not_implemented"
        assert detail.get("endpoint") == "/api/claims"
        assert detail.get("phase") == "phase-1"
    else:
        assert body.get("error") == "not_implemented"


def test_list_policies_stub(client: TestClient) -> None:
    resp = client.get("/api/policies")
    assert resp.status_code == 501


def test_underwriting_analyze_stub(client: TestClient) -> None:
    resp = client.post(
        "/api/underwriting/analyze",
        json={"application_id": "00000000-0000-0000-0000-000000000001"},
    )
    assert resp.status_code == 501


def test_reference_data_unknown_system_404(client: TestClient) -> None:
    resp = client.get("/api/reference-data/madeup-system")
    assert resp.status_code == 404


def test_openapi_lists_all_routers(client: TestClient) -> None:
    resp = client.get("/openapi.json")
    assert resp.status_code == 200
    paths = resp.json()["paths"]
    for needle in (
        "/health",
        "/api/version",
        "/api/claims",
        "/api/policies",
        "/api/underwriting/analyze",
        "/api/payments",
        "/api/reference-data",
        "/api/mortgage/applications",
    ):
        assert needle in paths, f"missing route: {needle}"
