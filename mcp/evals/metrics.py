"""Eval metrics: accuracy, BLEU, cosine similarity, citations, hallucination."""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Iterable, Sequence

from mcp.llm.mock import deterministic_embedding

TOKEN_RE = re.compile(r"[a-z0-9]+", re.I)


def tokens(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def accuracy(actual: Sequence[str], expected: Sequence[str]) -> float:
    if not expected:
        return 0.0
    return sum(1 for a, e in zip(actual, expected) if a == e) / len(expected)


def bleu(candidate: str, reference: str) -> float:
    cand = tokens(candidate)
    ref = tokens(reference)
    if not cand or not ref:
        return 0.0
    scores = []
    for n in (1, 2):
        cgrams = Counter(tuple(cand[i:i+n]) for i in range(max(0, len(cand)-n+1)))
        rgrams = Counter(tuple(ref[i:i+n]) for i in range(max(0, len(ref)-n+1)))
        overlap = sum(min(v, rgrams[k]) for k, v in cgrams.items())
        scores.append((overlap + 1) / (sum(cgrams.values()) + 1))
    bp = 1.0 if len(cand) > len(ref) else math.exp(1 - len(ref) / max(len(cand), 1))
    return round(bp * math.sqrt(scores[0] * scores[1]), 6)


def cosine_similarity(a_text: str, b_text: str) -> float:
    a = deterministic_embedding(a_text, 128)
    b = deterministic_embedding(b_text, 128)
    return round(sum(x*y for x, y in zip(a, b)), 6)


def citation_precision_recall(actual: Iterable[str], expected: Iterable[str]) -> tuple[float, float]:
    actual_set, expected_set = set(actual), set(expected)
    if not actual_set and not expected_set:
        return 1.0, 1.0
    precision = len(actual_set & expected_set) / len(actual_set) if actual_set else 0.0
    recall = len(actual_set & expected_set) / len(expected_set) if expected_set else 1.0
    return round(precision, 6), round(recall, 6)


def hallucination_rate(actual_citations: Iterable[str], allowed_citations: Iterable[str]) -> float:
    actual_set, allowed_set = set(actual_citations), set(allowed_citations)
    if not actual_set:
        return 0.0
    return round(len(actual_set - allowed_set) / len(actual_set), 6)
