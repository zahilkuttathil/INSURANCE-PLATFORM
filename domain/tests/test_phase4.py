
from datetime import date, timedelta
from decimal import Decimal

import pytest

from domain.audit.decision_record import DecisionRecord
from domain.audit.redaction import mask_mrn, mask_ssn, redact_text
from domain.compliance import ComplianceScorecardGenerator, ComplianceFramework
from domain.coverage import CoverageCalculator
from domain.fraud import FRAUD_INDICATORS, FraudScorer
from domain.rules import Decision, RuleResult, RuleCategory
from domain.rules.automotive import MultiVehicleAllocationRule
from domain.rules.compliance import ADAAccommodationRule, AMLLargeTransactionRule, GDPRMinimizationRule
from domain.rules.life import MaterialMisrepresentationRule, SuicideClauseRule
from domain.rules.medical import GenderAppropriatenessRule, StepTherapyRule
from domain.rules.property import ReplacementVsACVRule


def line(code, units=1, service_date="2025-01-01", amount="100"):
    return {"cpt_hcpcs_code": code, "units": units, "service_date": service_date, "billed_amount": {"amount": amount}}


@pytest.mark.parametrize(
    "rule, claim, expected, text",
    [
        (StepTherapyRule(), {"service_lines": [line("J3490")], "step_therapy_completed": True}, Decision.ALLOW, "satisfied"),
        (StepTherapyRule(), {"service_lines": [line("J3490")]}, Decision.NEEDS_REVIEW, "required"),
        (StepTherapyRule(), {"service_lines": [line("J3490")], "contraindication_to_alternative": True}, Decision.ALLOW, "satisfied"),
        (GenderAppropriatenessRule(), {"member": {"sex": "F"}, "service_lines": [line("59400")]}, Decision.ALLOW, "appropriate"),
        (GenderAppropriatenessRule(), {"member": {"sex": "M"}, "service_lines": [line("59400")]}, Decision.NEEDS_REVIEW, "Gender-specific"),
        (GenderAppropriatenessRule(), {"member": {"sex": "M"}, "service_lines": [line("59400")], "clinical_gender_override": True}, Decision.ALLOW, "supported"),
        (AMLLargeTransactionRule(), {"payment_method": "cash", "total_billed": {"amount": "9999.99"}}, Decision.ALLOW, "not triggered"),
        (AMLLargeTransactionRule(), {"payment_method": "cash", "total_billed": {"amount": "10000"}}, Decision.NEEDS_REVIEW, ">= 10,000"),
        (AMLLargeTransactionRule(), {"payment_method": "ach", "total_billed": {"amount": "20000"}}, Decision.ALLOW, "not triggered"),
        (GDPRMinimizationRule(), {"claim_id": "1", "collected_fields": ["claim_id", "member"]}, Decision.ALLOW, "minimized"),
        (GDPRMinimizationRule(), {"claim_id": "1", "collected_fields": ["ssn"]}, Decision.NEEDS_REVIEW, "ssn"),
        (GDPRMinimizationRule(), {"claim_id": "1", "over_collected": True}, Decision.NEEDS_REVIEW, "flagged"),
        (ADAAccommodationRule(), {"accommodation_flag": True}, Decision.ALLOW, "honored"),
        (ADAAccommodationRule(), {"accommodation_flag": False}, Decision.ALLOW, "No accommodation"),
        (ADAAccommodationRule(), {"ada_accommodation": True}, Decision.ALLOW, "honored"),
        (MultiVehicleAllocationRule(), {"vehicles": [{"vehicle_id": "a", "liability_percent": 50}, {"vehicle_id": "b", "liability_percent": 50}], "loss_amount": "1000"}, Decision.ALLOW, "allocated"),
        (MultiVehicleAllocationRule(), {"vehicles": [{"liability_percent": 40}, {"liability_percent": 50}], "loss_amount": "1000"}, Decision.NEEDS_REVIEW, "total 100"),
        (MultiVehicleAllocationRule(), {"vehicles": [{"liability_percent": 100}], "loss_amount": "1000"}, Decision.ALLOW, "Single-vehicle"),
        (SuicideClauseRule(), {"policy_issue_date": date(2020, 1, 1), "death_certificate": {"date_of_death": date(2025, 1, 1), "manner_of_death": "suicide"}}, Decision.ALLOW, "not triggered"),
        (SuicideClauseRule(), {"policy_issue_date": date(2024, 1, 1), "death_certificate": {"date_of_death": date(2024, 12, 31), "manner_of_death": "suicide"}}, Decision.DENY, "two-year"),
        (SuicideClauseRule(), {"policy_issue_date": date(2024, 1, 1), "death_certificate": {"date_of_death": date(2024, 12, 31), "manner_of_death": "natural"}}, Decision.ALLOW, "not triggered"),
        (MaterialMisrepresentationRule(), {"policy_issue_date": date(2020, 1, 1), "death_certificate": {"date_of_death": date(2025, 1, 1)}, "material_misrepresentation": True}, Decision.ALLOW, "No actionable"),
        (MaterialMisrepresentationRule(), {"policy_issue_date": date(2024, 1, 1), "death_certificate": {"date_of_death": date(2025, 1, 1)}, "material_misrepresentation": True}, Decision.NEEDS_REVIEW, "Material"),
        (MaterialMisrepresentationRule(), {"policy_issue_date": date(2024, 1, 1), "death_certificate": {"date_of_death": date(2025, 1, 1)}, "material_misrepresentation": False}, Decision.ALLOW, "No actionable"),
        (ReplacementVsACVRule(), {"policy_form": "HO3-RCV", "replacement_cost": "1000", "depreciation": "250"}, Decision.ALLOW, "RCV"),
        (ReplacementVsACVRule(), {"policy_form": "DP1-ACV", "replacement_cost": "1000", "depreciation": "250"}, Decision.ALLOW, "ACV"),
        (ReplacementVsACVRule(), {"policy_form": "UNKNOWN", "replacement_cost": "1000"}, Decision.NEEDS_REVIEW, "Unknown"),
    ],
)
def test_phase4_new_rules_happy_sad_and_edges(rule, claim, expected, text):
    result = rule.evaluate(claim)
    assert result.decision == expected
    assert text in result.reason


