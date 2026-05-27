# Domain v2.0 Certification Packs

Eight launch certification packs bind jurisdictions, LOBs, validators, rules, and attestation text.

| Pack | Controls | Required validators |
|---|---|---|
| CA_MORTGAGE | OSFI B-20, B-21, E-21 | income documents, LTV, GDS/TDS, audit chain |
| US_MEDICAL | HIPAA, CMS NCD, NCCI | ICD-10, CPT/HCPCS, NPI, POS |
| US_DENTAL | ADA, CDT | CDT, tooth, NPI |
| US_PHARMACY | NCPDP, FDA, DEA, HIPAA | NDC, BIN/PCN, NPI |
| US_AUTO | NAIC Auto Model | VIN, loss date, liability allocation |
| US_PROPERTY | NAIC P&C Model | policy form, loss cause, valuation |
| US_LIFE | NAIC Life Model, contestability | death certificate, beneficiary, contestability |
| EU_GDPR_GENERAL | GDPR, jurisdiction overlays | minimization, lawful basis, retention |

## P4 rule citations retained

OSFI-B20-001, COMP-HIPAA-001, COMP-FWA-001, COMP-AML-001, COMP-GDPR-001, COMP-ADA-001, LIFE-CONTEST-001, LIFE-SUICIDE-001, LIFE-MISREP-001, MED-STEP-001, MED-GENDER-001, AUTO-MULTI-001, PROP-ACV-002, AUTO-LIAB-001, AUTO-TL-001, PAY-COINS-001, MED-AGE-001, MED-NCCI-001, PROP-AOG-001, PAY-DED-001, PROP-RCV-001, MED-COV-001, PAY-NET-001, MED-DUP-001, PAY-OOP-001, MED-EXP-001, PAY-COB-001, MED-FREQ-001, MED-NEC-001, MED-PA-001.

Certificates are HMAC-SHA256 signed and include pack id, claim hash, findings, mandatory frameworks, validators, applicable rules, and attestation text.
