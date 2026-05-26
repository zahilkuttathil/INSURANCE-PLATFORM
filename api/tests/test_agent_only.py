"""@agent_only decorator tests via the /api/agent/whoami endpoint."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_agent_only_blocks_unauthenticated(client: TestClient) -> None:
    resp = client.get("/api/agent/whoami")
    assert resp.status_code == 401
    body = resp.json()
    # AuthMiddleware shape vs. exception-handler shape both have an "error" key
    assert "error" in body or "detail" in body


def test_agent_only_rejects_invalid_jwt(client: TestClient) -> None:
    resp = client.get(
        "/api/agent/whoami",
        headers={"Authorization": "Bearer this.is.not.valid"},
    )
    assert resp.status_code == 401


def test_agent_only_accepts_copilot_jwt(client: TestClient, copilot_token: str) -> None:
    resp = client.get(
        "/api/agent/whoami",
        headers={"Authorization": f"Bearer {copilot_token}"},
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["agent_id"] == "copilot-agent-test"
    assert body["agent_type"] == "copilot"
    assert "payment:initiate" in body["scopes"]


def test_agent_only_accepts_header_identity(client: TestClient) -> None:
    resp = client.get(
        "/api/agent/whoami",
        headers={"X-Agent-ID": "header-agent", "X-Agent-Type": "foundry"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["agent_id"] == "header-agent"
    assert body["agent_type"] == "foundry"


def test_agent_only_enforces_agent_type_and_scopes(client: TestClient, copilot_token: str) -> None:
    """POST /api/claims/{id}/payment requires agent_types=[copilot,foundry] and scope payment:initiate."""
    resp = client.post(
        "/api/claims/00000000-0000-0000-0000-000000000001/payment",
        headers={"Authorization": f"Bearer {copilot_token}"},
        json={
            "claim_id": "00000000-0000-0000-0000-000000000001",
            "amount": "10.00",
            "currency": "USD",
            "method": "ach",
        },
    )
    # Passes auth + scopes, hits the stub
    assert resp.status_code == 501
    body = resp.json()
    detail = body.get("detail")
    if isinstance(detail, dict):
        assert detail.get("error") == "not_implemented"
    else:
        assert body.get("error") == "not_implemented"


def test_agent_only_rejects_missing_scope(client: TestClient, settings) -> None:
    from api.security.jwt import create_access_token

    # Token with NO payment:initiate scope
    token = create_access_token(
        subject="copilot-no-scope",
        agent_type="copilot",
        scopes=["claims:read"],
        settings=settings,
    )
    resp = client.post(
        "/api/claims/00000000-0000-0000-0000-000000000001/payment",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "claim_id": "00000000-0000-0000-0000-000000000001",
            "amount": "10.00",
            "currency": "USD",
            "method": "ach",
        },
    )
    assert resp.status_code == 403


def test_agent_only_rejects_wrong_agent_type(client: TestClient, settings) -> None:
    from api.security.jwt import create_access_token

    token = create_access_token(
        subject="m365-bot",
        agent_type="m365_agent",
        scopes=["payment:initiate"],
        settings=settings,
    )
    resp = client.post(
        "/api/claims/00000000-0000-0000-0000-000000000001/payment",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "claim_id": "00000000-0000-0000-0000-000000000001",
            "amount": "10.00",
            "currency": "USD",
            "method": "ach",
        },
    )
    assert resp.status_code == 403