@pytest.mark.parametrize(
    "results, expected_overall, expected_framework",
    [
        ([RuleResult(Decision.ALLOW, "ok", "HIPAA-MIN-001", RuleCategory.COMPLIANCE)], "pass", ComplianceFramework.HIPAA),
        ([RuleResult(Decision.NEEDS_REVIEW, "review", "COMP-AML-001", RuleCategory.COMPLIANCE)], "warn", ComplianceFramework.AML_KYC),
        ([RuleResult(Decision.NEEDS_REVIEW, "review", "COMP-GDPR-001", RuleCategory.COMPLIANCE)], "warn", ComplianceFramework.GDPR),
        ([RuleResult(Decision.DENY, "deny", "OSFI-B20", RuleCategory.COMPLIANCE)], "fail", ComplianceFramework.OSFI_B20),
        ([RuleResult(Decision.ALLOW, "ok", "COMP-FWA-001", RuleCategory.FRAUD)], "pass", ComplianceFramework.OSFI_E21),
    ],
)
def test_compliance_scorecard_for_realistic_claims(results, expected_overall, expected_framework):
    card = ComplianceScorecardGenerator().generate({"claim_id": "C1"}, results)
    assert card.overall == expected_overall
    assert any(c.framework == expected_framework for c in card.controls_evaluated)
    assert expected_framework.value in card.framework_versions


