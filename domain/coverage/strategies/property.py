from __future__ import annotations
from decimal import Decimal
from domain.coverage.calculator import BaseCoverageStrategy
from domain.rules.utils import amount, get_value

class PropertyCoverageStrategy(BaseCoverageStrategy):
    lob = 'property'
    default_allowed_ratio = Decimal('1.00')
    def allowed_amount(self, claim, policy):
        replacement = amount(get_value(claim, 'replacement_cost', get_value(claim, 'total_billed', 0)))
        depreciation = amount(get_value(claim, 'depreciation', 0))
        settlement = str(get_value(policy, 'settlement_type', get_value(claim, 'settlement_type', 'ACV'))).upper()
        value = replacement if settlement == 'RCV' else max(Decimal('0'), replacement - depreciation)
        return min(value, amount(get_value(policy, 'coverage_limit', value)) or value)
