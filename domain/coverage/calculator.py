"""Line-of-business aware coverage calculation."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Protocol

from domain.rules.utils import amount, get_value

MONEY = Decimal('0.01')


def q(v: Decimal) -> Decimal:
    return v.quantize(MONEY, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class CoverageResult:
    total_covered: Decimal
    deductible_applied: Decimal
    coinsurance_applied: Decimal
    oop_max_remaining: Decimal
    denied_amount: Decimal
    out_of_pocket: Decimal
    metadata: dict[str, Any]


class CoverageStrategy(Protocol):
    lob: str
    def calculate(self, claim: Any, policy: Any) -> CoverageResult: ...


class BaseCoverageStrategy:
    lob = 'generic'
    default_allowed_ratio = Decimal('1.00')

    def allowed_amount(self, claim: Any, policy: Any) -> Decimal:
        billed = amount(get_value(claim, 'total_billed', get_value(claim, 'amount', 0)))
        limit = amount(get_value(policy, 'coverage_limit', billed)) or billed
        ratio = Decimal(str(get_value(policy, 'allowed_ratio', self.default_allowed_ratio)))
        return min(billed * ratio, limit)

    def calculate(self, claim: Any, policy: Any) -> CoverageResult:
        billed = amount(get_value(claim, 'total_billed', get_value(claim, 'amount', 0)))
        allowed = self.allowed_amount(claim, policy)
        remaining_deductible = amount(get_value(policy, 'deductible_remaining', 0))
        deductible = min(allowed, remaining_deductible)
        after_deductible = allowed - deductible
        coinsurance_rate = Decimal(str(get_value(policy, 'coinsurance_rate', 0)))
        coinsurance = after_deductible * coinsurance_rate
        oop_remaining = amount(get_value(policy, 'oop_max_remaining', Decimal('999999999')))
        oop = min(deductible + coinsurance, oop_remaining)
        covered = max(Decimal('0'), allowed - oop)
        denied = max(Decimal('0'), billed - allowed)
        return CoverageResult(q(covered), q(deductible), q(coinsurance), q(max(Decimal('0'), oop_remaining - oop)), q(denied), q(oop), {'lob': self.lob, 'allowed_amount': str(q(allowed))})


class CoverageCalculator:
    def __init__(self, strategies: dict[str, CoverageStrategy] | None = None) -> None:
        from .strategies.medical import MedicalCoverageStrategy
        from .strategies.dental import DentalCoverageStrategy
        from .strategies.pharmacy import PharmacyCoverageStrategy
        from .strategies.vision import VisionCoverageStrategy
        from .strategies.auto import AutoCoverageStrategy
        from .strategies.property import PropertyCoverageStrategy
        from .strategies.life import LifeCoverageStrategy
        from .strategies.mortgage import MortgageCoverageStrategy
        self.strategies = strategies or {
            'medical': MedicalCoverageStrategy(), 'medical_professional': MedicalCoverageStrategy(), 'medical_institutional': MedicalCoverageStrategy(),
            'dental': DentalCoverageStrategy(), 'pharmacy': PharmacyCoverageStrategy(), 'vision': VisionCoverageStrategy(), 'vision_medical': VisionCoverageStrategy(), 'vision_benefit': VisionCoverageStrategy(),
            'auto': AutoCoverageStrategy(), 'automotive': AutoCoverageStrategy(), 'property': PropertyCoverageStrategy(), 'life': LifeCoverageStrategy(), 'mortgage': MortgageCoverageStrategy(),
        }

    def calculate(self, claim: Any, policy: Any) -> CoverageResult:
        lob = str(get_value(policy, 'lob', get_value(claim, 'claim_type', get_value(claim, 'lob', 'medical')))).lower()
        if '.' in lob:
            lob = lob.rsplit('.', 1)[-1]
        return self.strategies.get(lob, self.strategies['medical']).calculate(claim, policy)
