from __future__ import annotations
from decimal import Decimal
from domain.coverage.calculator import BaseCoverageStrategy
from domain.rules.utils import amount, get_value

class DentalCoverageStrategy(BaseCoverageStrategy):
    lob = 'dental'
    default_allowed_ratio = Decimal('0.80')
