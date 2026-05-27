"""ANSI X12 837 claim submission and 835 remittance adapters.

The adapters implement a deterministic subset suitable for certification and
round-trip testing; production gateways can map the CDF fields to full TR3s.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any

SEG = "~"
ELM = "*"


def _amount(value: Any) -> str:
    if isinstance(value, dict):
        value = value.get("amount", 0)
    return str(Decimal(str(value or 0)).quantize(Decimal("0.01")))


class X12837Adapter:
    """Read/write a compact ANSI X12 837 professional claim representation."""

    def write(self, claim: dict[str, Any]) -> str:
        claim_id = claim.get("claim_id", "UNKNOWN")
        total = _amount(claim.get("total_billed", claim.get("amount", 0)))
        segments = ["ISA*00*          *00*          *ZZ*SENDER         *ZZ*RECEIVER       *250101*0000*^*00501*000000001*0*T*:" , "GS*HC*SENDER*RECEIVER*20250101*0000*1*X*005010X222A1", "ST*837*0001*005010X222A1", f"BHT*0019*00*{claim_id}*20250101*0000*CH", f"CLM*{claim_id}*{total}***11:B:1*Y*A*Y*I"]
        for dx in claim.get("diagnosis_codes", []):
            segments.append(f"HI*ABK:{dx}")
        for idx, line in enumerate(claim.get("service_lines", []), start=1):
            code = line.get("cpt_hcpcs_code") or line.get("cpt_code") or line.get("procedure_code") or "UNKNOWN"
            charge = _amount(line.get("billed_amount", line.get("amount", 0)))
            units = line.get("units", 1)
            segments.append(f"LX*{idx}")
            segments.append(f"SV1*HC:{code}*{charge}*UN*{units}***1")
        segments.extend(["SE*{count}*0001", "GE*1*1", "IEA*1*000000001"])
        segments[-3] = segments[-3].format(count=len(segments))
        return SEG.join(segments) + SEG

    def read(self, payload: str) -> dict[str, Any]:
        claim: dict[str, Any] = {"diagnosis_codes": [], "service_lines": [], "lob": "medical_professional", "jurisdiction": "US"}
        current_line: dict[str, Any] | None = None
        for segment in [s for s in payload.strip().split(SEG) if s]:
            parts = segment.split(ELM)
            if parts[0] == "CLM":
                claim["claim_id"] = parts[1]
                claim["total_billed"] = {"amount": parts[2], "currency": "USD"}
            elif parts[0] == "HI":
                for comp in parts[1:]:
                    if ":" in comp:
                        claim["diagnosis_codes"].append(comp.split(":", 1)[1])
            elif parts[0] == "LX":
                current_line = {"line_number": int(parts[1])}
                claim["service_lines"].append(current_line)
            elif parts[0] == "SV1":
                if current_line is None:
                    current_line = {"line_number": len(claim["service_lines"]) + 1}
                    claim["service_lines"].append(current_line)
                code = parts[1].split(":", 1)[1] if ":" in parts[1] else parts[1]
                current_line.update({"cpt_hcpcs_code": code, "billed_amount": {"amount": parts[2], "currency": "USD"}, "units": parts[4]})
        return claim


class X12835Adapter:
    """Read/write a compact ANSI X12 835 remittance representation."""

    def write(self, remittance: dict[str, Any]) -> str:
        payment_id = remittance.get("payment_id", "PMT-UNKNOWN")
        claim_id = remittance.get("claim_id", "UNKNOWN")
        paid = _amount(remittance.get("paid_amount", 0))
        return SEG.join(["ST*835*0001", f"BPR*C*{paid}*C*ACH", f"TRN*1*{payment_id}", f"CLP*{claim_id}*1*{paid}*{paid}**12", "SE*5*0001"]) + SEG

    def read(self, payload: str) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for segment in [s for s in payload.strip().split(SEG) if s]:
            parts = segment.split(ELM)
            if parts[0] == "TRN":
                out["payment_id"] = parts[2]
            elif parts[0] == "CLP":
                out["claim_id"] = parts[1]
                out["paid_amount"] = {"amount": parts[3], "currency": "USD"}
        return out
