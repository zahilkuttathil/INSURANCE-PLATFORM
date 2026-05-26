from decimal import Decimal
from pathlib import Path
import json

import pytest

from domain.audit import DecisionChain
from domain.reference import ReferenceCatalog
from domain.rules import Decision, RulesEngine
from domain.rules.automotive import LiabilityAllocationRule, TotalLossThresholdRule
from domain.rules.compliance import FraudIndicatorRule, HIPAAMinimumNecessaryRule
from domain.rules.medical import AgeAppropriatenessRule, ExperimentalProcedureRule, FrequencyLimitRule, PriorAuthRequiredRule
from domain.rules.payment import CoordinationOfBenefitsRule, NetworkDiscountRule
from domain.rules.property import ActOfGodExclusionRule, ReplacementCostRule
from domain.validation import is_cpt_category_i, is_valid_ada_tooth_number, is_valid_bin_pcn, is_valid_hcpcs_level_ii, is_valid_place_of_service, validate_code


def claim(lines, **extra):
    base = {"claim_id": "SYN-1", "member": {"date_of_birth": "1980-01-01"}, "diagnosis_codes": ["Z00.00"], "total_billed": {"amount": "1000.00", "currency": "CAD"}, "service_lines": lines}
    base.update(extra)
    return base


def line(code, date="2025-01-01", amount="100.00", **extra):
    data = {"code": code, "service_date": date, "billed_amount": {"amount": amount, "currency": "CAD"}}
    data.update(extra)
    return data


def test_new_validators_happy_paths():
    assert is_valid_hcpcs_level_ii("J7050")
    assert is_cpt_category_i("99213")
    assert is_valid_ada_tooth_number("32")
    assert is_valid_ada_tooth_number(82)
    assert is_valid_bin_pcn("610014", "A4")
    assert is_valid_place_of_service("11")
    assert validate_code("hcpcs", "A0428").valid
    assert validate_code("pos", "1").normalized_code == "01"


def test_new_validators_sad_paths():
    assert not is_valid_hcpcs_level_ii("99213")
    assert not is_valid_ada_tooth_number("50")
    assert not is_valid_bin_pcn("61001A", "")
    assert not is_valid_place_of_service("00")
    assert not validate_code("unknown", "X").valid


def test_prior_auth_rule_allow_deny_boundary():
    rule = PriorAuthRequiredRule({"70553"})
    assert rule.evaluate(claim([line("70553")], prior_authorization_number="PA1")).decision == Decision.ALLOW
    assert rule.evaluate(claim([line("70553")])).decision == Decision.DENY
    assert rule.evaluate(claim([line("99213")])).decision == Decision.ALLOW


def test_experimental_procedure_rule_allow_deny_boundary():
    rule = ExperimentalProcedureRule({"0019T"})
    assert rule.evaluate(claim([line("99213")])).decision == Decision.ALLOW
    assert rule.evaluate(claim([line("0019T")])).decision == Decision.DENY
    assert rule.evaluate(claim([line("0019T"), line("99213")])).metadata["codes"] == ["0019T"]


def test_frequency_limit_rule_allow_deny_boundary():
    rule = FrequencyLimitRule({"99396"}, annual_limit=1)
    assert rule.evaluate(claim([line("99396")])).decision == Decision.ALLOW
    assert rule.evaluate(claim([line("99396")], claim_history=[line("99396")])).decision == Decision.DENY
    assert rule.evaluate(claim([line("99396")], claim_history=[line("99396", date="2024-01-01")])).decision == Decision.ALLOW


def test_age_appropriateness_rule_allow_deny_boundary():
    rule = AgeAppropriatenessRule()
    assert rule.evaluate(claim([line("45378")], member={"date_of_birth": "1980-01-01"})).decision == Decision.ALLOW
    assert rule.evaluate(claim([line("45378")], member={"date_of_birth": "1990-01-02"})).decision == Decision.DENY
    assert rule.evaluate(claim([line("45378")], member={"date_of_birth": "1990-01-02"}, diagnosis_codes=["K92.1"])).decision == Decision.ALLOW


