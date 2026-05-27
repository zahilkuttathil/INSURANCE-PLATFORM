"""Jurisdiction-to-rule applicability mapping."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable


@dataclass
class JurisdictionRegistry:
    """Map jurisdiction codes to applicable rule IDs or families."""

    rule_map: dict[str, set[str]] = field(default_factory=dict)

    def register(self, jurisdiction: str, rule_ids: Iterable[str]) -> None:
        self.rule_map.setdefault(jurisdiction.upper(), set()).update(rule_ids)

    def applicable_rule_ids(self, jurisdiction: str) -> set[str]:
        code = jurisdiction.upper()
        country = code.split("-", 1)[0]
        applicable = set(self.rule_map.get("*", set()))
        applicable.update(self.rule_map.get(country, set()))
        applicable.update(self.rule_map.get(code, set()))
        return applicable

    def is_applicable(self, rule: object, jurisdiction: str) -> bool:
        rule_jurisdictions = {j.upper() for j in getattr(rule, "jurisdictions", {"*"})}
        if "*" in rule_jurisdictions:
            return True
        code = jurisdiction.upper()
        country = code.split("-", 1)[0]
        return code in rule_jurisdictions or country in rule_jurisdictions


DEFAULT_REGISTRY = JurisdictionRegistry()
DEFAULT_REGISTRY.register("CA", {"OSFI-B20-001"})
DEFAULT_REGISTRY.register("US", {"COMP-HIPAA-001", "MED-NCCI-001"})
