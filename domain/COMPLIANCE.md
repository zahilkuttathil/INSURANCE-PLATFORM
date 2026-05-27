# Domain Compliance Frameworks

Phase 4 adds a deterministic compliance layer for OSFI B-20, HIPAA, OWASP, PCI DSS, SOC2, GDPR, CCPA, AML/KYC, NAIC model controls, and OSFI E-21 operational risk.

## Control coverage

- HIPAA: 164.502, 164.514, 164.530
- OSFI B-20: Principles 1-5
- OSFI E-21: operational risk governance, resilience, change/third-party/technology risk, incident/loss-data controls
- PCI DSS: Requirements 1-12
- AML/KYC: KYC, CDD, EDD
- GDPR: Articles 5, 7, 17, 25, 32
- CCPA: 1798.100-1798.150

`domain.compliance.mapper` maps rule IDs to framework controls. `ComplianceScorecardGenerator` converts rule outcomes into pass/fail/warn control evaluations and framework version provenance.
