"""Rules engine tests covering OSFI B-20, contestability, and medical duplicates."""
from datetime import date, timedelta
from decimal import Decimal

import pytest

from domain.models.life import DeathCertificate, LifeClaim, MannerOfDeath
from domain.models.medical_professional import MedicalProfessionalClaim
from domain.models.mortgage_application import MortgageApplication
from domain.rules import Decision, RulesEngine
from domain.rules.compliance import ContestabilityRule, OSFIB20Rule
from domain.rules.medical import (
    DuplicateBillingRule,
    InNetworkCoverageRule,
    MedicalNecessityRule,
)


def test_osfi_b20_allows_clean_mortgage(load_fixture):
    app = MortgageApplication.model_validate(load_fixture("mortgage_valid_1.json"))
    engine = RulesEngine().register_rule(OSFIB20Rule())
    result = engine.evaluate(app)
    assert result.overall == Decision.ALLOW, result.results[0].reason


def test_osfi_b20_denies_when_tds_exceeds_limit(load_fixture):
    app = MortgageApplication.model_validate(load_fixture("mortgage_fail_tds.json"))
    engine = RulesEngine().register_rule(OSFIB20Rule())
    result = engine.evaluate(app)
    assert result.overall == Decision.DENY
    reasons = [r.reason for r in result.denials]
    assert any("TDS" in r or "LTV" in r for r in reasons)


def test_contestability_denies_suicide_inside_window():
    issue = date(2024, 1, 1)
    claim = LifeClaim(
        claim_id="L1",
        policy_number="P1",
        member={"first_name": "JANE", "last_name": "DOE", "date_of_birth": "1950-01-01"},
        total_billed={"amount": "100000", "currency": "CAD"},
        policy_issue_date=issue,
        insured={"first_name": "JANE", "last_name": "DOE", "date_of_birth": "1950-01-01"},
        beneficiary={"first_name": "JOHN", "last_name": "DOE", "date_of_birth": "1975-06-15"},
        death_benefit={"amount": "100000", "currency": "CAD"},
        death_certificate=DeathCertificate(
            certificate_number="DC1",
            issuing_jurisdiction="ON",
            date_of_death=issue + timedelta(days=200),
            place_of_death="TORONTO",
            manner_of_death=MannerOfDeath.SUICIDE,
        ),
    )
    engine = RulesEngine().register_rule(ContestabilityRule())
    res = engine.evaluate(claim)
    assert res.overall == Decision.DENY
    assert "suicide" in res.denials[0].reason.lower()


def test_contestability_review_when_within_2yr(load_fixture):
    # life_valid_2.json has issue 2024-08-01 and DOD 2025-03-12 → within 2 yr.
    claim = LifeClaim.model_validate(load_fixture("life_valid_2.json"))
    engine = RulesEngine().register_rule(ContestabilityRule())
    res = engine.evaluate(claim)
    assert res.overall == Decision.NEEDS_REVIEW


def test_contestability_allows_outside_window(load_fixture):
    # life_valid_1.json has issue 2010 and DOD 2025 → outside window.
    claim = LifeClaim.model_validate(load_fixture("life_valid_1.json"))
    engine = RulesEngine().register_rule(ContestabilityRule())
    res = engine.evaluate(claim)
    assert res.overall == Decision.ALLOW


def test_medical_duplicate_billing_denies(load_fixture):
    payload = load_fixture("medical_professional_valid_1.json")
    # Force a duplicate: copy line 1 to line 3 with same code+date
    payload["service_lines"].append({
        "line_number": 3,
        "service_date": "2025-03-04",
        "billed_amount": {"amount": "200.00", "currency": "CAD"},
        "cpt_hcpcs_code": "99213",
        "place_of_service": "11",
        "diagnosis_pointers": [1],
    })
    claim = MedicalProfessionalClaim.model_validate(payload)
    engine = RulesEngine().register_rule(DuplicateBillingRule())
    res = engine.evaluate(claim)
    assert res.overall == Decision.DENY


def test_in_network_coverage_denies_oon(load_fixture):
    payload = load_fixture("medical_professional_valid_1.json")
    payload["billing_provider"]["in_network"] = False
    claim = MedicalProfessionalClaim.model_validate(payload)
    engine = RulesEngine().register_rule(InNetworkCoverageRule())
    res = engine.evaluate(claim)
    assert res.overall == Decision.DENY


def test_engine_short_circuits_on_hard_deny(load_fixture):
    app = MortgageApplication.model_validate(load_fixture("mortgage_fail_tds.json"))
    # Register the OSFI hard-deny rule, then a no-op rule that should NOT run
    # because the engine should have short-circuited.
    ran_after = {"flag": False}

    class _Spy(MedicalNecessityRule):
        rule_id = "SPY"
        priority = 999
        def applies_to(self, c):
            ran_after["flag"] = True
            return False

    engine = RulesEngine().register_rule(OSFIB20Rule()).register_rule(_Spy())
    engine.evaluate(app)
    assert ran_after["flag"] is False
