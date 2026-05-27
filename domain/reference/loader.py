"""Lazy reference-data catalog loader with sharding, search, and batch validation."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Optional

from pydantic import BaseModel

from domain.validation import ValidationResult


class ReferenceEntry(BaseModel):
    system: str
    code: str
    description: str
    start: str | None = None
    end: str | None = None


class CodeRef(BaseModel):
    system: str
    code: str


class ReferenceCatalog:
    """Lazy JSON-backed reference catalog for common insurance code systems."""

    FILES = {
        "icd10": "icd10cm_full.json",
        "icd10_cm": "icd10cm_full.json",
        "icd10cm": "icd10cm_full.json",
        "icd10_pcs": "icd10pcs_full.json",
        "icd10pcs": "icd10pcs_full.json",
        "cpt": "cpt_full.json",
        "hcpcs": "hcpcs_level_ii.json",
        "hcpcs_level_ii": "hcpcs_level_ii.json",
        "cdt": "cdt_full.json",
        "ndc": "ndc_2024.json",
        "drg": "drg_full.json",
        "ms_drg": "drg_full.json",
        "pos": "place_of_service.json",
        "place_of_service": "place_of_service.json",
        "revenue": "revenue_codes.json",
        "revenue_code": "revenue_codes.json",
    }
    LEGACY_FILES = {
        "icd10cm": "icd10_top500.json",
        "cpt": "cpt_top200.json",
        "ndc": "ndc_sample.json",
    }

    def __init__(self, base_path: Path | None = None) -> None:
        self.base_path = base_path or Path(__file__).resolve().parent
        self._system_cache: dict[str, tuple[ReferenceEntry, ...]] = {}

    @staticmethod
    def _key(system: str) -> str:
        return system.strip().lower().replace("-", "_")

    def _filename(self, system: str) -> str | None:
        key = self._key(system)
        filename = self.FILES.get(key)
        if filename and (self.base_path / filename).exists():
            return filename
        legacy = self.LEGACY_FILES.get(key)
        if legacy and (self.base_path / legacy).exists():
            return legacy
        return filename

    def _shards(self, system: str) -> list[Path]:
        key = self._key(system)
        prefixes = {
            "icd10": "icd10cm",
            "icd10_cm": "icd10cm",
            "icd10cm": "icd10cm",
            "icd10_pcs": "icd10pcs",
            "icd10pcs": "icd10pcs",
        }
        prefix = prefixes.get(key, key)
        return sorted(self.base_path.glob(f"{prefix}_[A-Z].json"))

    @lru_cache(maxsize=128)
    def _load_file(self, filename: str) -> tuple[ReferenceEntry, ...]:
        with (self.base_path / filename).open("r", encoding="utf-8") as fh:
            return tuple(ReferenceEntry(**item) for item in json.load(fh))

    def _candidate_files(self, system: str, code: str | None = None) -> list[str]:
        shards = self._shards(system)
        if shards:
            if code:
                first = str(code).strip().upper()[:1]
                matched = [p.name for p in shards if p.stem.endswith("_" + first)]
                if matched:
                    return matched
            return [p.name for p in shards]
        filename = self._filename(system)
        return [filename] if filename else []

    def _load(self, system: str) -> tuple[ReferenceEntry, ...]:
        key = self._key(system)
        if key not in self._system_cache:
            entries: list[ReferenceEntry] = []
            for filename in self._candidate_files(system):
                entries.extend(self._load_file(filename))
            self._system_cache[key] = tuple(entries)
        return self._system_cache[key]

    def lookup(self, system: str, code: str) -> Optional[ReferenceEntry]:
        key = self._key(system)
        target = str(code).strip().upper().replace("-", "") if key == "ndc" else str(code).strip().upper()
        entries: Iterable[ReferenceEntry]
        files = self._candidate_files(system, target)
        entries = (entry for filename in files for entry in self._load_file(filename)) if files else self._load(system)
        for entry in entries:
            entry_code = entry.code.upper().replace("-", "") if key == "ndc" else entry.code.upper()
            if entry_code == target:
                return entry
            if entry.start and entry.end and entry.start.upper() <= target <= entry.end.upper():
                return ReferenceEntry(system=entry.system, code=target, description=entry.description, start=entry.start, end=entry.end)
        return None

    def search(self, query: str, limit: int = 10) -> list[ReferenceEntry]:
        tokens = [t.lower() for t in query.split() if t]
        needle = query.lower().strip()
        scored: list[tuple[int, ReferenceEntry]] = []
        systems = set(self.FILES) | set(self.LEGACY_FILES)
        seen: set[tuple[str, str]] = set()
        for system in systems:
            for entry in self._load(system):
                ident = (entry.system, entry.code)
                if ident in seen:
                    continue
                seen.add(ident)
                hay = f"{entry.code} {entry.description}".lower()
                score = 0
                if needle and needle in hay:
                    score += 5
                score += sum(2 for token in tokens if token in hay)
                if entry.code.lower().startswith(needle):
                    score += 3
                if score:
                    scored.append((score, entry))
        scored.sort(key=lambda item: (-item[0], item[1].system, item[1].code))
        return [entry for _, entry in scored[:limit]]

    def bulk_validate(self, codes: list[CodeRef]) -> dict[str, ValidationResult]:
        results: dict[str, ValidationResult] = {}
        for ref in codes:
            entry = self.lookup(ref.system, ref.code)
            valid = entry is not None
            key = f"{ref.system}:{ref.code}"
            results[key] = ValidationResult(
                system=ref.system,
                code=ref.code,
                valid=valid,
                normalized_code=entry.code if entry else None,
                message="valid reference code" if valid else f"unknown {ref.system} code",
            )
        return results
