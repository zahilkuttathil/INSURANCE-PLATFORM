from __future__ import annotations
import asyncio
import time
import uuid
from fastapi.testclient import TestClient
from api.perf.query_optimizer import n_plus_one_findings, query_counter
from api.resilience.circuit_breaker import CircuitBreaker, CircuitOpenError, CircuitState
from api.resilience.retry import retry


def test_n_plus_one_detector_counts_repeated_queries(client: TestClient):
    with query_counter():
        for _ in range(6):
            client.get("/api/claims")
    assert any(v >= 5 for v in n_plus_one_findings(5).values())


def test_circuit_breaker_opens_after_threshold():
    cb = CircuitBreaker("test", failure_threshold=2, window_seconds=30, recovery_seconds=60)
    cb.record_failure(); cb.record_failure()
    assert cb.state == CircuitState.OPEN
    try:
        cb.before_call(); raised = False
    except CircuitOpenError:
        raised = True
    assert raised


def test_circuit_breaker_half_opens_and_closes():
    cb = CircuitBreaker("test", failure_threshold=1, recovery_seconds=0)
    cb.record_failure(); cb.before_call()
    assert cb.state == CircuitState.HALF_OPEN
    cb.record_success(); assert cb.state == CircuitState.CLOSED


def test_retry_decorator_eventually_succeeds():
    attempts = {"n": 0}
    @retry(max_attempts=3, base_delay=0, jitter=0)
    async def flaky():
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise ValueError("nope")
        return "ok"
    assert asyncio.run(flaky()) == "ok" and attempts["n"] == 3


def test_retry_decorator_raises_after_attempts():
    @retry(max_attempts=2, base_delay=0, jitter=0)
    async def always():
        raise RuntimeError("boom")
    try:
        asyncio.run(always()); raised = False
    except RuntimeError:
        raised = True
    assert raised


def test_claims_p95_latency(client: TestClient):
    durations = []
    for _ in range(100):
        start = time.perf_counter(); r = client.get("/api/claims"); durations.append((time.perf_counter() - start) * 1000); assert r.status_code == 200
    p95 = sorted(durations)[94]
    assert p95 < 250


def test_actuarial_severity_p95_latency(client: TestClient, copilot_token: str):
    durations = []
    headers = {"Authorization": f"Bearer {copilot_token}"}
    for _ in range(100):
        start = time.perf_counter(); r = client.post("/api/actuarial/severity-projection", headers=headers, json={"claim_ids": ["a"], "simulation_runs": 100}); durations.append((time.perf_counter() - start) * 1000); assert r.status_code == 200
    assert sorted(durations)[94] < 500
