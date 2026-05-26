# Demo Recording & Replay (Deterministic)

Use this flow to run a clean demo once, keep evidence, and replay the exact same scenario later.

## 1) Record a baseline demo run

Use an existing matrix/e2e script and save the resulting CSV (already supported).

Example:

```powershell
./scripts/e2e_massive_matrix_test.ps1 -ApprovePerCombo 6 -DenyPerCombo 2
```

This writes a CSV like:

- `scripts/e2e_massive_matrix_results_YYYYMMDD-HHMMSS.csv`

That CSV becomes your **demo manifest** (it contains `Backend`, `Autopay`, and `FileName`).

## 2) Replay the exact scenario

Use the new replay helper:

```powershell
./scripts/replay_demo_from_csv.ps1 -InputCsv scripts/e2e_massive_matrix_results_YYYYMMDD-HHMMSS.csv
```

Optional:

```powershell
./scripts/replay_demo_from_csv.ps1 `
  -InputCsv scripts/e2e_massive_matrix_results_YYYYMMDD-HHMMSS.csv `
  -ApiUrl https://api.<your-env>.azurecontainerapps.io `
  -TestDir scripts/test_claims `
  -ProcessTimeoutSec 360
```

Output replay CSV:

- `scripts/demo_replay_results_YYYYMMDD-HHMMSS.csv`

## 3) Validate quickly before going live

```powershell
pwsh -NoProfile -File scripts/smoke_claims_endpoints.ps1
```

## 4) Record for presentation

Recommended lightweight setup:

- Use Windows `Win + Alt + R` (Xbox Game Bar) or OBS.
- Start recording **after** you run the replay command.
- Keep terminal + browser side-by-side so audience can see command and UI impact.

## 5) Suggested demo pack artifacts

Save these together for reproducibility:

- Manifest CSV (`e2e_massive_matrix_results_...csv`)
- Replay output CSV (`demo_replay_results_...csv`)
- Any `docs/replay-audit-...` files (if Logic App replay is part of the story)
- Optional screen capture file (`.mp4`)

## Notes

- Replay uses file names from the CSV and expects them under `scripts/test_claims` unless `-TestDir` is provided.
- It applies backend/autopay settings per row, then uploads and process-directs each file.
- If a file is missing, row status is `file-missing` and replay continues.
