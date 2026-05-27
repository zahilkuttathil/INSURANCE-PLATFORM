"""Legacy CSV/JSON importer."""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ImportReport:
    valid: list[dict[str, Any]] = field(default_factory=list)
    errors: list[dict[str, Any]] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.valid) + len(self.errors)

    def as_dict(self) -> dict:
        return {"total": self.total, "valid": len(self.valid), "errors": self.errors, "items": self.valid}


def _map(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "claim_number": row.get("claim_number") or row.get("legacy_claim_id") or row.get("ClaimNo"),
        "domain": row.get("domain") or row.get("lob") or "medical_professional",
        "provider_name": row.get("provider") or row.get("ProviderName"),
        "claimed_amount": row.get("amount") or row.get("ClaimAmount") or 0,
        "service_date": row.get("service_date") or row.get("ServiceDate"),
        "external_ref": row.get("legacy_claim_id") or row.get("ClaimNo"),
    }


def load_legacy(path: str | Path) -> ImportReport:
    source = Path(path)
    rows: list[dict[str, Any]]
    if source.suffix.lower() == ".json":
        data = json.loads(source.read_text(encoding="utf-8"))
        rows = data if isinstance(data, list) else data.get("claims", [])
    else:
        with source.open("r", encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
    report = ImportReport()
    for idx, row in enumerate(rows):
        mapped = _map(row)
        if not mapped.get("claim_number"):
            report.errors.append({"row": idx, "error": "missing claim_number"})
            continue
        report.valid.append(mapped)
    return report
