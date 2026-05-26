"""Life & Health Underwriting - APS (Attending Physician Statement) schema.

Captures impairments, family history, and underwriting requirements as
surfaced by the L&H Underwriting persona.
"""
from __future__ import annotations

from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from .common import Person


class Severity(str, Enum):
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    UNKNOWN = "unknown"


class Impairment(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    code_icd10: Optional[str] = None
    description: str
    severity: Severity = Severity.UNKNOWN
    diagnosis_date: Optional[date] = None
    controlled: Optional[bool] = None


class FamilyHistoryItem(BaseModel):
    relation: str = Field(..., description="e.g. mother, father, sibling")
    condition: str
    age_at_diagnosis: Optional[int] = Field(default=None, ge=0, le=120)
    deceased: bool = False


class UnderwritingRequirement(BaseModel):
    name: str = Field(..., description="e.g. APS, paramedical, blood profile")
    status: str = Field(default="pending", description="pending | ordered | received | waived")
    ordered_date: Optional[date] = None
    received_date: Optional[date] = None


class APSAnalysis(BaseModel):
    """Underwriter-facing summary derived from an APS document."""

    model_config = ConfigDict(extra="forbid")

    applicant: Person
    application_id: str
    impairments: List[Impairment] = Field(default_factory=list)
    family_history: List[FamilyHistoryItem] = Field(default_factory=list)
    requirements: List[UnderwritingRequirement] = Field(default_factory=list)
    smoker: bool = False
    summary_notes: Optional[str] = None
