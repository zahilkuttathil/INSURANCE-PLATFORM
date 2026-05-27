# Customer API Guide

Use OAuth/JWT bearer tokens for agent workflows and portal-issued API keys for tenant integrations. Issue keys with `POST /api/portal/keys`, list with `GET /api/portal/keys`, and revoke with `DELETE /api/portal/keys/{id}`. Include tenant context through JWT `tenant_id` or `X-Tenant-ID`. Plans (Trial, Starter, Pro, Enterprise) control request quotas and feature flags. Public OpenAPI is available at `/api/portal/openapi.json`.
