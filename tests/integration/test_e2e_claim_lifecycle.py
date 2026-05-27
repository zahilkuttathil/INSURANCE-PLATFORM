"""End-to-end claim lifecycle integration test."""
from __future__ import annotations
import uuid
from fastapi.testclient import TestClient
from api.main import app
from api.config import get_settings
from api.security.jwt import create_access_token

def test_e2e_claim_lifecycle() -> None:
    client = TestClient(app)
    token = create_access_token("e2e-agent", agent_type="copilot", scopes=["claims:write", "payment:initiate"], settings=get_settings())
    headers = {"Authorization": f"Bearer {token}"}
    policy = client.post("/api/policies", json={"policy_number":"E2E-"+uuid.uuid4().hex[:8],"domain":"medical_professional","coverage_limit":"5000"})
    assert policy.status_code == 201
    claim = client.post("/api/claims", json={"claim_number":"E2E-CLM-"+uuid.uuid4().hex[:8],"domain":"medical_professional","policy_id":policy.json()["id"],"claimed_amount":"250.00","line_items":[{"code":"99213","billed_amount":"250.00"}]})
    assert claim.status_code == 201
    claim_id = claim.json()["id"]
    uploaded = client.post(f"/api/claims/{claim_id}/documents", files={"file": ("e2e.txt", b"office visit CPT 99213", "text/plain")}, data={"document_type": "intake"})
    assert uploaded.status_code == 201 and uploaded.json()["blob_path"]
    adjudicated = client.post(f"/api/claims/{claim_id}/adjudicate")
    assert adjudicated.status_code == 200
    approved = client.post(f"/api/claims/{claim_id}/approve", headers=headers, json={"reason":"payable","approved_amount":"200.00"})
    assert approved.status_code == 200 and approved.json()["decision"] == "approved"
    payment = client.post("/api/payments", headers=headers, json={"claim_id":claim_id,"amount":"200.00","currency":"USD","method":"ach"})
    assert payment.status_code == 201
    confirmed = client.post(f"/api/payments/{payment.json()['id']}/confirm", headers=headers)
    assert confirmed.status_code == 200 and confirmed.json()["status"] == "settled"
