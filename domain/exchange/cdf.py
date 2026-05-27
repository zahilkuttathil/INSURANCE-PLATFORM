"""Common Data Format (CDF) for cross-system claim exchanges."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class CommonDataFormat:
    version: str = "2.0"

    def from_claim(self, claim: Any) -> dict[str, Any]:
        data = claim.model_dump(mode="json") if hasattr(claim, "model_dump") else dict(claim)
        return {
            "cdf_version": self.version,
            "claim_id": data.get("claim_id") or data.get("application_id"),
            "lob": str(data.get("lob") or data.get("claim_type") or "general").split(".")[-1],
            "jurisdiction": data.get("jurisdiction", "US"),
            "member": data.get("member") or data.get("applicant"),
            "provider": data.get("billing_provider") or data.get("provider"),
            "diagnosis_codes": data.get("diagnosis_codes", []),
            "service_lines": data.get("service_lines", []),
            "total_billed": data.get("total_billed") or data.get("requested_loan_amount") or data.get("amount"),
            "raw": data,
        }

    def to_claim(self, cdf: dict[str, Any]) -> dict[str, Any]:
        raw = dict(cdf.get("raw") or {})
        raw.setdefault("claim_id", cdf.get("claim_id"))
        raw.setdefault("lob", cdf.get("lob"))
        raw.setdefault("jurisdiction", cdf.get("jurisdiction"))
        raw.setdefault("service_lines", cdf.get("service_lines", []))
        raw.setdefault("diagnosis_codes", cdf.get("diagnosis_codes", []))
        if cdf.get("total_billed") is not None:
            raw.setdefault("total_billed", cdf["total_billed"])
        return raw
