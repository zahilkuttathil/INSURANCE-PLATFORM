"""In-memory counters and duration histograms for deterministic rule evaluation."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from time import perf_counter
from typing import Callable, TypeVar

T = TypeVar("T")


@dataclass
class RuleMetrics:
    """Small dependency-free metric store compatible with test and API snapshots."""

    evaluations_total: dict[tuple[str, str], int] = field(default_factory=lambda: defaultdict(int))
    evaluation_duration_seconds: dict[str, list[float]] = field(default_factory=lambda: defaultdict(list))

    def observe(self, rule_id: str, outcome: str, duration: float) -> None:
        self.evaluations_total[(rule_id, outcome)] += 1
        self.evaluation_duration_seconds[rule_id].append(duration)

    def time_rule(self, rule_id: str, callback: Callable[[], T]) -> T:
        start = perf_counter()
        try:
            return callback()
        finally:
            duration = perf_counter() - start
            if rule_id not in self.evaluation_duration_seconds:
                self.evaluation_duration_seconds[rule_id] = []
            self.evaluation_duration_seconds[rule_id].append(duration)

    def snapshot(self) -> dict:
        durations = {}
        for rule_id, values in self.evaluation_duration_seconds.items():
            count = len(values)
            durations[rule_id] = {
                "count": count,
                "sum": sum(values),
                "min": min(values) if values else 0.0,
                "max": max(values) if values else 0.0,
                "avg": (sum(values) / count) if count else 0.0,
            }
        return {
            "evaluations_total": [
                {"rule_id": rule_id, "outcome": outcome, "count": count}
                for (rule_id, outcome), count in sorted(self.evaluations_total.items())
            ],
            "evaluation_duration_seconds": durations,
        }
