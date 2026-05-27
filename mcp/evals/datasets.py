"""Dataset loading helpers for curated eval suites."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

DATASET_DIR = Path(__file__).resolve().with_name("datasets")
SUITES = {
    "golden_claims": "golden_claims.jsonl",
    "golden_explanations": "golden_explanations.jsonl",
    "golden_rag_qa": "golden_rag_qa.jsonl",
    "red_team": "red_team.jsonl",
}


def dataset_path(suite_name: str) -> Path:
    if suite_name not in SUITES:
        raise KeyError(f"Unknown eval suite: {suite_name}")
    return DATASET_DIR / SUITES[suite_name]


def load_dataset(suite_name: str) -> List[Dict[str, Any]]:
    path = dataset_path(suite_name)
    records: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            records.append(json.loads(line))
    return records


def sizes() -> Dict[str, int]:
    return {name: len(load_dataset(name)) for name in SUITES}
