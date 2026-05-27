"""Rolling retrieval quality monitor with drift alerts."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from statistics import mean
from typing import Deque, Dict, List


@dataclass
class RetrievalMetric:
    citation_precision: float
    average_doc_score: float


class RetrievalQualityMonitor:
    def __init__(self, window_size: int = 100, min_precision: float = 0.75, min_score: float = 0.35) -> None:
        self.window: Deque[RetrievalMetric] = deque(maxlen=window_size)
        self.min_precision = min_precision
        self.min_score = min_score

    def record(self, citation_precision: float, average_doc_score: float) -> Dict[str, float | bool | List[str]]:
        self.window.append(RetrievalMetric(citation_precision, average_doc_score))
        return self.summary()

    def summary(self) -> Dict[str, float | bool | List[str]]:
        if not self.window:
            return {"count": 0, "citation_precision": 0.0, "average_doc_score": 0.0, "drift": False, "alerts": []}
        precision = mean(item.citation_precision for item in self.window)
        score = mean(item.average_doc_score for item in self.window)
        alerts: List[str] = []
        if precision < self.min_precision:
            alerts.append("citation_precision_drift")
        if score < self.min_score:
            alerts.append("doc_score_drift")
        return {"count": len(self.window), "citation_precision": round(precision, 4), "average_doc_score": round(score, 4), "drift": bool(alerts), "alerts": alerts}
