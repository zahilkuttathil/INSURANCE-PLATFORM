"""Plan quotas and feature flags."""
from __future__ import annotations

PLAN_QUOTAS = {
    "Trial": {"requests_per_day": 1_000, "bulk": False, "rag": False},
    "Starter": {"requests_per_day": 10_000, "bulk": True, "rag": False},
    "Pro": {"requests_per_day": 100_000, "bulk": True, "rag": True},
    "Enterprise": {"requests_per_day": 1_000_000, "bulk": True, "rag": True, "custom_limits": True},
}


def quota_for_plan(plan: str) -> dict:
    return PLAN_QUOTAS.get(plan, PLAN_QUOTAS["Trial"])
