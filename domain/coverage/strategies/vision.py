from __future__ import annotations
from decimal import Decimal
from domain.coverage.calculator import BaseCoverageStrategy
from domain.rules.utils import amount, get_value

class VisionCoverageStrategy(BaseCoverageStrategy):
    lob = 'vision'
    default_allowed_ratio = Decimal('0.70')
    def allowed_amount(self, claim, policy):
        return min(super().allowed_amount(claim, policy), amount(get_value(policy, 'allowance', get_value(claim, 'total_billed', 0))))
