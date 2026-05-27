"""Phase 3 advanced backend feature tests."""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import importlib.util
import json
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.actuarial.cosmos_analytical import CosmosAnalyticalStore
from api.actuarial.ibnr import IBNRCalculator
from api.actuarial.severity import SeverityProjection
from api.actuarial.stress import StressTester
from api.events.publisher import PUBLISHED_EVENTS, publish_event
from api.events.webhooks import DELIVERIES, _SUBSCRIPTIONS, verify_signature
from api.orchestrator.locks import InMemoryLock, get_lock_strategy
from api.storage.local_adapter import LocalBlobClient


def _headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _claim(client: TestClient) -> dict:
    r = client.post("/api/claims", json={"claim_number": f"P3-{uuid.uuid4().hex[:8]}", "domain": "medical_professional", "claimed_amount": "100.00"})
    assert r.status_code == 201, r.text
    return r.json()


def test_local_blob_roundtrip(tmp_path: Path) -> None:
    client = LocalBlobClient(tmp_path)
    async def run() -> None:
        meta = await client.upload("claims", "a/b/doc.txt", b"hello", "text/plain")
        assert meta.size == 5 and meta.content_type == "text/plain"
        assert await client.download("claims", "a/b/doc.txt") == b"hello"
        assert len(await client.list("claims", "a/")) == 1
        await client.delete("claims", "a/b/doc.txt")
        assert await client.list("claims", "a/") == []
    asyncio.run(run())


def test_local_sas_read_write_permissions(tmp_path: Path) -> None:
    client = LocalBlobClient(tmp_path)
    async def run() -> None:
        read = await client.generate_sas("claims", "doc.txt", permissions="r")
        write = await client.generate_sas("claims", "doc.txt", permissions="cw")
        assert "sp=r" in read and "sp=cw" in write and "sig=local-dev" in read
    asyncio.run(run())


def test_upload_document_multipart_persists_blob(client: TestClient) -> None:
    claim = _claim(client)
    r = client.post(f"/api/claims/{claim['id']}/documents", files={"file": ("bill.txt", b"claim doc", "text/plain")}, data={"document_type": "bill"})
    assert r.status_code == 201, r.text
    body = r.json()
    assert body["sha256"] == hashlib.sha256(b"claim doc").hexdigest()
    assert body["size_bytes"] == 9 and body["blob_path"]


def test_presign_requires_jwt(client: TestClient) -> None:
    claim = _claim(client)
    assert client.post(f"/api/claims/{claim['id']}/documents/presign", json={"file_name": "x.pdf"}).status_code == 401


