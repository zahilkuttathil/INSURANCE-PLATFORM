"""Build human-readable explanations for deterministic rule outcomes."""
from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from typing import Any

from domain.rules import RuleResult

from .templates import EXPLANATION_TEMPLATES


@dataclass
class Explanation:
    summary: str
    details: str
    recommendations: list[str] = field(default_factory=list)
    citations: list[str] = field(default_factory=list)


class _SafeDict(dict):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


class ExplanationBuilder:
    """Render Explanation objects from rule results and optional claim context."""

    @staticmethod
    def _pct(value: Any) -> str:
        try:
            return str((Decimal(str(value)) * Decimal("100")).quantize(Decimal("0.01")))
        except (InvalidOperation, TypeError, ValueError):
            return "n/a"

    def build(self, rule_result: RuleResult, context: Any | None = None) -> Explanation:
        metadata = dict(rule_result.metadata or {})
        template_id = metadata.get("explanation_template_id") or metadata.get("template_id") or self._infer_template(rule_result.rule_id)
        template = EXPLANATION_TEMPLATES.get(template_id, EXPLANATION_TEMPLATES["generic"])
        values = _SafeDict(
            rule_id=rule_result.rule_id,
            category=rule_result.category.value,
            decision=rule_result.decision.value.replace("_", " "),
            reason=rule_result.reason,
            gds_pct=self._pct(metadata.get("gds")),
            tds_pct=self._pct(metadata.get("tds")),
            ltv_pct=self._pct(metadata.get("ltv")),
            tds_limit_pct=self._pct(metadata.get("tds_limit", "0.44")),
            damage_ratio_pct=self._pct(metadata.get("damage_ratio")),
        )
        values.update(metadata)
        return Explanation(
            summary=template["summary"].format_map(values),
            details=template["details"].format_map(values),
            recommendations=list(template.get("recommendations", [])),
            citations=list(template.get("citations", [])),
        )

    def _infer_template(self, rule_id: str) -> str:
        return {
            "OSFI-B20-001": "osfi_b20",
            "MED-COV-001": "in_network",
            "MED-PA-001": "prior_auth",
            "MED-EXP-001": "experimental",
            "COMP-HIPAA-001": "hipaa_minimum",
            "MED-NCCI-001": "ncci",
            "AUTO-TL-001": "auto_total_loss",
        }.get(rule_id, "generic")
