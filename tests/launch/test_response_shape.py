from __future__ import annotations

PUBLIC_GETS = [
    "/health", "/health/startup", "/api/version", "/api/health/database", "/api/metrics",
    "/api/claims", "/api/policies", "/api/payments", "/api/claims/needs-attention",
    "/api/portal/keys", "/api/portal/usage", "/api/portal/openapi.json",
]


def test_top_public_endpoint_response_shapes_are_json_objects_or_lists(client):
    for path in PUBLIC_GETS:
        response = client.get(path, headers={"X-Tenant-ID": "shape"})
        assert response.status_code not in {404, 500, 501}, path
        if response.status_code < 400:
            data = response.json()
            assert isinstance(data, (dict, list)), path


def test_bulk_claims_property_shape(client):
    payload = [{"claim_number": f"BULK-SHAPE-{i}", "claimed_amount": i + 1} for i in range(3)]
    response = client.post("/api/claims/bulk", json=payload, headers={"X-Tenant-ID": "shape"})
    assert response.status_code == 200
    body = response.json()
    assert body["created"] == 3
    assert all("success" in row for row in body["results"])
