"""Run candidate models in shadow mode and compare outputs."""
from __future__ import annotations

from difflib import SequenceMatcher
from typing import Any, Awaitable, Callable, Dict

ModelCallable = Callable[[str], Awaitable[str]]


class ShadowModeRunner:
    def __init__(self, production: ModelCallable, shadow: ModelCallable, divergence_threshold: float = 0.25) -> None:
        self.production = production
        self.shadow = shadow
        self.divergence_threshold = divergence_threshold
        self.logs: list[Dict[str, Any]] = []

    async def run(self, prompt: str) -> Dict[str, Any]:
        prod = await self.production(prompt)
        candidate = await self.shadow(prompt)
        similarity = SequenceMatcher(None, prod, candidate).ratio()
        divergence = round(1.0 - similarity, 4)
        record = {"prompt": prompt, "production_output": prod, "shadow_output": candidate, "similarity": round(similarity, 4), "divergence": divergence, "flagged": divergence >= self.divergence_threshold}
        self.logs.append(record)
        return record
