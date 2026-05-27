"""Pre-built what-if scenarios for governed rule simulation."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Scenario:
    name: str
    description: str
    transform: Callable[[dict[str, Any]], dict[str, Any]]

    def apply(self, claim: dict[str, Any]) -> dict[str, Any]:
        updated = dict(claim)
        return self.transform(updated)


class ScenarioLibrary:
    def __init__(self) -> None:
        self._scenarios = {
            "mortgage_tds_42": Scenario("mortgage_tds_42", "What if OSFI mortgage TDS limit dropped to 42%?", lambda c: {**c, "tds_limit": 0.42}),
            "increase_deductible_500": Scenario("increase_deductible_500", "What if deductible increased by 500?", lambda c: {**c, "deductible_delta": 500}),
            "stricter_gdpr_minimization": Scenario("stricter_gdpr_minimization", "What if sensitive field minimization becomes strict?", lambda c: {**c, "strict_minimization": True}),
        }

    def get(self, name: str) -> Scenario:
        return self._scenarios[name]

    def list(self) -> tuple[Scenario, ...]:
        return tuple(self._scenarios.values())
