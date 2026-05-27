"""Locust load scenarios for Phase 3."""
from __future__ import annotations

try:
    from locust import HttpUser, between, task
except Exception:  # Allows smoke import without locust installed.
    class HttpUser:  # type: ignore
        wait_time = None
    def between(*_args, **_kwargs):  # type: ignore
        return None
    def task(arg=None, *_args, **_kwargs):  # type: ignore
        if callable(arg):
            return arg
        return lambda f: f


class InsuranceApiUser(HttpUser):
    wait_time = between(1, 3)

    @task(5)
    def list_claims(self):
        self.client.get("/api/claims?limit=20", name="list claims")

    @task(2)
    def adjudicate(self):
        claim_id = getattr(self, "claim_id", "00000000-0000-0000-0000-000000000001")
        self.client.post(f"/api/claims/{claim_id}/adjudicate", name="adjudicate")

    @task(1)
    def create_payment(self):
        self.client.post("/api/payments", json={"claim_id": "00000000-0000-0000-0000-000000000001", "amount": "10.00", "currency": "USD", "method": "ach"}, name="create payment")

    @task(2)
    def mcp_discover(self):
        self.client.get("/mcp/discover", name="mcp discover")
