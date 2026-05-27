# GitHub Actions — Insurance Domain FSI Platform v2.0

## Workflows

| Workflow | Trigger | Purpose |
|---|---|---|
| `build.yml` | PR to `main`, manual | Quality gates: Python/frontend lint, pytest/Jest coverage, Bicep build/params/what-if, compose config, container builds, secret/dependency/image scans, SBOM, optional signing. |
| `deploy-dev.yml` | Push to `main`, manual | Dev what-if, deploy, build/push images, update Container Apps, smoke test `/health` and `/openapi.json`, rollback on failure. |
| `deploy-staging.yml` | Push to `main`, manual | Staging deployment plus integration suite against deployed endpoints. |
| `deploy-prod.yml` | Manual | Confirmation input, prod approvals, Bicep deploy, blue/green revision, canary 10% -> 50% -> 100%, smoke/synthetic gates, rollback. |
| `release.yml` | Tag `v*` | Build/push release images tagged semver, git SHA, and latest; create GitHub Release changelog. |
| `dependency-update.yml` | Weekly/manual | Complement Dependabot by auto-merging first-party minor/patch PRs after required CI passes. |

## Required secrets

- `AZURE_CLIENT_ID`, `AZURE_TENANT_ID`, `AZURE_SUBSCRIPTION_ID` for OIDC.
- `POSTGRES_ADMIN_PASSWORD`, `POSTGRES_ADMIN_PASSWORD_STAGING`, `POSTGRES_ADMIN_PASSWORD_PROD`.
- Optional image signing: `COSIGN_KEY`, `COSIGN_PASSWORD`.

No Azure client secret is required.

## Branch protection

Make `build.yml / Quality gate` required before merge. Because `ci-gate` depends on every individual gate, a PR cannot merge unless all gates pass.

## Rollback behavior

Deployment workflows capture the active Container App revision before each image update. If post-deploy smoke tests fail, the workflow reactivates the captured revision for API, frontend, and voice-agent.


## Blue/green production flow

1. `deploy-prod.yml` deploys infrastructure and builds images for API, frontend, voice-agent, and claims-function.
2. Each Container App receives a new revision suffix based on the short SHA with initial zero traffic.
3. Smoke/synthetic checks run, then traffic ramps through 10%, 50%, and 100% gates.
4. The promoted revision receives the `production` label.
5. The old revision remains active for a 10-minute soak and is then deactivated.
6. Any failed gate reactivates and routes 100% traffic back to the previous revision.

Prod Container Apps must remain in `Multiple` revision mode for canary traffic splitting.
