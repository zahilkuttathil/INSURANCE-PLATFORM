"""Age-appropriate preventive service rule."""
from __future__ import annotations

from datetime import date
from typing import Any

from ..base import Decision, Rule, RuleCategory, RuleResult
from ..utils import code, get_value, lines

_COLONOSCOPY = {"45378", "45380", "45385"}
_SYMPTOMATIC_DX = {"K92.1", "R19.5", "D50.9"}


def _age_on(dob: Any, when: Any) -> int | None:
    if isinstance(dob, str):
        dob = date.fromisoformat(dob[:10])
    if isinstance(when, str):
        when = date.fromisoformat(when[:10])
    if not isinstance(dob, date) or not isinstance(when, date):
        return None
    return when.year - dob.year - ((when.month, when.day) < (dob.month, dob.day))


class AgeAppropriatenessRule(Rule):
    """Deny age-inappropriate screening unless symptoms/diagnoses support it.

    Source: USPSTF colorectal cancer screening recommendation begins routine screening
    at age 45; diagnostic colonoscopy may be covered for symptomatic patients.
    """

    rule_id = "MED-AGE-001"
    category = RuleCategory.MEDICAL_NECESSITY
    priority = 22

    def applies_to(self, claim: Any) -> bool:
        return any(code(line) in _COLONOSCOPY for line in lines(claim))

    def evaluate(self, claim: Any) -> RuleResult:
        member = get_value(claim, "member", {})
        first_line = lines(claim)[0] if lines(claim) else {}
        age = _age_on(get_value(member, "date_of_birth"), get_value(first_line, "service_date"))
        diagnoses = set(get_value(claim, "diagnosis_codes", []) or [])
        if age is not None and age < 45 and not diagnoses.intersection(_SYMPTOMATIC_DX):
            return RuleResult(Decision.DENY, f"Screening colonoscopy not age-appropriate at age {age} without symptoms", self.rule_id, self.category, metadata={"age": age})
        return RuleResult(Decision.ALLOW, "Age/symptom criteria support service", self.rule_id, self.category, metadata={"age": age})
