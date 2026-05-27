from __future__ import annotations
from decimal import Decimal
from domain.coverage.calculator import BaseCoverageStrategy
from domain.rules.utils import amount, get_value

class MedicalCoverageStrategy(BaseCoverageStrategy):
    lob = 'medical'
    default_allowed_ratio = Decimal('0.85')
