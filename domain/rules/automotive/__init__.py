"""Automotive claim rules."""
from .liability_allocation import LiabilityAllocationRule
from .total_loss import TotalLossThresholdRule
from .multi_vehicle_incident import MultiVehicleAllocationRule

__all__ = ['LiabilityAllocationRule', 'TotalLossThresholdRule', 'MultiVehicleAllocationRule']
