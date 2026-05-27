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
| COMP-APPROVE-001 | Network + PA + non-experimental composite | coverage | Composite plan adjudication workflow | deny unless all pass |
| COMP-AUTO-TL-001 | Auto total-loss composite | coverage | Auto total-loss threshold statutes/practice | review when total loss |

## Phase 3 jurisdiction matrix

| Rule family | Jurisdictions | Notes |
|---|---|---|
| OSFI B-20 | `CA` | Canadian mortgage underwriting only. |
| HIPAA minimum necessary | `US`, `US-*` | U.S. medical privacy review only. |
| NCCI bundling | `US`, `US-*` | CMS procedure-to-procedure edits. |
| Other coverage/payment/fraud/property/auto rules | `*` | Global by default unless overridden. |

## Versioning and effective dating

Rules expose `version`, `effective_from`, `effective_until`, and `deprecated`. The engine skips deprecated rules and rules outside the claim `evaluation_date`. OSFI B-20 includes samples: `OSFIB20RuleV1` (2020-2022, TDS 40%), `OSFIB20RuleV2` (current, TDS 44%), and `OSFIB20RuleV3` (future-dated governance sample, TDS 45%).

## Composite examples

* `COMP-APPROVE-001`: approve only if `(in_network AND prior_auth_present AND NOT experimental)`.
* `COMP-AUTO-TL-001`: review as total loss if `(damage_ratio >= 75% OR airbag_deployed)`.

## Telemetry export sample

```text
rules_engine_evaluations_total{rule_id="OSFI-B20-001",outcome="allow"} 1
rules_engine_evaluation_duration_seconds_sum{rule_id="OSFI-B20-001"} 0.000123000
```

## Reference data scale

Phase 3 reference catalogs include 5,200 ICD-10-CM sharded synthetic-format entries, ICD-10-PCS 1,000, CPT 2,000+, HCPCS Level II 1,000, CDT 1,000+, NDC 5,000+, CMS POS, and NUBC revenue-code samples. The loader auto-detects shards, provides LRU caching, substring/token search, and `bulk_validate`.

## Phase 4 Rules (30-rule catalog update)


New rules added in Phase 4:

1. MED-STEP-001 StepTherapyRule - CMS Part D/FDA step therapy review.
2. MED-GENDER-001 GenderAppropriatenessRule - AMA/CMS sex-specific service review.
3. COMP-AML-001 AMLLargeTransactionRule - FinCEN/FINTRAC cash threshold review.
4. COMP-GDPR-001 GDPRMinimizationRule - GDPR Articles 5 and 25 data minimization.
5. COMP-ADA-001 ADAAccommodationRule - ADA accommodation expedited processing.
6. AUTO-MULTI-001 MultiVehicleAllocationRule - NAIC auto liability allocation.
7. LIFE-SUICIDE-001 SuicideClauseRule - two-year suicide exclusion.
8. LIFE-MISREP-001 MaterialMisrepresentationRule - contestability misrepresentation review.
9. PROP-ACV-002 ReplacementVsACVRule - ISO/ACORD ACV vs RCV settlement lookup.

Total deterministic rule catalog target: 30 rules. All rules include source citations in class docstrings.
