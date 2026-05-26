"""Vision Medical claim (medically necessary eye care).

Distinct from vision benefit (refraction/optical). Examples: diabetic
retinopathy screening, glaucoma management, post-op cataract care.
Billed on CMS-1500 with CPT/ICD-10-CM.
"""
from __future__ import annotations

from datetime import date
from typing import List, Optional

from pydantic import Field

from .common import ClaimBase, ClaimType, LineItemBase, Provider


class VisionMedicalLine(LineItemBase):
    cpt_code: str = Field(..., description="CPT eye-exam code, e.g. 92002-92014")
    icd10_indication: str = Field(..., description="ICD-10-CM driving medical necessity")


class VisionMedicalClaim(ClaimBase):
    claim_type: ClaimType = ClaimType.VISION_MEDICAL
    rendering_provider: Provider
    last_exam_date: Optional[date] = Field(
        default=None, description="Used by exam-frequency rules (e.g. 12-month for diabetics)"
    )
    diagnosis_codes: List[str] = Field(..., min_length=1)
    service_lines: List[VisionMedicalLine] = Field(..., min_length=1)