def test_hipaa_minimum_necessary_rule_allow_review_boundary():
    rule = HIPAAMinimumNecessaryRule()
    assert rule.evaluate({"disclosed_fields": ["name"], "minimum_necessary_fields": ["name"]}).decision == Decision.ALLOW
    res = rule.evaluate({"disclosed_fields": ["name", "full_record"], "minimum_necessary_fields": ["name"]})
    assert res.decision == Decision.NEEDS_REVIEW
    assert "full_record" in res.metadata["excessive_fields"]


def test_fraud_indicator_rule_allow_review_boundary():
    rule = FraudIndicatorRule()
    assert rule.evaluate(claim([line("99213")], diagnosis_codes=["I10"])).decision == Decision.ALLOW
    assert rule.evaluate(claim([line("99215")], diagnosis_codes=["Z00.00"])).decision == Decision.NEEDS_REVIEW
    assert rule.evaluate(claim([line("97110", units=25)])).decision == Decision.NEEDS_REVIEW


def test_network_discount_rule_allow_and_boundary():
    rule = NetworkDiscountRule(default_discount=Decimal("0.20"), negotiated_rates={"99213": Decimal("70")})
    assert rule.evaluate(claim([line("99213", amount="100")])).metadata["allowed_amount"] == "70.00"
    assert rule.evaluate(claim([line("99214", amount="100")])).metadata["allowed_amount"] == "80.00"
    assert rule.evaluate({"total_billed": {"amount": "100"}}).metadata["allowed_amount"] == "80.00"


def test_coordination_of_benefits_rule_allow_and_boundary():
    rule = CoordinationOfBenefitsRule()
    assert rule.evaluate({"total_billed": {"amount": "100"}, "primary_payer_paid": {"amount": "25"}}).metadata["secondary_liability"] == "75.00"
    assert rule.evaluate({"total_billed": {"amount": "100"}, "primary_payer_paid": {"amount": "100"}}).metadata["secondary_liability"] == "0.00"
    assert rule.evaluate({"total_billed": {"amount": "100"}, "primary_payer_paid": {"amount": "125"}}).metadata["secondary_liability"] == "0.00"


def test_total_loss_threshold_rule_allow_review_boundary():
    rule = TotalLossThresholdRule()
    assert rule.evaluate({"damage_estimate": {"amount": "7400"}, "actual_cash_value": {"amount": "10000"}}).decision == Decision.ALLOW
    assert rule.evaluate({"damage_estimate": {"amount": "7500"}, "actual_cash_value": {"amount": "10000"}}).decision == Decision.NEEDS_REVIEW
    assert rule.evaluate({"damage_estimate": {"amount": "7600"}, "actual_cash_value": {"amount": "10000"}}).metadata["total_loss"] is True


def test_liability_allocation_rule_allow_and_boundary():
    rule = LiabilityAllocationRule()
    assert rule.evaluate({"total_damages": {"amount": "1000"}, "claimant_fault_pct": "0.25"}).metadata["payable_amount"] == "750.00"
    assert rule.evaluate({"total_damages": {"amount": "1000"}, "claimant_fault_pct": "25"}).metadata["payable_amount"] == "750.00"
    assert rule.evaluate({"total_damages": {"amount": "1000"}, "claimant_fault_pct": "100"}).metadata["payable_amount"] == "0.00"


def test_act_of_god_rule_allow_deny_boundary():
    rule = ActOfGodExclusionRule()
    assert rule.evaluate({"loss_cause": "fire"}).decision == Decision.ALLOW
    assert rule.evaluate({"loss_cause": "flood"}).decision == Decision.DENY
    assert rule.evaluate({"loss_cause": "flood", "endorsements": ["flood"]}).decision == Decision.ALLOW