def test_presign_write_sas_with_jwt(client: TestClient, copilot_token: str) -> None:
    claim = _claim(client)
    r = client.post(f"/api/claims/{claim['id']}/documents/presign", headers=_headers(copilot_token), json={"file_name": "x.pdf"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["permissions"] == "cw" and "sp=cw" in body["upload_url"]


def test_download_read_sas(client: TestClient) -> None:
    claim = _claim(client)
    doc = client.post(f"/api/claims/{claim['id']}/documents", files={"file": ("bill.txt", b"claim doc", "text/plain")}).json()
    r = client.get(f"/api/claims/{claim['id']}/documents/{doc['id']}/download")
    assert r.status_code == 200 and "sp=r" in r.json()["download_url"]


def test_inmemory_lock_contention() -> None:
    lock = InMemoryLock()
    async def run() -> None:
        key = "claim-lock-test"
        assert await lock.acquire(key) is True
        assert await lock.acquire(key) is False
        await lock.release(key)
        assert await lock.acquire(key) is True
        await lock.release(key)
    asyncio.run(run())


def test_lock_strategy_falls_back_without_redis() -> None:
    assert isinstance(get_lock_strategy(None), InMemoryLock)


def test_severity_projection_distribution() -> None:
    async def run() -> None:
        result = await SeverityProjection().run(["a", "b"], simulation_runs=1000)
        assert result.mean > 0 and result.p95 >= result.p50 and result.risk_category in {"low", "medium", "high"}
        assert 2000 < result.mean < 3000
    asyncio.run(run())


def test_historical_triangle_mock_shape() -> None:
    async def run() -> None:
        tri = await CosmosAnalyticalStore().get_loss_triangle("medical_professional")
        assert len(tri.triangle) == 6 and tri.triangle[0][0] == 357848
    asyncio.run(run())


def test_ibnr_known_chain_ladder_example() -> None:
    result = IBNRCalculator().calculate([[100, 150, 180], [110, 165, None], [120, None, None]])
    assert result.development_factors == [1.5, 1.2]
    assert round(result.total_ibnr, 2) == 129.0


def test_stress_direction_inflation_up() -> None:
    result = StressTester().run([{"name": "inflation", "inflation": 0.1}])
    assert result.scenarios[0]["delta"] > 0


def test_stress_direction_interest_up() -> None:
    result = StressTester().run([{"name": "rates", "interest_rate_shift": 0.1}])
    assert result.scenarios[0]["delta"] < 0


def test_actuarial_endpoints_agent_only(client: TestClient) -> None:
    assert client.post("/api/actuarial/severity-projection", json={"claim_ids": ["a"]}).status_code == 401


def test_actuarial_severity_endpoint(client: TestClient, copilot_token: str) -> None:
    r = client.post("/api/actuarial/severity-projection", headers=_headers(copilot_token), json={"claim_ids": ["a"], "simulation_runs": 500})
    assert r.status_code == 200 and r.json()["p95"] >= r.json()["p50"]


def test_actuarial_ibnr_endpoint(client: TestClient, copilot_token: str) -> None:
    r = client.post("/api/actuarial/ibnr", headers=_headers(copilot_token), json={"triangle": [[100, 150, 180], [110, 165, None], [120, None, None]]})
    assert r.status_code == 200 and round(r.json()["total_ibnr"], 2) == 129.0


def test_actuarial_stress_endpoint(client: TestClient, copilot_token: str) -> None:
    r = client.post("/api/actuarial/stress-test", headers=_headers(copilot_token), json={"scenarios": [{"name": "inflation", "inflation": 0.1}]})
    assert r.status_code == 200 and r.json()["worst_case"]["delta"] > 0


def test_historical_triangle_cache_header(client: TestClient) -> None:
    first = client.get("/api/actuarial/historical-triangle", params={"claim_type": "cache-test"})
    second = client.get("/api/actuarial/historical-triangle", params={"claim_type": "cache-test"})
    assert first.headers["X-Cache"] == "MISS" and second.headers["X-Cache"] == "HIT"


def test_reference_data_cache_header(client: TestClient) -> None:
    first = client.get("/api/reference-data/cpt/99213")
    second = client.get("/api/reference-data/cpt/99213")
    assert first.headers["X-Cache"] in {"MISS", "HIT"} and second.headers["X-Cache"] == "HIT"


def test_policy_coverage_cache_header(client: TestClient) -> None:
    policy = client.post("/api/policies", json={"policy_number": f"POL-{uuid.uuid4().hex[:8]}", "domain": "medical_professional", "coverage_limit": "1000.00"}).json()
    first = client.get(f"/api/policies/{policy['id']}/coverage")
    second = client.get(f"/api/policies/{policy['id']}/coverage")
    assert first.headers["X-Cache"] == "MISS" and second.headers["X-Cache"] == "HIT"


def test_webhook_crud(client: TestClient) -> None:
    r = client.post("/api/webhooks", json={"url": "https://example.com/hook", "secret": "supersecret", "events": ["ClaimCreated"]})
    assert r.status_code == 201
    sub_id = r.json()["id"]
    assert client.get("/api/webhooks").json()["total"] >= 1
    assert client.delete(f"/api/webhooks/{sub_id}").status_code == 204


def test_event_publisher_records_event() -> None:
    PUBLISHED_EVENTS.clear()
    async def run() -> None:
        await publish_event("ClaimCreated", {"claim_id": "c1"})
    asyncio.run(run())
    assert PUBLISHED_EVENTS[-1]["type"] == "ClaimCreated"


def test_webhook_signature_valid() -> None:
    body = json.dumps({"type": "ClaimCreated"}, sort_keys=True).encode()
    sig = "sha256=" + hmac.new(b"supersecret", body, hashlib.sha256).hexdigest()
    assert verify_signature("supersecret", body, sig) is True


def test_event_dispatch_creates_hmac_delivery(client: TestClient) -> None:
    _SUBSCRIPTIONS.clear(); DELIVERIES.clear()
    sub = client.post("/api/webhooks", json={"url": "https://example.invalid/hook", "secret": "supersecret", "events": ["ClaimCreated"]}).json()
    async def run() -> dict:
        return await publish_event("ClaimCreated", {"claim_id": "c2"})
    event = asyncio.run(run())
    assert DELIVERIES and DELIVERIES[-1]["subscription_id"] == sub["id"]
    body = json.dumps(event, sort_keys=True).encode()
    assert verify_signature("supersecret", body, DELIVERIES[-1]["signature"])


def test_claim_create_publishes_event(client: TestClient) -> None:
    PUBLISHED_EVENTS.clear()
    claim = _claim(client)
    assert claim["id"] and any(e["type"] == "ClaimCreated" for e in PUBLISHED_EVENTS)


def test_payment_settled_publishes_event(client: TestClient, copilot_token: str) -> None:
    PUBLISHED_EVENTS.clear()
    claim = _claim(client)
    client.post(f"/api/claims/{claim['id']}/approve", headers=_headers(copilot_token), json={"reason": "ok", "approved_amount": "10.00"})
    payment = client.post("/api/payments", headers=_headers(copilot_token), json={"claim_id": claim["id"], "amount": "10.00"}).json()
    client.post(f"/api/payments/{payment['id']}/confirm", headers=_headers(copilot_token))
    assert any(e["type"] == "PaymentSettled" for e in PUBLISHED_EVENTS)


def test_profile_endpoint_agent_only(client: TestClient) -> None:
    assert client.get("/admin/profile?duration=1").status_code == 401


def test_profile_endpoint_returns_snapshot(client: TestClient, copilot_token: str) -> None:
    r = client.get("/admin/profile?duration=1", headers=_headers(copilot_token))
    assert r.status_code == 200 and r.json()["format"] in {"json", "html"}


def test_metrics_include_timing(client: TestClient) -> None:
    r = client.get("/api/metrics")
    assert r.status_code == 200 and "timing" in r.json()


def test_locustfile_imports_cleanly() -> None:
    path = Path("tests/load/locustfile.py")
    spec = importlib.util.spec_from_file_location("phase3_locustfile", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert hasattr(module, "InsuranceApiUser")
