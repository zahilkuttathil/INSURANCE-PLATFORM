"""FHIR R4 Claim and ExplanationOfBenefit adapters."""
from __future__ import annotations

from typing import Any


class FHIRClaimAdapter:
    def write(self, claim: dict[str, Any]) -> dict[str, Any]:
        lines = claim.get("service_lines", [])
        return {
            "resourceType": "Claim",
            "id": claim.get("claim_id", "UNKNOWN"),
            "status": claim.get("status", "active"),
            "type": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/claim-type", "code": claim.get("lob", "professional")}]},
            "use": "claim",
            "patient": {"display": self._member_name(claim.get("member", {}))},
            "diagnosis": [{"sequence": i, "diagnosisCodeableConcept": {"coding": [{"code": c}]}} for i, c in enumerate(claim.get("diagnosis_codes", []), start=1)],
            "item": [self._item(i, line) for i, line in enumerate(lines, start=1)],
            "total": claim.get("total_billed", {"amount": 0, "currency": "USD"}),
        }

    def read(self, resource: dict[str, Any]) -> dict[str, Any]:
        return {
            "claim_id": resource.get("id"),
            "status": resource.get("status", "active"),
            "lob": resource.get("type", {}).get("coding", [{}])[0].get("code", "professional"),
            "diagnosis_codes": [d.get("diagnosisCodeableConcept", {}).get("coding", [{}])[0].get("code") for d in resource.get("diagnosis", [])],
            "service_lines": [self._line(item) for item in resource.get("item", [])],
            "total_billed": resource.get("total", {"amount": 0, "currency": "USD"}),
            "jurisdiction": "US",
        }

    def _item(self, sequence: int, line: dict[str, Any]) -> dict[str, Any]:
        code = line.get("cpt_hcpcs_code") or line.get("procedure_code") or line.get("ndc") or line.get("cdt_code") or "UNKNOWN"
        return {"sequence": sequence, "productOrService": {"coding": [{"code": code}]}, "quantity": {"value": line.get("units", 1)}, "unitPrice": line.get("billed_amount", {"amount": 0, "currency": "USD"})}

    def _line(self, item: dict[str, Any]) -> dict[str, Any]:
        return {"line_number": item.get("sequence"), "procedure_code": item.get("productOrService", {}).get("coding", [{}])[0].get("code"), "units": item.get("quantity", {}).get("value", 1), "billed_amount": item.get("unitPrice", {"amount": 0, "currency": "USD"})}

    def _member_name(self, member: dict[str, Any]) -> str:
        return " ".join(p for p in [member.get("first_name"), member.get("last_name")] if p) or "member"


class FHIRExplanationOfBenefitAdapter:
    def write(self, eob: dict[str, Any]) -> dict[str, Any]:
        return {"resourceType": "ExplanationOfBenefit", "id": eob.get("eob_id", eob.get("claim_id", "UNKNOWN")), "status": eob.get("status", "active"), "claim": {"reference": f"Claim/{eob.get('claim_id', 'UNKNOWN')}"}, "payment": {"amount": eob.get("paid_amount", {"amount": 0, "currency": "USD"})}}

    def read(self, resource: dict[str, Any]) -> dict[str, Any]:
        ref = resource.get("claim", {}).get("reference", "/UNKNOWN")
        return {"eob_id": resource.get("id"), "claim_id": ref.rsplit("/", 1)[-1], "status": resource.get("status"), "paid_amount": resource.get("payment", {}).get("amount")}
