"""Vision Benefit claim (routine optical / hardware).

Covers refractive exams, frames, lenses, contact lenses with plan
allowance limits.
"""
from __future__ import annotations

from enum import Enum
from typing import List, Optional

from pydantic import Field

from .common import ClaimBase, ClaimType, LineItemBase, Money, Provider


class OpticalItemType(str, Enum):
    FRAMES = "frames"
    LENSES = "lenses"
    CONTACT_LENSES = "contact_lenses"
    EXAM = "exam"


class VisionBenefitLine(LineItemBase):
    item_type: OpticalItemType
    description: str
    allowance: Optional[Money] = Field(
        default=None, description="Plan allowance for this item; rules compare billed_amount to this"
    )


class VisionBenefitClaim(ClaimBase):
    claim_type: ClaimType = ClaimType.VISION_BENEFIT
    rendering_provider: Provider
    service_lines: List[VisionBenefitLine] = Field(..., min_length=1)