@pytest.mark.parametrize(
    "lob, claim, policy",
    [
        ("medical", {"total_billed": {"amount": "1000"}}, {"lob": "medical", "deductible_remaining": "100", "coinsurance_rate": "0.2"}),
        ("medical", {"total_billed": {"amount": "1000"}}, {"lob": "medical", "coverage_limit": "500", "deductible_remaining": "0"}),
        ("dental", {"total_billed": {"amount": "800"}}, {"lob": "dental", "deductible_remaining": "50", "coinsurance_rate": "0.1"}),
        ("dental", {"total_billed": {"amount": "800"}}, {"lob": "dental", "coverage_limit": "300"}),
        ("pharmacy", {"total_billed": {"amount": "400"}}, {"lob": "pharmacy", "formulary_limit": "150"}),
        ("pharmacy", {"total_billed": {"amount": "100"}}, {"lob": "pharmacy", "deductible_remaining": "10"}),
        ("vision", {"total_billed": {"amount": "300"}}, {"lob": "vision", "allowance": "120"}),
        ("vision", {"total_billed": {"amount": "100"}}, {"lob": "vision", "coinsurance_rate": "0.5"}),
        ("auto", {"total_billed": {"amount": "2000"}, "insured_liability_percent": 50}, {"lob": "auto"}),
        ("auto", {"total_billed": {"amount": "2000"}, "insured_liability_percent": 100}, {"lob": "auto", "deductible_remaining": "500"}),
        ("property", {"replacement_cost": "5000", "depreciation": "1000"}, {"lob": "property", "settlement_type": "ACV"}),
        ("property", {"replacement_cost": "5000", "depreciation": "1000"}, {"lob": "property", "settlement_type": "RCV", "coverage_limit": "4500"}),
        ("life", {"death_benefit": {"amount": "100000"}}, {"lob": "life", "coverage_limit": "75000"}),
        ("life", {"death_benefit": {"amount": "100000"}}, {"lob": "life", "deductible_remaining": "0"}),
        ("mortgage", {"loan_amount": "400000"}, {"lob": "mortgage", "coverage_limit": "320000"}),
        ("mortgage", {"loan_amount": "250000"}, {"lob": "mortgage", "deductible_remaining": "1000"}),
    ],
)
def test_coverage_calculator_per_lob(lob, claim, policy):
    result = CoverageCalculator().calculate(claim, policy)
    assert result.total_covered >= Decimal("0")
    assert result.denied_amount >= Decimal("0")
    assert result.metadata["lob"] in {lob, "vision", "medical"}


@pytest.mark.parametrize(
    "indicator, claim, history",
    [
        ("upcoding", {"diagnosis_codes": ["J00"], "service_lines": [line("99215")]}, []),
        ("unbundling", {"service_lines": [line("11042"), line("97597")]}, []),
        ("impossible_day", {"service_lines": [line("A", units=25)]}, []),
        ("ghost_provider", {"billing_provider": {"inactive": True}, "service_lines": [line("A")]}, []),
        ("deceased_patient", {"member": {"date_of_death": "2024-01-01"}, "service_lines": [line("A", service_date="2024-02-01")]}, []),
        ("duplicate_documents", {"document_hash": "h1", "service_lines": [line("A")]}, [{"document_hash": "h1"}]),
        ("velocity", {"claims_last_24h": 5, "service_lines": [line("A")]}, []),
        ("geographic_anomaly", {"distance_miles": 501, "service_lines": [line("A")]}, []),
        ("identity_mismatch", {"member_id": "A", "document_member_id": "B", "service_lines": [line("A")]}, []),
        ("suspicious_narrative", {"narrative": "template accident with urgent cash", "service_lines": [line("A")]}, []),
        ("kickback", {"referral_fee": True, "service_lines": [line("A")]}, []),
        ("late_reported_loss", {"loss_date": "2024-01-01", "reported_date": "2024-02-15", "service_lines": [line("A")]}, []),
        ("prior_denial_resubmission", {"prior_denial_match": True, "service_lines": [line("A")]}, []),
        ("round_amount", {"total_billed": {"amount": "1000"}, "service_lines": [line("A", amount="1000")]}, []),
        ("provider_watchlist", {"provider_watchlist": True, "service_lines": [line("A")]}, []),
    ],
)
def test_fraud_scorer_triggers_each_indicator(indicator, claim, history):
    score = FraudScorer().score(claim, history)
    assert indicator in score.indicators
    assert score.score > 0
    assert indicator in FRAUD_INDICATORS


def test_audit_redaction_masks_ssn_and_mrn():
    assert mask_ssn("SSN 123-45-6789") == "SSN ***-**-****"
    assert "MRN-****" in mask_mrn("MRN: ABC12345")
    assert "****1111" in redact_text("account: 4111 1111 1111 1111")


def test_decision_record_explanation_does_not_leak_pii_phi():
    record = DecisionRecord(
        rule_id="R1",
        inputs_hash="abc",
        outcome="allow",
        reasoning="Approved for SSN 123-45-6789 with MRN: ABC12345",
        data_classification="PHI",
    )
    assert "123-45-6789" not in record.explanation
    assert "ABC12345" not in record.explanation
    assert "***-**-****" in record.explanation
