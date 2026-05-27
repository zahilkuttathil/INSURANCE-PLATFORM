"""Lazy reference-data catalog loader."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from pydantic import BaseModel


class ReferenceEntry(BaseModel):
    system: str
    code: str
    description: str
    start: str | None = None
    end: str | None = None


class ReferenceCatalog:
    """Lazy JSON-backed reference catalog for common insurance code systems."""

    FILES = {
        "icd10": "icd10_top500.json",
        "icd10_cm": "icd10_top500.json",
        "cpt": "cpt_top200.json",
        "cdt": "cdt_full.json",
        "ndc": "ndc_sample.json",
        "drg": "drg_full.json",
        "ms_drg": "drg_full.json",
    }

    def __init__(self, base_path: Path | None = None) -> None:
        self.base_path = base_path or Path(__file__).resolve().parent
        self._cache: dict[str, list[ReferenceEntry]] = {}

    def _load(self, system: str) -> list[ReferenceEntry]:
        key = system.lower().replace("-", "_")
        filename = self.FILES.get(key)
        if filename is None:
            return []
        if filename not in self._cache:
            with (self.base_path / filename).open("r", encoding="utf-8") as fh:
                self._cache[filename] = [ReferenceEntry(**item) for item in json.load(fh)]
        return self._cache[filename]

    def lookup(self, system: str, code: str) -> Optional[ReferenceEntry]:
        target = str(code).strip().upper().replace("-", "") if system.lower() == "ndc" else str(code).strip().upper()
        for entry in self._load(system):
            entry_code = entry.code.upper().replace("-", "") if system.lower() == "ndc" else entry.code.upper()
            if entry_code == target:
                return entry
            if entry.start and entry.end and entry.start.upper() <= target <= entry.end.upper():
                return ReferenceEntry(system=entry.system, code=target, description=entry.description, start=entry.start, end=entry.end)
        return None
