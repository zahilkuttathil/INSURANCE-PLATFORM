"""@agent_only endpoint tests."""
from __future__ import annotations
from fastapi.testclient import TestClient
from api.security.jwt import create_access_token

def test_agent_only_accepts_copilot_jwt(client: TestClient, copilot_token: str) -> None:
    resp = client.get("/api/whoami", headers={"Authorization": f"Bearer {copilot_token}"})
    assert resp.status_code == 200
    assert resp.json()["agent_type"] == "copilot"

def test_agent_only_rejects_missing_token(client: TestClient) -> None:
    resp = client.get("/api/whoami")
    assert resp.status_code == 401

def test_payment_scope_required(client: TestClient, settings) -> None:
    token = create_access_token(subject="reader", agent_type="copilot", scopes=["claims:write"], settings=settings)
    resp = client.post("/api/payments", headers={"Authorization": f"Bearer {token}"}, json={"claim_id":"00000000-0000-0000-0000-000000000001","amount":"1.00"})
    assert resp.status_code == 403

def test_claim_approve_scope_required(client: TestClient, settings) -> None:
    token = create_access_token(subject="pay-only", agent_type="copilot", scopes=["payment:initiate"], settings=settings)
    resp = client.post("/api/claims/00000000-0000-0000-0000-000000000001/approve", headers={"Authorization": f"Bearer {token}"}, json={"reason":"ok"})
    assert resp.status_code == 403
