from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Any
from domain.rules.base import Decision, Rule, RuleCategory, RuleResult
from domain.rules.utils import amount, code, get_value, lines


class GenderAppropriatenessRule(Rule):
    """Review sex-specific services only when clinical context does not support them.

    Sources: AMA CPT professional guidance, CMS claims editing principles, and HHS nondiscrimination guidance.
    """
    rule_id = "MED-GENDER-001"
    category = RuleCategory.MEDICAL_NECESSITY
    priority = 25
    FEMALE_SERVICES = {"59400", "59510", "58150"}
    MALE_SERVICES = {"55840", "55700"}

    def evaluate(self, claim: Any) -> RuleResult:
        sex = str(get_value(get_value(claim, 'member', {}), 'sex', get_value(claim, 'sex', 'X'))).upper()
        if '.' in sex:
            sex = sex.rsplit('.', 1)[-1]
        clinical_override = bool(get_value(claim, 'clinical_gender_override', False))
        claim_codes = {str(code(line) or '').upper() for line in lines(claim)}
        if not clinical_override and ((sex == 'M' and claim_codes & self.FEMALE_SERVICES) or (sex == 'F' and claim_codes & self.MALE_SERVICES)):
            return RuleResult(Decision.NEEDS_REVIEW, "Gender-specific service requires clinical appropriateness review", self.rule_id, self.category)
        return RuleResult(Decision.ALLOW, "Gender-specific service is appropriate or supported", self.rule_id, self.category)
