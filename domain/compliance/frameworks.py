"""Compliance framework registry for insurance decisions."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ComplianceFramework(str, Enum):
    OSFI_B20 = "OSFI_B20"
    HIPAA = "HIPAA"
    OWASP = "OWASP"
    PCI_DSS = "PCI_DSS"
    SOC2 = "SOC2"
    GDPR = "GDPR"
    CCPA = "CCPA"
    AML_KYC = "AML_KYC"
    NAIC_MODEL = "NAIC_MODEL"
    OSFI_E21 = "OSFI_E21"


@dataclass(frozen=True)
class FrameworkInfo:
    framework: ComplianceFramework
    version: str
    description: str


FRAMEWORKS: dict[ComplianceFramework, FrameworkInfo] = {
    ComplianceFramework.OSFI_B20: FrameworkInfo(ComplianceFramework.OSFI_B20, "2023", "Residential mortgage underwriting expectations."),
    ComplianceFramework.HIPAA: FrameworkInfo(ComplianceFramework.HIPAA, "45 CFR Parts 160/164", "PHI privacy, security and administrative safeguards."),
    ComplianceFramework.OWASP: FrameworkInfo(ComplianceFramework.OWASP, "ASVS 4.0.3", "Application security verification controls."),
    ComplianceFramework.PCI_DSS: FrameworkInfo(ComplianceFramework.PCI_DSS, "4.0", "Payment card data security requirements."),
    ComplianceFramework.SOC2: FrameworkInfo(ComplianceFramework.SOC2, "TSC 2017", "Security, availability, confidentiality, processing integrity and privacy criteria."),
    ComplianceFramework.GDPR: FrameworkInfo(ComplianceFramework.GDPR, "Regulation (EU) 2016/679", "EU personal data processing obligations."),
    ComplianceFramework.CCPA: FrameworkInfo(ComplianceFramework.CCPA, "CPRA amended", "California consumer privacy rights."),
    ComplianceFramework.AML_KYC: FrameworkInfo(ComplianceFramework.AML_KYC, "FinCEN/BSA", "Customer due diligence and suspicious activity controls."),
    ComplianceFramework.NAIC_MODEL: FrameworkInfo(ComplianceFramework.NAIC_MODEL, "Model laws", "Insurance market conduct and data security model controls."),
    ComplianceFramework.OSFI_E21: FrameworkInfo(ComplianceFramework.OSFI_E21, "2024", "Operational risk and resilience management expectations."),
}
