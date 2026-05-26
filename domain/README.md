# Insurance Domain FSI - `domain/` Package (Phase 1)

Pydantic v2 domain models, medical-code validators, and a rules engine
for the Insurance Domain FSI Platform.

## Architecture

```
domain/
├── models/         # Pydantic v2 claim + underwriting schemas
├── validation/     # ICD-10, CPT, CDT, NDC, DRG, revenue, NPI checkers
├── rules/          # Rules engine + concrete rule packs
│   ├── medical/      coverage, medical necessity, dup billing, NCCI bundling
│   ├── compliance/   OSFI B-20, life contestability
│   └── payment/      deductible, coinsurance, out-of-pocket max
├── test_data/      # JSON fixtures (valid + invalid per claim type)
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

### Business-source citations

* **OSFI B-20** — Guideline B-20 *Residential Mortgage Underwriting Practices*.
  GDS ≤ 39 %, TDS ≤ 44 %, LTV ≤ 80 % (conv.) / ≤ 95 % (insured), MQR floor 5.25 %.
* **ICD-10-CM / ICD-10-PCS** — CDC NCHS / CMS.
* **CPT / HCPCS** — American Medical Association / CMS.
* **CDT** — American Dental Association.
* **NDC** — FDA NDC Directory, HIPAA 11-digit (5-4-2) form.
* **MS-DRG** — CMS Medicare Severity DRG.
* **NUBC revenue codes** — National Uniform Billing Committee (UB-04 FL 42).
* **NPI** — CMS NPI Final Rule with Luhn check on `80840` + NPI.
* **NCCI** — CMS National Correct Coding Initiative (procedure-to-procedure edits).
* **Life contestability** — Canadian Insurance Companies Act s.165 (2-year window);
  mirrored by typical U.S. state statutes.
* **CMS-1500 instructions** & **UB-04 NUBC manual** for the field layouts.

## Running the tests

```powershell
cd C:\Users\zahiljohn\source\repos\copilot-worktrees\INSURANCE-DOMAIN-FSI\zahiljohn-ms-cautious-bassoon
python -m venv .venv-domain
.\.venv-domain\Scripts\Activate.ps1
pip install -r domain\requirements.txt
pytest domain\tests -q
```

`python -m compileall domain` should also be clean.
