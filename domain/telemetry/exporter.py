"""Pluggable rule telemetry exporters."""
from __future__ import annotations

import json
import logging
from typing import Protocol


class MetricsExporter(Protocol):
    def export(self, snapshot: dict) -> str: ...


class LogExporter:
    """Emit a JSON snapshot to the configured Python logger."""

    def __init__(self, logger: logging.Logger | None = None) -> None:
        self.logger = logger or logging.getLogger("domain.telemetry")

    def export(self, snapshot: dict) -> str:
        payload = json.dumps(snapshot, sort_keys=True)
        self.logger.info("rule_metrics %s", payload)
        return payload


class PrometheusFormatExporter:
    """Render counters and histogram summaries in Prometheus text exposition format."""

    def export(self, snapshot: dict) -> str:
        lines = [
            "# TYPE rules_engine_evaluations_total counter",
        ]
        for item in snapshot.get("evaluations_total", []):
            lines.append(
                'rules_engine_evaluations_total{rule_id="%s",outcome="%s"} %s'
                % (item["rule_id"], item["outcome"], item["count"])
            )
        lines.append("# TYPE rules_engine_evaluation_duration_seconds summary")
        for rule_id, stats in snapshot.get("evaluation_duration_seconds", {}).items():
            lines.append('rules_engine_evaluation_duration_seconds_count{rule_id="%s"} %s' % (rule_id, stats["count"]))
            lines.append('rules_engine_evaluation_duration_seconds_sum{rule_id="%s"} %.9f' % (rule_id, stats["sum"]))
            lines.append('rules_engine_evaluation_duration_seconds_avg{rule_id="%s"} %.9f' % (rule_id, stats["avg"]))
        return "\n".join(lines) + "\n"
