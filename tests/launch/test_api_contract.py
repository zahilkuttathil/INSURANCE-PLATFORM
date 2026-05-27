from __future__ import annotations

import json
from pathlib import Path

BASELINE = Path("api/contracts/v1_baseline.json")


def _schema_type(schema: dict) -> str | None:
    if not isinstance(schema, dict):
        return None
    return schema.get("type") or schema.get("$ref")


def test_v1_contract_has_no_breaking_route_or_response_type_changes(client):
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    live = client.get("/openapi.json").json()
    live_paths = live["paths"]
    for path, methods in baseline["paths"].items():
        assert path in live_paths, f"Removed route: {path}"
        for method, operation in methods.items():
            assert method in live_paths[path], f"Removed method: {method.upper()} {path}"
            expected = operation.get("responses", {}).get("200") or operation.get("responses", {}).get("201")
            actual = live_paths[path][method].get("responses", {}).get("200") or live_paths[path][method].get("responses", {}).get("201")
            if expected and actual:
                assert _schema_type(expected.get("content", {}).get("application/json", {}).get("schema", {})) == _schema_type(actual.get("content", {}).get("application/json", {}).get("schema", {}))


def test_root_latest_alias_and_v1_alias_are_available(client):
    assert client.get("/api/version").status_code == 200
    assert client.get("/api/v1/version").status_code == 200
