"""Jurisdiction/LOB certification packs for auditor attestations.

Sources cited by controls include OSFI B-20/B-21/E-21, HIPAA, CMS NCD,
CMS NCCI, ADA dental/CDT, NCPDP, FDA, DEA, NAIC model laws, and GDPR.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any


class PackId(str, Enum):
    CA_MORTGAGE = "CA_MORTGAGE"
    US_MEDICAL = "US_MEDICAL"
    US_DENTAL = "US_DENTAL"
    US_PHARMACY = "US_PHARMACY"
    US_AUTO = "US_AUTO"
    US_PROPERTY = "US_PROPERTY"
    US_LIFE = "US_LIFE"
    EU_GDPR_GENERAL = "EU_GDPR_GENERAL"


@dataclass(frozen=True)
class CertificationPack:
    pack_id: PackId
    jurisdiction: str
    lob: str
    applicable_rules: tuple[str, ...]
    required_validators: tuple[str, ...]
    mandatory_frameworks: tuple[str, ...]
    attestation_template: str

    def attest(self, claim_id: str, outcome: str) -> str:
        return self.attestation_template.format(pack_id=self.pack_id.value, claim_id=claim_id, outcome=outcome)


COMMON_PAYMENT_RULES = ("PAY-DED-001", "PAY-COINS-001", "PAY-OOP-001", "PAY-NET-001", "PAY-COB-001")

PACKS: dict[PackId, CertificationPack] = {
    PackId.CA_MORTGAGE: CertificationPack(
        PackId.CA_MORTGAGE, "CA", "mortgage",
        ("OSFI-B20-001", "COMP-FWA-001", "COMP-AML-001"),
        ("income_document_validator", "ltv_validator", "gds_tds_validator", "audit_chain_validator"),
        ("OSFI_B20", "OSFI_B21", "OSFI_E21"),
        "Pack {pack_id}: claim/application {claim_id} certified for OSFI B-20/B-21/E-21 controls with outcome {outcome}.",
    ),
    PackId.US_MEDICAL: CertificationPack(
        PackId.US_MEDICAL, "US", "medical",
        ("COMP-HIPAA-001", "MED-NCCI-001", "MED-NEC-001", "MED-PA-001", "MED-DUP-001", "MED-FREQ-001", "MED-AGE-001", "MED-GENDER-001", "MED-STEP-001", "MED-EXP-001", *COMMON_PAYMENT_RULES),
        ("icd10_validator", "cpt_validator", "hcpcs_validator", "npi_validator", "place_of_service_validator"),
        ("HIPAA", "CMS_NCD", "NCCI"),
        "Pack {pack_id}: claim {claim_id} certified for HIPAA/CMS NCD/NCCI controls with outcome {outcome}.",
    ),
    PackId.US_DENTAL: CertificationPack(
        PackId.US_DENTAL, "US", "dental",
        ("COMP-ADA-001", "MED-DUP-001", *COMMON_PAYMENT_RULES),
        ("cdt_validator", "ada_tooth_validator", "npi_validator"),
        ("ADA", "CDT"),
        "Pack {pack_id}: claim {claim_id} certified for ADA dental and CDT controls with outcome {outcome}.",
    ),
    PackId.US_PHARMACY: CertificationPack(
        PackId.US_PHARMACY, "US", "pharmacy",
        ("COMP-HIPAA-001", "MED-STEP-001", "MED-PA-001", "MED-EXP-001", *COMMON_PAYMENT_RULES),
        ("ndc_validator", "bin_pcn_validator", "npi_validator"),
        ("NCPDP", "FDA", "DEA", "HIPAA"),
        "Pack {pack_id}: claim {claim_id} certified for NCPDP/FDA/DEA controls with outcome {outcome}.",
    ),
    PackId.US_AUTO: CertificationPack(
        PackId.US_AUTO, "US", "auto",
        ("AUTO-LIAB-001", "AUTO-TL-001", "AUTO-MULTI-001", "COMP-FWA-001"),
        ("vin_validator", "loss_date_validator", "liability_allocation_validator"),
        ("NAIC_AUTO_MODEL",),
        "Pack {pack_id}: claim {claim_id} certified for NAIC Auto Model controls with outcome {outcome}.",
    ),
    PackId.US_PROPERTY: CertificationPack(
        PackId.US_PROPERTY, "US", "property",
        ("PROP-AOG-001", "PROP-RCV-001", "PROP-ACV-002", "COMP-FWA-001"),
        ("policy_form_validator", "loss_cause_validator", "valuation_validator"),
        ("NAIC_PC_MODEL",),
        "Pack {pack_id}: claim {claim_id} certified for NAIC P&C Model controls with outcome {outcome}.",
    ),
    PackId.US_LIFE: CertificationPack(
        PackId.US_LIFE, "US", "life",
        ("LIFE-CONTEST-001", "LIFE-SUICIDE-001", "LIFE-MISREP-001", "COMP-AML-001"),
        ("death_certificate_validator", "beneficiary_validator", "contestability_validator"),
        ("NAIC_LIFE_MODEL", "CONTESTABILITY"),
        "Pack {pack_id}: claim {claim_id} certified for NAIC Life Model/contestability controls with outcome {outcome}.",
    ),
    PackId.EU_GDPR_GENERAL: CertificationPack(
        PackId.EU_GDPR_GENERAL, "EU", "general",
        ("COMP-GDPR-001", "COMP-FWA-001"),
        ("data_minimization_validator", "lawful_basis_validator", "retention_validator"),
        ("GDPR", "JURISDICTION_OVERLAYS"),
        "Pack {pack_id}: claim {claim_id} certified for GDPR and jurisdiction overlays with outcome {outcome}.",
    ),
}

_LOB_PACKS = {
    ("CA", "mortgage"): PackId.CA_MORTGAGE,
    ("US", "medical"): PackId.US_MEDICAL,
    ("US", "medical_professional"): PackId.US_MEDICAL,
    ("US", "medical_institutional"): PackId.US_MEDICAL,
    ("US", "dental"): PackId.US_DENTAL,
    ("US", "pharmacy"): PackId.US_PHARMACY,
    ("US", "auto"): PackId.US_AUTO,
    ("US", "automotive"): PackId.US_AUTO,
    ("US", "property"): PackId.US_PROPERTY,
    ("US", "life"): PackId.US_LIFE,
}


def _value(obj: Any, *names: str, default: Any = None) -> Any:
    for name in names:
        if isinstance(obj, dict) and name in obj:
            return obj[name]
        if hasattr(obj, name):
            return getattr(obj, name)
    return default


def pack_for_claim(claim: Any) -> CertificationPack:
    jurisdiction = str(_value(claim, "jurisdiction", default="US") or "US").upper()
    if jurisdiction.startswith(("EU", "DE", "FR", "ES", "IT", "NL", "IE")):
        return PACKS[PackId.EU_GDPR_GENERAL]
    lob = str(_value(claim, "lob", "claim_type", default="medical") or "medical").lower()
    if "." in lob:
        lob = lob.rsplit(".", 1)[-1]
    return PACKS[_LOB_PACKS.get((jurisdiction.split("-", 1)[0], lob), PackId.US_MEDICAL)]
