# Domain Rules Catalog

| Rule ID | Name | Category | Source citation | Default |
|---|---|---|---|---|
| MED-COV-001 | In-network coverage | coverage | CMS-1500 / plan network design | deny out-of-network |
| MED-NEC-001 | Medical necessity | medical_necessity | ICD-10-CM/CPT payer medical policy | deny unsupported diagnosis |
| MED-DUP-001 | Duplicate billing | duplicate_billing | CMS claims-processing duplicate edits | deny duplicates |
| MED-NCCI-001 | NCCI bundling | bundling | CMS National Correct Coding Initiative | review |
| OSFI-B20-001 | OSFI B-20 mortgage | compliance | OSFI Guideline B-20 | deny |
| LIFE-CONTEST-001 | Life contestability | compliance | Insurance Companies Act s.165 / 2-year clauses | review/deny suicide |
| PAY-DED-001 | Deductible | payment | Summary of Benefits deductible provisions | allow with adjustment |
| PAY-COINS-001 | Coinsurance | payment | Summary of Benefits coinsurance provisions | allow with adjustment |
| PAY-OOP-001 | Out-of-pocket maximum | payment | Summary of Benefits OOP max provisions | allow with adjustment |
| MED-PA-001 | Prior authorization required | medical_necessity | CMS Medicare Managed Care Manual / payer UM policy | deny |
| MED-EXP-001 | Experimental procedure | coverage | Medical policy investigational exclusions / CMS LCD concepts | deny |
| MED-FREQ-001 | Frequency limit | coverage | CMS preventive-service frequency / plan annual limits | deny |
| MED-AGE-001 | Age appropriateness | medical_necessity | USPSTF colorectal screening age 45 guidance | deny |
| COMP-HIPAA-001 | HIPAA minimum necessary | compliance | HIPAA 45 CFR 164.502(b), 164.514(d) | review |
| COMP-FWA-001 | Fraud indicators | fraud | CMS Program Integrity Manual / OIG FWA concepts | review |
| PAY-NET-001 | Network discount | payment | Provider participation agreement contracted rates | allow with adjustment |
| PAY-COB-001 | Coordination of benefits | payment | NAIC COB model regulation | allow with adjustment |
| AUTO-TL-001 | Auto total loss threshold | coverage | Auto physical damage ACV threshold statutes/practice | review |
| AUTO-LIAB-001 | Liability allocation | payment | Pure comparative negligence frameworks | allow with adjustment |
| PROP-AOG-001 | Act-of-God exclusion | coverage | ISO property exclusions / endorsements | deny |
| PROP-RCV-001 | Replacement cost | payment | ISO ACV/RCV loss settlement provisions | allow with adjustment |
