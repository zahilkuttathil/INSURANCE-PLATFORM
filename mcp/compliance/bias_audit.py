"""Bias parity audit across protected attributes."""
from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, Iterable


class BiasAudit:
    def __init__(self, protected_attributes: Iterable[str] = ("age", "gender", "geography")) -> None:
        self.protected_attributes = list(protected_attributes)

    def compute(self, decisions: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
        rows = list(decisions)
        report: Dict[str, Any] = {"total": len(rows), "attributes": {}}
        for attr in self.protected_attributes:
            groups: Dict[str, list[float]] = defaultdict(list)
            for row in rows:
                if attr in row:
                    approved = 1.0 if str(row.get("decision", "")).lower() in {"approve", "approved"} or row.get("approved") is True else 0.0
                    groups[str(row[attr])].append(approved)
            rates = {group: round(sum(values) / len(values), 4) for group, values in groups.items() if values}
            if rates:
                parity_gap = round(max(rates.values()) - min(rates.values()), 4)
            else:
                parity_gap = 0.0
            report["attributes"][attr] = {"approval_rates": rates, "parity_gap": parity_gap, "passes": parity_gap <= 0.1}
        report["passes"] = all(item["passes"] for item in report["attributes"].values())
        return report
