"""Map rule IDs to compliance frameworks and control identifiers."""
from __future__ import annotations

from dataclasses import dataclass
from domain.compliance.frameworks import ComplianceFramework


@dataclass(frozen=True)
class ControlMapping:
    framework: ComplianceFramework
    control_id: str
    description: str = ""


DEFAULT_RULE_MAPPINGS: dict[str, list[ControlMapping]] = {
    "OSFI-B20": [ControlMapping(ComplianceFramework.OSFI_B20, "Principle 3"), ControlMapping(ComplianceFramework.OSFI_B20, "Principle 4")],
    "OSFI-B20-001": [ControlMapping(ComplianceFramework.OSFI_B20, "Principle 3"), ControlMapping(ComplianceFramework.OSFI_B20, "Principle 4")],
    "OSFI-B20-V1": [ControlMapping(ComplianceFramework.OSFI_B20, "Principle 3")],
    "OSFI-B20-V2": [ControlMapping(ComplianceFramework.OSFI_B20, "Principle 3"), ControlMapping(ComplianceFramework.OSFI_B20, "Principle 4")],
    "OSFI-B20-V3": [ControlMapping(ComplianceFramework.OSFI_B20, "Principle 2"), ControlMapping(ComplianceFramework.OSFI_B20, "Principle 3")],
    "HIPAA-MIN-001": [ControlMapping(ComplianceFramework.HIPAA, "164.502"), ControlMapping(ComplianceFramework.HIPAA, "164.514")],
    "COMP-HIPAA-001": [ControlMapping(ComplianceFramework.HIPAA, "164.502"), ControlMapping(ComplianceFramework.HIPAA, "164.514")],
    "COMP-FWA-001": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Market Conduct"), ControlMapping(ComplianceFramework.OSFI_E21, "E21-4")],
    "COMP-AML-001": [ControlMapping(ComplianceFramework.AML_KYC, "CDD"), ControlMapping(ComplianceFramework.AML_KYC, "EDD")],
    "COMP-GDPR-001": [ControlMapping(ComplianceFramework.GDPR, "Article 5"), ControlMapping(ComplianceFramework.GDPR, "Article 25")],
    "COMP-ADA-001": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Accessibility")],
    "LIFE-CONTEST-001": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Contestability")],
    "LIFE-SUICIDE-001": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Suicide Clause")],
    "LIFE-MISREP-001": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Contestability")],
    "MED-STEP-001": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Utilization Management")],
    "MED-GENDER-001": [ControlMapping(ComplianceFramework.HIPAA, "164.502")],
    "AUTO-MULTI-001": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Claims Settlement")],
    "PROP-ACV-002": [ControlMapping(ComplianceFramework.NAIC_MODEL, "Claims Settlement")],
}


def map_rule(rule_or_id: object) -> list[ControlMapping]:
    rule_id = getattr(rule_or_id, "rule_id", str(rule_or_id))
    return list(DEFAULT_RULE_MAPPINGS.get(rule_id, []))
