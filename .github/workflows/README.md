# GitHub Actions — Insurance Domain FSI Platform v2.0

CI/CD for the platform. Owned by the **Cloud Architecture & Platform Squad**.

## Workflows

| Workflow | Trigger | Purpose |
|---|---|---|
| `build.yml` | PR → `main`, manual | Lint Bicep, validate `docker-compose`, build all container images, run squad infra tests, upload images as artifacts. No deployment. |
| `deploy-dev.yml` | Push to `main`, manual | Provision Bicep to **dev** subscription, build & push images to ACR, update each Container App, smoke-test the API. |
| `deploy-prod.yml` | **Manual dispatch only**, with approval | Requires typing `deploy-prod` in the input, runs Bicep `what-if`, deploys against the `production` GitHub Environment (manual approval gate), promotes already-built images by tag, smoke-tests. |

## Required repo secrets

Configured under **Settings → Secrets and variables → Actions**:

| Secret | Used by | Description |
|---|---|---|
| `AZURE_CLIENT_ID` | all deploy | Federated workload identity (app registration) client id |
| `AZURE_TENANT_ID` | all deploy | AAD tenant id |
| `AZURE_SUBSCRIPTION_ID` | all deploy | Target subscription id |
| `POSTGRES_ADMIN_PASSWORD` | `deploy-dev` | Postgres flex-server admin password (dev) |
| `POSTGRES_ADMIN_PASSWORD_PROD` | `deploy-prod` | Postgres flex-server admin password (prod) |

> **No client secrets.** Azure auth uses OIDC federated credentials.
> The federated credential must be configured on the app registration with
> subjects `repo:<org>/<repo>:ref:refs/heads/main`,
> `repo:<org>/<repo>:environment:production`, and
> `repo:<org>/<repo>:pull_request` (for `build.yml`).

## GitHub Environments

- **`production`** — referenced by `deploy-prod.yml`. Configure required reviewers
  and a wait timer in **Settings → Environments → production**. The provision
  and promote-images jobs both target this environment so each one prompts for
  approval (defence in depth).

## Pinned action versions

All third-party actions use major-version SHAs/tags pinned in this repo:

- `actions/checkout@v4`
- `actions/upload-artifact@v4`
- `azure/login@v2`
- `azure/cli@v2`
- `docker/setup-buildx-action@v3`
- `docker/build-push-action@v6`

When updating, bump the tag here and run `build.yml` against a PR to verify.

## Local equivalents

You can run most CI checks locally before pushing:

```powershell
# Lint Bicep
az bicep build --file infra\main.bicep

# Validate compose
Copy-Item .env.example .env
docker compose config -q

# Build images
docker compose build
```
