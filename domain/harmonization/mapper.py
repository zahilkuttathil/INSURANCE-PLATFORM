"""Map equivalent insurance/compliance rules across jurisdictions."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RuleEquivalence:
    source_rule: str
    target_rule: str
    relationship: str
    rationale: str


DEFAULT_EQUIVALENCES = (
    RuleEquivalence("COMP-HIPAA-001", "COMP-GDPR-001", "analogous", "HIPAA minimum necessary maps to GDPR data minimization."),
    RuleEquivalence("OSFI-B20-001", "NAIC_UNDERWRITING_SUITABILITY", "analogous", "Both govern prudent underwriting/suitability controls."),
    RuleEquivalence("COMP-AML-001", "EU_AML_CDD", "equivalent", "Large transaction review aligns with AML customer due diligence."),
    RuleEquivalence("COMP-FWA-001", "EU_INSURANCE_FRAUD", "equivalent", "Fraud, waste, and abuse indicators support anti-fraud obligations."),
)


class HarmonizationMapper:
    def __init__(self, equivalences: tuple[RuleEquivalence, ...] = DEFAULT_EQUIVALENCES) -> None:
        self.equivalences = equivalences

    def equivalents_for(self, rule_id: str) -> tuple[RuleEquivalence, ...]:
        return tuple(e for e in self.equivalences if e.source_rule == rule_id or e.target_rule == rule_id)

    def map_rules(self, rule_ids: set[str]) -> dict[str, tuple[RuleEquivalence, ...]]:
        return {rule_id: self.equivalents_for(rule_id) for rule_id in rule_ids}
