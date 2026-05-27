from __future__ import annotations
import time
import uuid
from datetime import datetime, timedelta, timezone
import jwt
import pytest
from fastapi.testclient import TestClient
from api.config import get_settings
from api.main import app
from api.security.jwt import create_access_token


def headers(scopes=None, agent_type="copilot"):
    return {"Authorization": "Bearer " + create_access_token("phase4-agent", agent_type=agent_type, scopes=scopes or ["claims:write", "payment:initiate", "audit:read", "admin"], settings=get_settings())}

def claim_payload(**kw):
    data = {"claim_number": f"P4-{uuid.uuid4().hex[:10]}", "domain": "medical_professional", "claimed_amount": "123.45", "provider_name": "North Clinic"}
    data.update(kw)
    return data

def create_claim(client: TestClient, **kw):
    r = client.post("/api/claims", json=claim_payload(**kw))
    assert r.status_code == 201, r.text
    return r.json()


def test_security_headers_on_health(client: TestClient):
    r = client.get("/health")
    for h in ["Strict-Transport-Security", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Permissions-Policy", "Content-Security-Policy"]:
        assert h in r.headers

def test_security_headers_on_claims(client: TestClient):
    r = client.get("/api/claims")
    assert r.headers["X-Content-Type-Options"] == "nosniff"

def test_rate_limit_triggers_and_reset(client: TestClient):
    app.state.rate_limit_overrides = {"/api/version": 2}
    try:
        assert client.get("/api/version").status_code == 200
        assert client.get("/api/version").status_code == 200
        assert client.get("/api/version").status_code == 429
    finally:
        app.state.rate_limit_overrides = {}


def test_csrf_token_issued(client: TestClient):
    r = client.get("/api/security/csrf-token")
    assert r.status_code == 200 and r.json()["csrf_token"] and "csrf_token" in r.cookies


def test_csrf_cookie_flow_verified(client: TestClient):
    t = client.get("/api/security/csrf-token").json()["csrf_token"]
    r = client.post("/api/claims", cookies={"session": "cookie-auth", "csrf_token": t}, headers={"X-CSRF-Token": t}, json=claim_payload())
    assert r.status_code == 201


def test_csrf_cookie_flow_rejected(client: TestClient):
    r = client.post("/api/claims", cookies={"session": "cookie-auth"}, json=claim_payload())
    assert r.status_code == 403

@pytest.mark.parametrize("payload", ["<script>alert(1)</script>", "javascript:alert(1)", "x onerror=alert(1)"])
def test_xss_rejected(client: TestClient, payload: str):
    r = client.post("/api/claims", json=claim_payload(provider_name=payload))
    assert r.status_code == 422

@pytest.mark.parametrize("payload", ["../secret", "..\\secret", "~/secret"])
def test_path_traversal_rejected(client: TestClient, payload: str):
    r = client.post("/api/claims", json=claim_payload(provider_name=payload))
    assert r.status_code == 422

@pytest.mark.parametrize("payload", ["x' OR 1=1 --", "UNION SELECT password", "DROP TABLE claims"])
def test_sql_injection_rejected(client: TestClient, payload: str):
    r = client.post("/api/claims", json=claim_payload(provider_name=payload))
    assert r.status_code == 422


def test_audit_log_captures_claim_create(client: TestClient):
    c = create_claim(client)
    r = client.get("/api/audit/search", headers=headers(["audit:read"]), params={"resource": "claims"})
    assert r.status_code == 200
    assert any(i["action"] == "post" for i in r.json()["items"])


def test_audit_search_actor_filter(client: TestClient):
    create_claim(client)
    r = client.get("/api/audit/search", headers=headers(["audit:read"]), params={"actor": "anonymous"})
    assert r.status_code == 200 and all(i["actor"] == "anonymous" for i in r.json()["items"])


def test_audit_search_requires_agent(client: TestClient):
    assert client.get("/api/audit/search").status_code == 401


def test_audit_search_scope_required(client: TestClient):
    assert client.get("/api/audit/search", headers=headers(["claims:write"])).status_code == 403


def test_etag_returns_304(client: TestClient):
    r = client.get("/api/claims")
    assert "etag" in r.headers
    r2 = client.get("/api/claims", headers={"If-None-Match": r.headers["etag"]})
    assert r2.status_code == 304


def test_compression_applied_above_threshold(client: TestClient):
    for _ in range(8):
        create_claim(client, provider_name="Clinic " + "x" * 200)
    r = client.get("/api/claims", headers={"Accept-Encoding": "gzip"})
    assert r.headers.get("content-encoding") == "gzip"


def test_deep_health_components(client: TestClient):
    r = client.get("/health/deep")
    assert r.status_code == 200 and {c["name"] for c in r.json()["components"]} >= {"db", "blob", "cache", "downstream"}


def test_startup_health(client: TestClient):
    r = client.get("/health/startup")
    assert r.status_code == 200 and r.json()["warmup_complete"] is True


def test_data_quality_requires_agent(client: TestClient):
    assert client.post("/api/admin/data-quality/run").status_code == 401


def test_data_quality_scope_required(client: TestClient):
    assert client.post("/api/admin/data-quality/run", headers=headers(["audit:read"])).status_code == 403


def test_data_quality_report(client: TestClient):
    r = client.post("/api/admin/data-quality/run", headers=headers(["admin"])); assert r.status_code == 200
    assert "checks" in r.json() and "issue_count" in r.json()


def test_missing_jwt_auth_bypass_fails(client: TestClient):
    c = create_claim(client)
    assert client.post(f"/api/claims/{c['id']}/approve", json={"reason": "ok"}).status_code == 401


def test_wrong_audience_rejected(client: TestClient):
    settings = get_settings(); now = datetime.now(timezone.utc)
    token = jwt.encode({"sub": "bad", "iss": settings.jwt_issuer, "aud": "wrong", "iat": int(now.timestamp()), "exp": int((now + timedelta(minutes=5)).timestamp()), "agent_type": "copilot", "scope": "claims:write"}, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    c = create_claim(client)
    assert client.post(f"/api/claims/{c['id']}/approve", headers={"Authorization": f"Bearer {token}"}, json={"reason": "ok"}).status_code == 401


def test_expired_token_rejected(client: TestClient):
    token = create_access_token("expired", scopes=["claims:write"], expires_minutes=-1, settings=get_settings())
    c = create_claim(client)
    assert client.post(f"/api/claims/{c['id']}/approve", headers={"Authorization": f"Bearer {token}"}, json={"reason": "ok"}).status_code == 401


def test_wrong_scope_rejected(client: TestClient):
    c = create_claim(client)
    assert client.post(f"/api/claims/{c['id']}/approve", headers=headers(["audit:read"]), json={"reason": "ok"}).status_code == 403


def test_wrong_agent_type_rejected(client: TestClient):
    c = create_claim(client)
    assert client.post(f"/api/claims/{c['id']}/approve", headers=headers(["claims:write"], agent_type="custom_orchestrator"), json={"reason": "ok"}).status_code == 403


def test_regular_agent_admin_escalation_rejected(client: TestClient):
    assert client.post("/api/admin/data-quality/run", headers=headers(["claims:write"])).status_code == 403
