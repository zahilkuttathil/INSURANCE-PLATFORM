"""Routers package."""

from api.routes import (
    claims,
    health,
    payments,
    policies,
    reference_data,
    underwriting,
)

__all__ = ["claims", "health", "payments", "policies", "reference_data", "underwriting"]
