"""Automotive claim rules."""
from .total_loss import TotalLossThresholdRule
from .liability_allocation import LiabilityAllocationRule

__all__ = ["TotalLossThresholdRule", "LiabilityAllocationRule"]
