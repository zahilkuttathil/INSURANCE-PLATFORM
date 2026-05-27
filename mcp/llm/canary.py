"""Canary rollout controls gated by evaluation scores."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class CanaryState:
    model_key: str
    percentage: int = 0
    stage_index: int = -1
    status: str = "created"


class CanaryRollout:
    stages: List[int] = [5, 25, 50, 100]

    def __init__(self, model_key: str, min_eval_score: float = 0.9) -> None:
        self.state = CanaryState(model_key=model_key)
        self.min_eval_score = min_eval_score
        self.history: list[Dict[str, float | int | str]] = []

    def advance(self, eval_score: float) -> CanaryState:
        if eval_score < self.min_eval_score:
            self.state.status = "blocked"
            self.history.append({"eval_score": eval_score, "status": "blocked", "percentage": self.state.percentage})
            return self.state
        self.state.stage_index += 1
        self.state.stage_index = min(self.state.stage_index, len(self.stages) - 1)
        self.state.percentage = self.stages[self.state.stage_index]
        self.state.status = "complete" if self.state.percentage == 100 else "running"
        self.history.append({"eval_score": eval_score, "status": self.state.status, "percentage": self.state.percentage})
        return self.state

    def route_to_canary(self, user_id: str) -> bool:
        bucket = sum(ord(ch) for ch in user_id) % 100
        return bucket < self.state.percentage
