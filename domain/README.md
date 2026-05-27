# Insurance Domain FSI - `domain/` Package (Phase 2)

Pydantic v2 domain models, hardened validators, a 21-rule adjudication library,
reference catalogs, and tamper-evident decision provenance for the Insurance Domain FSI Platform.

## Architecture

```
domain/
├── models/         # Pydantic v2 claim + underwriting schemas
├── validation/     # ICD-10, CPT, HCPCS, CDT, NDC, DRG, revenue, NPI, POS, tooth, BIN/PCN
├── rules/          # Rules engine + concrete rule packs
│   ├── medical/      coverage, medical necessity, dup billing, NCCI, PA, frequency, age, experimental
│   ├── compliance/   OSFI B-20, life contestability, HIPAA minimum necessary, fraud indicators
│   ├── payment/      deductible, coinsurance, OOP max, network discount, coordination of benefits
│   ├── automotive/   total loss, liability allocation
│   └── property/     act-of-God exclusion, ACV/RCV settlement
├── reference/      # Lazy JSON reference-code catalog
├── audit/          # SHA-256 chained decision records
├── test_data/      # JSON fixtures (Phase 1 + Phase 2 stress fixtures)
└── tests/          # pytest test suite
```

### Claim Types Modelled (8)

| Module | Form / standard |
|---|---|
| `medical_professional` | CMS-1500 (CPT/HCPCS, ICD-10-CM, POS) |
| `medical_institutional` | UB-04 (DRG, ICD-10-PCS, revenue codes) |
| `dental` | ADA Dental Claim (CDT codes, tooth 1-32/A-T) |
| `pharmacy` | NCPDP D.0 (11-digit NDC, formulary tier) |
| `vision_medical` | CMS-1500 ophthalmology |
| `vision_benefit` | optical hardware + plan allowance |
| `reimbursement` | receipt-based, multi-currency w/ FX rate |
| `life` | death benefit + death certificate |

### Underwriting (2)

| Module | Purpose |
|---|---|
| `underwriting_life_health` | APS analysis (impairments / family hx / requirements) |
| `mortgage_application` | OSFI B-20 application (T4, paystub, employment letter) |

### Rule library (21)

See [`RULES_CATALOG.md`](RULES_CATALOG.md) for IDs, categories, citations, and default decisions.
Phase 2 adds prior authorization, experimental procedure, frequency, age appropriateness,
HIPAA audit, fraud indicators, network discount, COB, auto total loss/liability, and
property exclusion/settlement rules.

### Validators (12 systems)

Use specific helpers or the central dispatcher:

```python
from domain.validation import validate_code

result = validate_code("hcpcs", "J7050")
assert result.valid
```

The dispatcher covers ICD-10-CM/PCS, CPT, HCPCS Level II, CDT, NDC, MS-DRG,
revenue codes, NPI, ADA tooth numbers, pharmacy BIN/PCN, and CMS POS codes.

### Reference catalog usage

```python
from domain.reference import ReferenceCatalog

catalog = ReferenceCatalog()
entry = catalog.lookup("cpt", "99213")
```

Catalog JSON files are lazy-loaded and kept compact for source control.

### Audit chain pattern

```python
from domain.audit import DecisionChain

chain = DecisionChain()
record = chain.append(rule_result, inputs={"claim_id": "SYN-1"}, cited_sources=["CMS NCCI"])
assert chain.verify()
```

Each `DecisionRecord` stores rule id/version, input hash, outcome, reasoning, cited sources,
evaluation timestamp, previous hash, and its own SHA-256 record hash.

### Business-source citations

* **OSFI B-20** — Guideline B-20 *Residential Mortgage Underwriting Practices*.
  GDS ≤ 39 %, TDS ≤ 44 %, LTV ≤ 80 % (conv.) / ≤ 95 % (insured), MQR floor 5.25 %.
* **ICD-10-CM / ICD-10-PCS** — CDC NCHS / CMS.
* **CPT / HCPCS** — American Medical Association / CMS.
* **CDT** — American Dental Association.
* **NDC** — FDA NDC Directory, HIPAA 11-digit (5-4-2) form.
* **MS-DRG** — CMS Medicare Severity DRG.
* **CMS POS** — CMS Place of Service code set.
* **NUBC revenue codes** — National Uniform Billing Committee (UB-04 FL 42).
* **NPI** — CMS NPI Final Rule with Luhn check on `80840` + NPI.
* **NCCI** — CMS National Correct Coding Initiative (procedure-to-procedure edits).
* **HIPAA minimum necessary** — 45 CFR 164.502(b), 164.514(d).
* **Fraud/waste/abuse** — CMS Program Integrity Manual and OIG FWA risk areas.
* **Life contestability** — Canadian Insurance Companies Act s.165 (2-year window);
  mirrored by typical U.S. state statutes.
* **CMS-1500 instructions** & **UB-04 NUBC manual** for the field layouts.

## Running the tests

```powershell
cd C:\Users\zahiljohn\source\repos\copilot-worktrees\INSURANCE-DOMAIN-FSI\zahiljohn-ms-cautious-bassoon
python -m venv .venv-p2-domain
.\.venv-p2-domain\Scripts\Activate.ps1
pip install -r domain\requirements.txt
pytest domain\tests -q
```

`python -m compileall domain` should also be clean.
