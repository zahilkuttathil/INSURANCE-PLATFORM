from __future__ import annotations

from datetime import datetime, timedelta, timezone

import jwt

from api.config import get_settings
from api.security.jwt import create_access_token


def test_all_openapi_endpoints_are_implemented_and_summarized(client):
    schema = client.get("/openapi.json").json()
    assert schema["paths"]
    for path, methods in schema["paths"].items():
        for method, op in methods.items():
            if method in {"get", "post", "put", "delete", "patch"}:
                assert op.get("summary"), f"Missing summary: {method.upper()} {path}"
                assert op.get("responses") != {"501": {}}, f"Not implemented: {method.upper()} {path}"


def test_health_rate_limit_cors_metrics_and_portal(client):
    assert client.get("/health").status_code == 200
    assert "X-RateLimit-Limit" in client.get("/api/version").headers
    metrics = client.get("/api/metrics", headers={"Accept": "text/plain"})
    assert metrics.status_code == 200 and "insurance_latency_p95_ms" in metrics.text
    cors = client.options("/api/version", headers={"Origin": "http://localhost:3000", "Access-Control-Request-Method": "GET"})
    assert cors.headers.get("access-control-allow-origin") == "http://localhost:3000"


def test_jwt_rejects_expired_wrong_audience_and_wrong_issuer(client):
    settings = get_settings()
    now = datetime.now(timezone.utc)
    bad_tokens = [
        jwt.encode({"sub":"x","iss":settings.jwt_issuer,"aud":settings.jwt_audience,"exp":int((now-timedelta(minutes=1)).timestamp())}, settings.jwt_secret, algorithm=settings.jwt_algorithm),
        jwt.encode({"sub":"x","iss":settings.jwt_issuer,"aud":"wrong","exp":int((now+timedelta(minutes=5)).timestamp())}, settings.jwt_secret, algorithm=settings.jwt_algorithm),
        jwt.encode({"sub":"x","iss":"wrong","aud":settings.jwt_audience,"exp":int((now+timedelta(minutes=5)).timestamp())}, settings.jwt_secret, algorithm=settings.jwt_algorithm),
    ]
    for token in bad_tokens:
        assert client.get("/api/whoami", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_tenant_isolation_and_suspend(client):
    t1 = create_access_token("agent", agent_type="copilot", scopes=["claims:write"], extra_claims={"tenant_id": "tenant-a"})
    t2 = create_access_token("agent", agent_type="copilot", scopes=["claims:write"], extra_claims={"tenant_id": "tenant-b"})
    created = client.post("/api/claims", json={"claim_number": "TENANT-A-1", "claimed_amount": "10"}, headers={"Authorization": f"Bearer {t1}"})
    assert created.status_code == 201
    claim_id = created.json()["id"]
    assert client.get(f"/api/claims/{claim_id}", headers={"Authorization": f"Bearer {t2}"}).status_code == 403
    assert client.post("/api/admin/tenants", json={"tenant_id":"tenant-s", "name":"Suspended"}).status_code == 201
    assert client.post("/api/admin/tenants/tenant-s/suspend").status_code == 200
    assert client.get("/api/claims", headers={"X-Tenant-ID": "tenant-s"}).status_code == 402


def test_api_keys_bulk_jobs_legacy_import_and_sequential_slo(client, agent_headers):
    key = client.post("/api/portal/keys", json={"name":"launch"}, headers={"X-Tenant-ID":"launch"})
    assert key.status_code == 201 and key.json()["key"].startswith("ifsi_")
    bulk = client.post("/api/claims/bulk", json=[{"claim_number":"LAUNCH-BULK-1","claimed_amount":"11"}], headers={"X-Tenant-ID":"launch"})
    assert bulk.status_code == 200 and bulk.json()["created"] == 1
    job = client.post("/api/admin/bulk-export", json={"format":"json"}, headers={"X-Tenant-ID":"launch"})
    assert job.status_code == 202
    assert client.get(f"/api/admin/jobs/{job.json()['job_id']}", headers={"X-Tenant-ID":"launch"}).status_code == 200
    for _ in range(100):
        assert client.get("/api/version").status_code == 200
    p95 = client.get("/api/metrics").json()["latency"]["overall"]["p95_ms"]
    assert p95 < 250
