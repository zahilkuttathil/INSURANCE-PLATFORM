# Agent365 Visibility for Insurance Claim Agents

This repo now includes a generator that creates Agent365-ready manifest packages for all managed claim agents.

## What gets generated

Running the generator creates one package per managed agent from `scripts/setup_foundry_agents.py`:

1. Claim-Orchestrator
2. Medical-Professional-Agent
3. Medical-Institutional-Agent
4. Dental-Claims-Agent
5. Pharmacy-Claims-Agent
6. Vision-Medical-Agent
7. Vision-Benefit-Agent
8. Reimbursement-Agent
9. Life-Claims-Agent
10. Property-Claims-Agent
11. Auto-Claims-Agent
12. Payment-Processing-Agent
13. Human-Review-Agent

Output location:

- `agent365/manifests/<agent-slug>/manifest.json`
- `agent365/manifests/<agent-slug>/agenticUserTemplateManifest.json`
- `agent365/manifests/<agent-slug>/color.png`
- `agent365/manifests/<agent-slug>/outline.png`
- `agent365/manifests/<agent-slug>.zip`
- `agent365/manifests/index.json`

## Generate manifests

```powershell
python scripts/generate_agent365_manifests.py
```

Optional flags:

```powershell
python scripts/generate_agent365_manifests.py --clean --version 1.0.0
python scripts/generate_agent365_manifests.py --blueprint-id <default-blueprint-guid>
python scripts/generate_agent365_manifests.py --blueprint-map agent365/blueprint-map.json
```

`--blueprint-map` file format:

```json
{
  "Claim-Orchestrator": "<blueprint-guid-1>",
  "Medical-Professional-Agent": "<blueprint-guid-2>"
}
```

## Publish each agent in Microsoft Admin Center

For each generated `*.zip` package:

1. Open Microsoft Admin Center.
2. Go to **Agents** -> **All agents** -> **Upload custom agent**.
3. Upload one zip from `agent365/manifests/`.
4. Complete the wizard.

Repeat for all 13 packages to make all agents visible.

## Configure each Agent Identity Blueprint backend

After publishing, configure each blueprint in Teams Developer Portal:

1. Open the corresponding Agent Identity Blueprint.
2. Set configuration type to **API Based**.
3. Set **Backend URL** to your deployed Agent365-compatible endpoint (typically `/api/messages`).

> Note: This repo currently automates manifest packaging and publication assets. The backend URL wiring and Agent365 host endpoint must match your deployed service.

## Validate generated artifacts

You can verify the package index:

```powershell
python -c "import json, pathlib; p=pathlib.Path('agent365/manifests/index.json'); print(len(json.loads(p.read_text())))"
```

Expected output: `10`
