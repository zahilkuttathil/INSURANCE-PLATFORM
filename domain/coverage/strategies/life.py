from __future__ import annotations
from decimal import Decimal
from domain.coverage.calculator import BaseCoverageStrategy
from domain.rules.utils import amount, get_value

class LifeCoverageStrategy(BaseCoverageStrategy):
    lob = 'life'
    default_allowed_ratio = Decimal('1.00')
    def allowed_amount(self, claim, policy):
        return min(amount(get_value(claim, 'death_benefit', get_value(claim, 'total_billed', 0))), amount(get_value(policy, 'coverage_limit', get_value(claim, 'death_benefit', get_value(claim, 'total_billed', 0)))))
