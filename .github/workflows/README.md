# GitHub Actions — Insurance Domain FSI Platform v2.0

## Workflows

| Workflow | Trigger | Purpose |
|---|---|---|
| `build.yml` | PR to `main`, manual | Quality gates: Python/frontend lint, pytest/Jest coverage, Bicep build/params/what-if, compose config, container builds, secret/dependency/image scans, SBOM, optional signing. |
| `deploy-dev.yml` | Push to `main`, manual | Dev what-if, deploy, build/push images, update Container Apps, smoke test `/health` and `/openapi.json`, rollback on failure. |
| `deploy-staging.yml` | Push to `main`, manual | Staging deployment plus integration suite against deployed endpoints. |
| `deploy-prod.yml` | Manual | Confirmation input, production environment approvals, what-if/deploy/promote, smoke test, rollback on failure. |

## Required secrets

- `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` for OIDC.
- `POSTGRES_ADMIN_PASSWORD`, `POSTGRES_ADMIN_PASSWORD_STAGING`, `POSTGRES_ADMIN_PASSWORD_PROD`.
- Optional image signing: `COSIGN_KEY`, `COSIGN_PASSWORD`.

No Azure client secret is required.

## Branch protection

Make `build.yml / Quality gate` required before merge. Because `ci-gate` depends on every individual gate, a PR cannot merge unless all gates pass.

## Rollback behavior

Deployment workflows capture the active Container App revision before each image update. If post-deploy smoke tests fail, the workflow reactivates the captured revision for API, frontend, and voice-agent.
