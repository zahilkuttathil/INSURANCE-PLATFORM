"""Sample legacy import datasets for tests and demos."""
from __future__ import annotations

SAMPLE_LEGACY_CSV = "legacy_claim_id,lob,provider,amount,service_date\nL-1001,medical_professional,Contoso Clinic,125.50,2025-01-02\nL-1002,dental,Fabrikam Dental,88.00,2025-01-03\n"
SAMPLE_LEGACY_JSON = [{"ClaimNo": "J-2001", "ProviderName": "Northwind Health", "ClaimAmount": "199.99", "ServiceDate": "2025-02-01"}]
SAMPLE_LEGACY_MIXED = [{"legacy_claim_id": "M-3001", "lob": "pharmacy", "amount": "45.10"}, {"lob": "medical_professional"}]
