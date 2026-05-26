"""Life insurance claim (death benefit).

Reference: Canadian Life and Health Insurance Association (CLHIA) claim
standards; statutory two-year contestability window typical in Canadian
and U.S. individual life policies.
"""
from __future__ import annotations

from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from .common import ClaimBase, ClaimType, Money, Person


class MannerOfDeath(str, Enum):
    NATURAL = "natural"
    ACCIDENT = "accident"
    SUICIDE = "suicide"
    HOMICIDE = "homicide"
    PENDING = "pending"
    UNDETERMINED = "undetermined"


class DeathCertificate(BaseModel):
    certificate_number: str
    issuing_jurisdiction: str
    date_of_death: date
    place_of_death: str
    manner_of_death: MannerOfDeath
    cause_of_death_icd10: Optional[str] = None
    certifying_physician_name: Optional[str] = None


class LifeClaim(ClaimBase):
    claim_type: ClaimType = ClaimType.LIFE
    policy_issue_date: date = Field(..., description="Used by 2-year contestability rule")
    insured: Person
    beneficiary: Person
    death_benefit: Money
    death_certificate: DeathCertificate