def test_replacement_cost_rule_allow_and_boundary():
    rule = ReplacementCostRule()
    assert rule.evaluate({"policy_type": "RCV", "replacement_cost": {"amount": "1000"}, "depreciation": {"amount": "250"}}).metadata["payable_amount"] == "1000.00"
    assert rule.evaluate({"policy_type": "ACV", "replacement_cost": {"amount": "1000"}, "depreciation": {"amount": "250"}}).metadata["payable_amount"] == "750.00"
    assert rule.evaluate({"policy_type": "ACV", "replacement_cost": {"amount": "100"}, "depreciation": {"amount": "250"}}).metadata["payable_amount"] == "0.00"


def test_decision_chain_construction_and_tamper_detection():
    result = PriorAuthRequiredRule({"70553"}).evaluate(claim([line("70553")]))
    chain = DecisionChain()
    first = chain.append(result, {"code": "70553"}, ["CMS Medicare Managed Care Manual"])
    second = chain.append(FraudIndicatorRule().evaluate(claim([line("99215")], diagnosis_codes=["Z00.00"])), {"code": "99215"}, ["CMS Program Integrity Manual"])
    assert first.previous_hash is None
    assert second.previous_hash == first.record_hash
    assert chain.verify()
    chain.records[0].outcome = "allow"
    assert not chain.verify()


def test_reference_catalog_lookups():
    catalog = ReferenceCatalog()
    assert catalog.lookup("icd10_cm", "E11.9").description.startswith("Type 2")
    assert catalog.lookup("cpt", "99213").description.startswith("Office")
    assert catalog.lookup("cdt", "D0120").description == "Diagnostic dental services"
    assert catalog.lookup("drg", "470").description.startswith("Major hip")
    assert catalog.lookup("ndc", "00001000000") is not None
    assert catalog.lookup("cpt", "NOPE") is None


def test_multi_rule_fixtures_trigger_expected_outcomes(fixture_dir: Path):
    for path in sorted(fixture_dir.glob("phase2_multi_rule_*.json")):
        payload = json.loads(path.read_text())
        engine = RulesEngine().register_rule(FraudIndicatorRule()).register_rule(AgeAppropriatenessRule()).register_rule(HIPAAMinimumNecessaryRule())
        result = engine.evaluate(payload)
        assert len(result.results) == 3
        assert result.overall in {Decision.DENY, Decision.NEEDS_REVIEW}
        assert sum(r.decision != Decision.ALLOW for r in result.results) >= payload["expected_minimum_flags"]


def test_stress_fixture_counts(fixture_dir: Path):
    assert len(list(fixture_dir.glob("phase2_*.json"))) >= 30


@pytest.mark.parametrize(
    ("system", "code", "expected"),
    [
        ("icd10_cm", "E11.9", True),
        ("icd10_pcs", "0SRC0J9", True),
        ("cpt", "99213", True),
        ("cpt", "J7050", False),
        ("hcpcs", "J7050", True),
        ("hcpcs", "99213", False),
        ("cdt", "D0120", True),
        ("cdt", "X0120", False),
        ("ndc", "00071-0156-23", True),
        ("ndc", "BAD", False),
        ("drg", "470", True),
        ("drg", "ABC", False),
        ("revenue_code", "0450", True),
        ("revenue_code", "450", False),
        ("npi", "1234567893", True),
        ("npi", "1234567890", False),
        ("ada_tooth", "1", True),
        ("ada_tooth", "82", True),
        ("ada_tooth", "83", False),
        ("bin", "610014", True),
        ("bin", "61001A", False),
        ("pcn", "A4", True),
        ("pos", "11", True),
        ("pos", "00", False),
    ],
)
def test_validate_code_dispatch_matrix(system, code, expected):
    assert validate_code(system, code).valid is expected


@pytest.mark.parametrize("fixture_name", [
    "phase2_prior_auth_1.json",
    "phase2_prior_auth_2.json",
    "phase2_auto_total_loss_1.json",
    "phase2_auto_total_loss_2.json",
    "phase2_auto_total_loss_3.json",
])
def test_named_stress_fixtures_are_synthetic(fixture_dir: Path, fixture_name: str):
    payload = json.loads((fixture_dir / fixture_name).read_text())
    assert payload["synthetic"] is True
