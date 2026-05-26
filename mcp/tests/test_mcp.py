"""Tests for MCP server."""

from __future__ import annotations


def test_discover_returns_resources_and_tools(client, agent_headers):
    r = client.post("/mcp/discover", headers=agent_headers)
    assert r.status_code == 200, r.text
    data = r.json()
    assert data["server"] == "insurance-fsi-mcp"
    resource_names = {res["name"] for res in data["resources"]}
    assert {"claims", "policies", "glossary", "sandbox", "applications"} <= resource_names
    assert len(data["resources"]) >= 5
    tool_names = {t["name"] for t in data["tools"]}
    assert len(tool_names) >= 5
    assert {"analyze", "payment", "projection", "search", "list"} <= tool_names


def test_call_invalid_resource_returns_404_envelope(client, agent_headers):
    r = client.post(
        "/mcp/call",
        headers=agent_headers,
        json={"resource": "nonexistent", "tool": "analyze", "arguments": {}},
    )
    assert r.status_code == 404
    body = r.json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "resource_not_found"


def test_call_without_agent_returns_401(client):
    r = client.post(
        "/mcp/call",
        json={"resource": "claims", "tool": "analyze", "arguments": {}},
    )
    assert r.status_code == 401


def test_call_sandbox_projection_returns_stub(client, agent_headers):
    r = client.post(
        "/mcp/call",
        headers=agent_headers,
        json={
            "resource": "sandbox",
            "tool": "projection",
            "arguments": {"projection_type": "severity", "claim_id": "CLM-1"},
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "ok"
    assert body["resource"] == "sandbox"
    assert body["tool"] == "projection"
    assert body["result"]["projection_type"] == "severity"
    assert body["result"]["expected_value"] > 0


def test_call_claims_list_returns_paginated_stub(client, agent_headers):
    r = client.post(
        "/mcp/call",
        headers=agent_headers,
        json={
            "resource": "claims",
            "tool": "list",
            "arguments": {"domain": "dental", "status": "pending", "limit": 3},
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "ok"
    assert isinstance(body["result"]["items"], list)
    assert body["result"]["total"] >= 1
    assert all(item["domain"] == "dental" for item in body["result"]["items"])


def test_tool_input_validation_rejects_bad_payload(client, agent_headers):
    # analyze requires claim_id + domain; here we pass an invalid domain enum value.
    r = client.post(
        "/mcp/call",
        headers=agent_headers,
        json={
            "resource": "claims",
            "tool": "analyze",
            "arguments": {"claim_id": "CLM-1", "domain": "not_a_real_domain"},
        },
    )
    assert r.status_code == 422
    body = r.json()
    assert body["status"] == "error"
    assert body["error"]["code"] == "invalid_arguments"


def test_get_resource_schema(client, agent_headers):
    r = client.get("/mcp/resources/claims", headers=agent_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["name"] == "claims"
    assert "claim_id" in body["schema"]["properties"]


def test_list_tools_for_resource(client, agent_headers):
    r = client.get("/mcp/tools/claims", headers=agent_headers)
    assert r.status_code == 200
    tools = r.json()
    names = {t["name"] for t in tools}
    assert {"analyze", "payment", "list"} <= names


def test_health_endpoint_is_open(client):
    r = client.get("/mcp/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
