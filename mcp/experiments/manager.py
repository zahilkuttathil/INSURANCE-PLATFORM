"""Sticky A/B experiment bucketing."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

CONFIG = Path(__file__).resolve().with_name("experiments.yaml")


@dataclass(frozen=True)
class Variant:
    name: str
    model: str
    prompt_suffix: str = ""
    config: Dict[str, Any] | None = None


class ExperimentManager:
    def __init__(self, config_path: Path | None = None) -> None:
        self.config_path = config_path or CONFIG
        self.config = self._load()

    def variant(self, experiment_name: str, agent_id: str) -> Variant:
        exp = self.config.get(experiment_name, {})
        variants = exp.get("variants") or {"A": {"weight": 100, "model": "mock"}}
        names = list(variants)
        total = sum(int(variants[n].get("weight", 1)) for n in names) or len(names)
        bucket = int(hashlib.sha256(f"{experiment_name}:{agent_id}".encode()).hexdigest()[:8], 16) % total
        cursor = 0
        chosen = names[0]
        for name in names:
            cursor += int(variants[name].get("weight", 1))
            if bucket < cursor:
                chosen = name
                break
        cfg = dict(variants[chosen])
        return Variant(name=chosen, model=str(cfg.get("model", "mock")), prompt_suffix=str(cfg.get("prompt_suffix", "")), config=cfg)

    def _load(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            return {}
        try:
            import yaml  # type: ignore
            return yaml.safe_load(self.config_path.read_text(encoding="utf-8")) or {}
        except Exception:
            # Minimal parser for the checked-in simple config.
            data: Dict[str, Any] = {"claim_analysis_model": {"enabled": True, "variants": {}}}
            current_variant = None
            for raw in self.config_path.read_text(encoding="utf-8").splitlines():
                line = raw.rstrip()
                stripped = line.strip()
                if stripped in {"A:", "B:"}:
                    current_variant = stripped[:-1]
                    data["claim_analysis_model"]["variants"][current_variant] = {}
                elif current_variant and ":" in stripped:
                    k, v = stripped.split(":", 1)
                    data["claim_analysis_model"]["variants"][current_variant][k] = v.strip().strip('"')
            return data
