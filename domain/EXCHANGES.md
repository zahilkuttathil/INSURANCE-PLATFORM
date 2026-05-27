# Domain v2.0 Exchange Adapters

- `exchange.x12`: deterministic ANSI X12 837 claim submission and 835 remittance read/write subsets.
- `exchange.hl7_fhir`: FHIR R4 Claim and ExplanationOfBenefit resource adapters.
- `exchange.iso20022`: ISO 20022 customer credit transfer payment message subset.
- `exchange.cdf`: common data format used between adapters and internal claim dictionaries.

The adapters avoid external dependencies and are intended for gateway mapping, certification fixtures, and round-trip regression tests.
