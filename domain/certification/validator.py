"""Certification validator producing signed HMAC attestations."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import hmac
import json
import os
from typing import Any

from domain.compliance.mapper import map_rule
from domain.rules import Decision, RuleExecutionResult, RuleResult

from .packs import CertificationPack, pack_for_claim


@dataclass(frozen=True)
class CertResult:
    pack: CertificationPack
    claim_id: str
    passed: bool
    findings: tuple[str, ...]
    certificate: dict[str, Any]
    signature: str


class CertificationValidator:
    """Evaluate the selected pack and sign a deterministic certificate payload."""

    def __init__(self, secret: bytes | str | None = None) -> None:
        raw = secret if secret is not None else os.getenv("DOMAIN_CERT_HMAC_SECRET", "domain-v2-launch-certification")
        self.secret = raw.encode("utf-8") if isinstance(raw, str) else raw

    def certify(self, claim: Any, execution: RuleExecutionResult | None = None) -> CertResult:
        pack = pack_for_claim(claim)
        claim_id = str(self._value(claim, "claim_id", "application_id", default="UNKNOWN"))
        results = tuple(execution.results if execution else self._coerce_results(self._value(claim, "rule_results", default=[])))
        rule_ids = {r.rule_id for r in results}
        denied = [r for r in results if r.decision == Decision.DENY]
        missing_rules = [] if not results else [r for r in pack.applicable_rules if r not in rule_ids]
        frameworks = {m.framework.value for r in results for m in map_rule(r.rule_id)}
        framework_gaps = [f for f in pack.mandatory_frameworks if f in {"HIPAA", "GDPR", "OSFI_B20", "OSFI_E21"} and f not in frameworks]
        findings = []
        findings.extend(f"missing_rule:{r}" for r in missing_rules)
        findings.extend(f"missing_framework:{f}" for f in framework_gaps)
        findings.extend(f"denied:{r.rule_id}" for r in denied)
        passed = not denied and not findings
        issued_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        certificate = {
            "certificate_version": "2.0",
            "pack_id": pack.pack_id.value,
            "claim_id": claim_id,
            "passed": passed,
            "mandatory_frameworks": list(pack.mandatory_frameworks),
            "applicable_rules": list(pack.applicable_rules),
            "required_validators": list(pack.required_validators),
            "findings": findings,
            "attestation": pack.attest(claim_id, "pass" if passed else "exception"),
            "issued_at": issued_at,
            "claim_hash": self._hash_claim(claim),
        }
        signature = self.sign(certificate)
        certificate["signature_algorithm"] = "HMAC-SHA256"
        certificate["signature"] = signature
        return CertResult(pack, claim_id, passed, tuple(findings), certificate, signature)

    def sign(self, certificate: dict[str, Any]) -> str:
        unsigned = {k: v for k, v in certificate.items() if k not in {"signature", "signature_algorithm"}}
        payload = json.dumps(unsigned, sort_keys=True, default=str, separators=(",", ":"))
        return hmac.new(self.secret, payload.encode("utf-8"), hashlib.sha256).hexdigest()

    def verify_signature(self, certificate: dict[str, Any]) -> bool:
        signature = str(certificate.get("signature", ""))
        return hmac.compare_digest(signature, self.sign(certificate))

    def _hash_claim(self, claim: Any) -> str:
        if hasattr(claim, "model_dump"):
            claim = claim.model_dump(mode="json")
        payload = json.dumps(claim, sort_keys=True, default=str, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def _coerce_results(self, rows: Any) -> list[RuleResult]:
        out = []
        for row in rows or []:
            if isinstance(row, RuleResult):
                out.append(row)
            elif isinstance(row, dict):
                out.append(RuleResult(Decision(row.get("decision", "allow")), row.get("reason", ""), row.get("rule_id", "UNKNOWN"), row.get("category", "compliance")))
        return out

    def _value(self, obj: Any, *names: str, default: Any = None) -> Any:
        for name in names:
            if isinstance(obj, dict) and name in obj:
                return obj[name]
            if hasattr(obj, name):
                return getattr(obj, name)
        return default
