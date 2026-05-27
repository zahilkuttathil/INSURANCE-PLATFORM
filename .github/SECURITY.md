# Supply-chain security

This repository uses GitHub OIDC for Azure deployments and does not require stored Azure client secrets.

## CI security gates

`build.yml` runs:

- Gitleaks secret scanning.
- Ruff, frontend linting, pytest/Jest coverage artifacts.
- Bicep build, parameter compilation, and dev subscription `what-if` when Azure secrets are available.
- Docker builds for API, frontend, voice-agent, and optional function image.
- Trivy image scans for high/critical CVEs.
- `pip-audit` for Python requirements and `npm audit --production` for frontend packages.
- SBOM generation with Anchore SBOM action.

## Image signing

Container signing is optional and gated by repository secrets:

- `COSIGN_KEY`
- `COSIGN_PASSWORD`

When `COSIGN_KEY` is present, CI signs built images with Cosign. Do not commit signing keys or passwords.

## Secrets policy

Runtime secrets must come from Azure Key Vault or GitHub Actions secrets. Local `.env` files are ignored; `.env.example` contains only placeholders or emulator defaults.
