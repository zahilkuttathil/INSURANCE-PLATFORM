"""Phase 2 MCP adapter tests."""
from __future__ import annotations

import json
from pathlib import Path


def call(client, agent_headers, resource, tool, arguments):
    return client.post("/mcp/call", headers=agent_headers, json={"resource": resource, "tool": tool, "arguments": arguments})


def test_analyze_returns_real_rule_citations(client, agent_headers):
    r = call(client, agent_headers, "claims", "analyze", {"claim_id": "MP-0001", "domain": "medical_professional"})
    assert r.status_code == 200, r.text
    result = r.json()["result"]
    assert result["decision"] in {"allow", "deny", "needs_review"}
    assert result["rule_citations"]
    assert {c["rule_id"] for c in result["rule_citations"]} >= {"MED-COV-001", "MED-DUP-001"}


def test_analyze_without_rag_context_omits_sources(client, agent_headers):
    result = call(client, agent_headers, "claims", "analyze", {"claim_id": "MP-0001", "domain": "medical_professional", "include_rag_context": False}).json()["result"]
    assert result["rag_sources"] == []


def test_payment_computes_deductible_coinsurance_oop(client, agent_headers):
    r = call(client, agent_headers, "claims", "payment", {"claim_id": "MP-0001", "amount": 1000, "annual_deductible": 100, "ytd_deductible_met": 0, "member_coinsurance_pct": 0.2, "oop_max": 10000, "ytd_oop": 0})
    assert r.status_code == 200, r.text
    result = r.json()["result"]
    assert result["amount"] == 720.0
    assert result["payment_id"].startswith("PAY-")
    assert result["breakdown"]["deductible_applied"] == 100.0


def test_payment_when_oop_met_pays_full_amount(client, agent_headers):
    result = call(client, agent_headers, "claims", "payment", {"claim_id": "MP-0001", "amount": 500, "oop_max": 100, "ytd_oop": 100}).json()["result"]
    assert result["amount"] == 500.0


def test_payment_can_use_fixture_amount(client, agent_headers):
    result = call(client, agent_headers, "claims", "payment", {"claim_id": "MP-0001", "annual_deductible": 0}).json()["result"]
    assert result["breakdown"]["billed_amount"] == 350.0


def test_projection_returns_distribution(client, agent_headers):
    r = call(client, agent_headers, "sandbox", "projection", {"projection_type": "severity", "claim_type": "medical_professional", "iterations": 500, "seed": 7})
    assert r.status_code == 200, r.text
    result = r.json()["result"]
    assert result["expected_value"] > 0
    assert result["percentiles"]["p95"] >= result["percentiles"]["p50"]
    assert result["confidence_interval"]["high"] > result["confidence_interval"]["low"]


def test_projection_stress_scenario_increases_value(client, agent_headers):
    base = call(client, agent_headers, "sandbox", "projection", {"projection_type": "severity", "iterations": 500, "seed": 1}).json()["result"]["expected_value"]
    stress = call(client, agent_headers, "sandbox", "projection", {"projection_type": "stress_test", "iterations": 500, "seed": 1, "scenarios": [{"severity_factor": 2.0}]}).json()["result"]["expected_value"]
    assert stress > base


def test_search_ranks_deductible(client, agent_headers):
    result = call(client, agent_headers, "glossary", "search", {"query": "deductible member pays", "top_k": 3}).json()["result"]
    assert result["results"]
    assert "deductible" in result["results"][0]["id"].lower() or "deductible" in result["results"][0]["snippet"].lower()


def test_policy_search_returns_sources(client, agent_headers):
    result = call(client, agent_headers, "policies", "search", {"query": "in network provider coverage", "top_k": 2}).json()["result"]
    assert result["results"]
    assert all("source" in item for item in result["results"])


def test_list_filters_domain(client, agent_headers):
    result = call(client, agent_headers, "claims", "list", {"domain": "dental", "limit": 10}).json()["result"]
    assert result["items"]
    assert all(item["domain"] == "dental" for item in result["items"])


def test_list_applies_pagination(client, agent_headers):
    first = call(client, agent_headers, "claims", "list", {"limit": 2}).json()["result"]
    assert len(first["items"]) == 2
    assert first["next_cursor"] is not None
    second = call(client, agent_headers, "claims", "list", {"limit": 2, "cursor": first["next_cursor"]}).json()["result"]
    assert second["items"][0]["id"] != first["items"][0]["id"]


def test_extract_happy_path(client, agent_headers):
    result = call(client, agent_headers, "claims", "extract", {"document_text": "Claim CLM-777 policy POL-9 member Jane Doe CPT 99213 total 123.45"}).json()["result"]
    assert result["claim_id"] == "CLM-777"
    assert result["fields"]["total_billed"] == 123.45
    assert result["confidence"] > 0.8


def test_extract_rejects_empty_text(client, agent_headers):
    r = call(client, agent_headers, "claims", "extract", {"document_text": ""})
    assert r.status_code == 422


def test_explain_happy_path(client, agent_headers):
    result = call(client, agent_headers, "claims", "explain", {"claim_id": "MP-0001", "decision": "allow", "domain": "medical_professional"}).json()["result"]
    assert "MP-0001" in result["explanation"]
    assert result["citations"]


def test_explain_rejects_missing_decision(client, agent_headers):
    r = call(client, agent_headers, "claims", "explain", {"claim_id": "MP-0001"})
    assert r.status_code == 422


def test_fraud_score_happy_path(client, agent_headers):
    result = call(client, agent_headers, "claims", "fraud_score", {"claim_id": "MP-0001", "domain": "medical_professional"}).json()["result"]
    assert 0 <= result["score"] <= 1
    assert isinstance(result["indicators"], list)


def test_fraud_score_requires_claim_id(client, agent_headers):
    r = call(client, agent_headers, "claims", "fraud_score", {"domain": "medical_professional"})
    assert r.status_code == 422


def test_discover_includes_all_eight_tool_names(client, agent_headers):
    data = client.post("/mcp/discover", headers=agent_headers).json()
    names = {t["name"] for t in data["tools"]}
    assert {"analyze", "payment", "projection", "search", "list", "extract", "explain", "fraud_score"} <= names


def test_manifest_json_files_are_valid_and_declare_tools():
    for rel in ["agents/copilot_manifest.json", "agents/foundry_manifest.json", "agents/m365_manifest.json"]:
        data = json.loads(Path(rel).read_text(encoding="utf-8"))
        dumped = json.dumps(data)
        for name in ["analyze", "payment", "projection", "search", "list", "extract", "explain", "fraud_score"]:
            assert name in dumped


def test_agent_descriptors_mirror_eight_tools():
    from agents.agent_descriptors import TOOLS
    assert len(TOOLS) == 8
    assert any(t.name == "payment" and t.requires_confirmation for t in TOOLS)
