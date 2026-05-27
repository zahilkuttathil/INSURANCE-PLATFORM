"""Detect conflicting rules when claims span jurisdictions."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable


@dataclass(frozen=True)
class Conflict:
    rules: tuple[str, str]
    jurisdictions: tuple[str, ...]
    severity: str
    description: str
    resolution_hint: str


class ConflictDetector:
    def detect(self, claim: dict[str, Any], rule_ids: Iterable[str]) -> tuple[Conflict, ...]:
        rules = set(rule_ids)
        jurisdictions = tuple(str(j).upper() for j in claim.get("jurisdictions", [claim.get("jurisdiction", "US")]))
        conflicts: list[Conflict] = []
        if "OSFI-B20-001" in rules and "COMP-GDPR-001" in rules and any(j.startswith("CA") for j in jurisdictions) and any(j.startswith(("EU", "DE", "FR", "ES", "IT", "NL")) for j in jurisdictions):
            conflicts.append(Conflict(("OSFI-B20-001", "COMP-GDPR-001"), jurisdictions, "high", "OSFI mortgage underwriting evidence retention can conflict with GDPR data minimization/erasure expectations.", "Retain only B-20 evidence required for underwriting, pseudonymize EU personal data, and document lawful basis/retention schedule."))
        if "COMP-HIPAA-001" in rules and "COMP-GDPR-001" in rules and claim.get("cross_border_phi"):
            conflicts.append(Conflict(("COMP-HIPAA-001", "COMP-GDPR-001"), jurisdictions, "medium", "US PHI disclosure workflows must be reconciled with GDPR transfer and minimization obligations.", "Apply the stricter field set and record a transfer mechanism before disclosure."))
        return tuple(conflicts)
