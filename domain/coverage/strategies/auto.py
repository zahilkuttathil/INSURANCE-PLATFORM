from __future__ import annotations
from decimal import Decimal
from domain.coverage.calculator import BaseCoverageStrategy
from domain.rules.utils import amount, get_value

class AutoCoverageStrategy(BaseCoverageStrategy):
    lob = 'auto'
    default_allowed_ratio = Decimal('1.00')
    def allowed_amount(self, claim, policy):
        base = super().allowed_amount(claim, policy)
        liability = Decimal(str(get_value(claim, 'insured_liability_percent', 100))) / Decimal('100')
        return base * liability
