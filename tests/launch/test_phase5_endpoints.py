from __future__ import annotations

import csv
import json
from pathlib import Path

import pytest

from api.migrations.from_legacy import load_legacy
from api.portal.quotas import quota_for_plan


@pytest.mark.parametrize("path", [
    "/api/v1/version",
    "/api/v1/metrics",
    "/api/v1/claims",
    "/api/v1/policies",
    "/api/v1/payments",
    "/api/v1/portal/keys",
    "/api/v1/portal/usage",
])
def test_v1_alias_get_endpoints(path, client):
    response = client.get(path, headers={"X-Tenant-ID": "alias"})
    assert response.status_code not in {404, 501, 500}


@pytest.mark.parametrize("plan,bulk,rag", [
    ("Trial", False, False),
    ("Starter", True, False),
    ("Pro", True, True),
    ("Enterprise", True, True),
    ("Unknown", False, False),
])
def test_plan_quota_feature_flags(plan, bulk, rag):
    quota = quota_for_plan(plan)
    assert quota["bulk"] is bulk
    assert quota["rag"] is rag
    assert quota["requests_per_day"] > 0


@pytest.mark.parametrize("suffix,content", [
    (".csv", "legacy_claim_id,lob,provider,amount,service_date\nL-1,dental,Dental Co,44.00,2025-01-01\n"),
    (".json", json.dumps({"claims": [{"ClaimNo": "J-1", "ProviderName": "Clinic", "ClaimAmount": "55.00"}]})),
])
def test_legacy_importer_accepts_csv_and_json(suffix, content):
    source = Path("tests/launch") / f"legacy_case{suffix}"
    source.write_text(content, encoding="utf-8")
    try:
        report = load_legacy(source)
    finally:
        source.unlink(missing_ok=True)
    assert report.total == 1
    assert len(report.valid) == 1
    assert not report.errors


def test_legacy_importer_reports_invalid_rows():
    source = Path("tests/launch/legacy_invalid.csv")
    source.write_text("lob,provider,amount\ndental,Missing Id,44\n", encoding="utf-8")
    try:
        report = load_legacy(source)
    finally:
        source.unlink(missing_ok=True)
    assert report.errors and report.errors[0]["error"] == "missing claim_number"


@pytest.mark.parametrize("doc", [
    "api/RELEASE_NOTES_v2.0.md",
    "api/MIGRATION_GUIDE.md",
    "api/CUSTOMER_API_GUIDE.md",
    "api/README.md",
])
def test_launch_documentation_mentions_phase5_concepts(doc):
    text = Path(doc).read_text(encoding="utf-8").lower()
    assert any(term in text for term in ["phase 5", "migration", "portal", "version"])


@pytest.mark.parametrize("route", [
    "/api/admin/tenants",
    "/api/claims/bulk",
    "/api/payments/bulk",
    "/api/admin/bulk-export",
    "/api/portal/keys",
])
def test_phase5_routes_are_in_openapi(route, client):
    schema = client.get("/openapi.json").json()
    assert route in schema["paths"]
