# Test Data Fixtures

Synthetic claim and application fixtures used by `domain/tests`.

All identifiers are fake (e.g. `JANE DOE`, `JOHN DOE`). No real PII or PHI.

Each claim type has:
- `*_valid_1.json`, `*_valid_2.json` — happy path payloads that should
  parse cleanly into the corresponding Pydantic v2 model.
- `*_invalid.json` — payload that violates a constraint and should raise
  `ValidationError`.

The mortgage application set additionally includes one fixture that
passes OSFI B-20 limits and one that intentionally fails the TDS limit.
