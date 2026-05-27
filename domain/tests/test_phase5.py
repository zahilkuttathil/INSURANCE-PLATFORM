from __future__ import annotations

from datetime import date

import pytest

from domain.audit.chain import DecisionChain, hash_inputs
from domain.audit.decision_record import DecisionRecord
from domain.audit.exporters import AuditExporter
from domain.audit.integrity import AuditIntegrityChecker
from domain.audit.replay import DecisionReplayer
from domain.certification import CertificationValidator
from domain.certification.packs import PACKS, PackId
from domain.exchange import CommonDataFormat, FHIRClaimAdapter, FHIRExplanationOfBenefitAdapter, ISO20022PaymentAdapter, X12835Adapter, X12837Adapter
from domain.harmonization import ConflictDetector, HarmonizationMapper
from domain.lifecycle import ChangeType, GovernanceWorkflow, RuleChange, RuleChangelog, RuleMigration, RuleState
from domain.rules import Decision, Rule, RuleCategory, RuleResult, RulesEngine
from domain.simulation import ImpactAnalyzer, ScenarioLibrary, SimulationReplay


class AlwaysAllowRule(Rule):
    rule_id = "TEST-ALLOW"
    category = RuleCategory.COMPLIANCE

    def evaluate(self, claim):
        return RuleResult(Decision.ALLOW, "allowed", self.rule_id, self.category, {"approved_amount": claim.get("amount", 0)})


class ThresholdRule(Rule):
    rule_id = "TEST-THRESHOLD"
    category = RuleCategory.COMPLIANCE

    def __init__(self, threshold):
        self.threshold = threshold

    def evaluate(self, claim):
        decision = Decision.ALLOW if claim.get("score", 0) <= self.threshold else Decision.DENY
        return RuleResult(decision, "threshold", self.rule_id, self.category)


def _result(rule_id: str, decision=Decision.ALLOW):
    return {"rule_id": rule_id, "decision": decision.value, "reason": "ok", "category": RuleCategory.COMPLIANCE}


def _claim_for_pack(pack_id: PackId, suffix: str):
    pack = PACKS[pack_id]
    lob = pack.lob if pack.lob != "general" else "medical"
    jurisdiction = pack.jurisdiction
    if pack_id == PackId.EU_GDPR_GENERAL:
        jurisdiction = "EU"
    return {
        "claim_id": f"{pack_id.value}-{suffix}",
        "lob": lob,
        "jurisdiction": jurisdiction,
        "rule_results": [_result(r) for r in pack.applicable_rules],
    }


@pytest.mark.parametrize("pack_id", list(PACKS))
@pytest.mark.parametrize("suffix", ["A", "B"])
def test_each_certification_pack_certifies_two_claims(pack_id, suffix):
    claim = _claim_for_pack(pack_id, suffix)
    result = CertificationValidator("secret").certify(claim)
    assert result.pack.pack_id == pack_id
    assert result.passed
    assert CertificationValidator("secret").verify_signature(result.certificate)
    assert result.certificate["mandatory_frameworks"] == list(PACKS[pack_id].mandatory_frameworks)


def test_certification_detects_denied_rule():
    claim = _claim_for_pack(PackId.US_MEDICAL, "DENY")
    claim["rule_results"][0] = _result("COMP-HIPAA-001", Decision.DENY)
    result = CertificationValidator("secret").certify(claim)
    assert not result.passed
    assert any(f.startswith("denied:") for f in result.findings)


def test_x12_837_roundtrip_write_then_read():
    claim = {"claim_id": "CLM1", "total_billed": {"amount": "125.00"}, "diagnosis_codes": ["J00"], "service_lines": [{"cpt_hcpcs_code": "99213", "billed_amount": {"amount": "125.00"}, "units": 1}]}
    adapter = X12837Adapter()
    parsed = adapter.read(adapter.write(claim))
    assert parsed["claim_id"] == "CLM1"
    assert parsed["diagnosis_codes"] == ["J00"]
    assert parsed["service_lines"][0]["cpt_hcpcs_code"] == "99213"


def test_x12_835_roundtrip_write_then_read():
    parsed = X12835Adapter().read(X12835Adapter().write({"payment_id": "P1", "claim_id": "C1", "paid_amount": "88.10"}))
    assert parsed["payment_id"] == "P1"
    assert parsed["claim_id"] == "C1"
    assert parsed["paid_amount"]["amount"] == "88.10"


def test_fhir_claim_resource_roundtrip():
    claim = {"claim_id": "FHIR1", "lob": "professional", "diagnosis_codes": ["E11.9"], "service_lines": [{"procedure_code": "99214", "billed_amount": {"amount": "90"}}], "total_billed": {"amount": "90"}}
    adapter = FHIRClaimAdapter()
    parsed = adapter.read(adapter.write(claim))
    assert parsed["claim_id"] == "FHIR1"
    assert parsed["diagnosis_codes"] == ["E11.9"]
    assert parsed["service_lines"][0]["procedure_code"] == "99214"


def test_fhir_eob_resource_roundtrip():
    parsed = FHIRExplanationOfBenefitAdapter().read(FHIRExplanationOfBenefitAdapter().write({"eob_id": "E1", "claim_id": "C1", "paid_amount": {"amount": "10"}}))
    assert parsed["eob_id"] == "E1"
    assert parsed["claim_id"] == "C1"


def test_iso20022_payment_roundtrip():
    parsed = ISO20022PaymentAdapter().read(ISO20022PaymentAdapter().write({"payment_id": "PMT1", "claim_id": "C1", "amount": "10.00", "currency": "USD", "payee": "Ada"}))
    assert parsed == {"payment_id": "PMT1", "claim_id": "C1", "amount": "10.00", "currency": "USD", "payee": "Ada"}


def test_cdf_claim_roundtrip():
    claim = {"claim_id": "CDF1", "lob": "medical", "service_lines": []}
    cdf = CommonDataFormat().from_claim(claim)
    assert CommonDataFormat().to_claim(cdf)["claim_id"] == "CDF1"


def test_audit_replay_deterministic():
    claim = {"claim_id": "R1", "amount": 10}
    engine = RulesEngine().register_rule(AlwaysAllowRule())
    entry = {"outcome": "allow", "inputs_hash": hash_inputs(claim)}
    replay = DecisionReplayer(engine).replay(entry, claim)
    assert replay.reproduced


def test_audit_exporters_json_csv_pdf_placeholder():
    record = DecisionRecord(rule_id="R1", inputs_hash="abc", outcome="allow", reasoning="ok")
    exporter = AuditExporter()
    assert "R1" in exporter.export([record], "json")
    assert "rule_id" in exporter.export([record], "csv")
    assert exporter.export([record], "pdf").startswith(b"%PDF-PLACEHOLDER")


def test_audit_integrity_verifies_and_detects_tampering():
    chain = DecisionChain()
    first = chain.append(RuleResult(Decision.ALLOW, "ok", "R1", RuleCategory.COMPLIANCE), {"a": 1})
    second = chain.append(RuleResult(Decision.ALLOW, "ok", "R2", RuleCategory.COMPLIANCE), {"a": 2})
    checker = AuditIntegrityChecker()
    assert checker.verify([first, second]).valid
    second.reasoning = "tampered"
    result = checker.verify([first, second])
    assert not result.valid
    assert "record_hash mismatch" in result.errors[-1]


def test_lifecycle_rule_proposed_approved_effective_flow():
    change = RuleChange("RULE-1", "2.0", ChangeType.MODIFICATION, "lower threshold", date(2025, 1, 1), ("Regulator bulletin",))
    log = RuleChangelog()
    log.record(change)
    workflow = GovernanceWorkflow()
    workflow.propose(change)
    workflow.review("RULE-1", "2.0", "reviewer@example.com")
    workflow.approve("RULE-1", "2.0", "approver@example.com")
    item = workflow.make_effective("RULE-1", "2.0", date(2025, 1, 2))
    assert item.state == RuleState.EFFECTIVE
    assert len(item.approvals) == 2
    assert log.history("RULE-1")[0].rationale == "lower threshold"


def test_lifecycle_migration_grandfather_and_reevaluate():
    decisions = [{"claim_id": "C1", "rule_id": "R", "rule_version": "1.0"}, {"claim_id": "C2", "rule_id": "X", "rule_version": "1.0"}]
    plan = RuleMigration().plan(decisions, "R", "1.0", "2.0", "grandfather")
    assert plan.affected_decisions == 1
    assert plan.migrated[0]["grandfathered"]


def test_simulation_rule_change_impact_for_five_claim_scenarios():
    claims = [{"claim_id": f"S{i}", "amount": i * 100, "score": i} for i in range(1, 6)]

    def current(c):
        return {"outcome": "allow", "approved_amount": c["amount"]}

    def proposed(c):
        return {"outcome": "allow" if c["score"] <= 3 else "deny", "approved_amount": c["amount"] if c["score"] <= 3 else 0}

    reports = SimulationReplay().replay(claims, current, proposed)
    summary = ImpactAnalyzer().summarize(reports)
    assert len(reports) == 5
    assert summary.changed_decisions == 2
    assert summary.total_financial_delta == -900


@pytest.mark.parametrize("scenario_name", ["mortgage_tds_42", "increase_deductible_500", "stricter_gdpr_minimization"])
def test_prebuilt_scenarios_apply(scenario_name):
    scenario = ScenarioLibrary().get(scenario_name)
    assert scenario.apply({"claim_id": "S"})["claim_id"] == "S"


def test_harmonization_maps_hipaa_to_gdpr():
    equivalents = HarmonizationMapper().equivalents_for("COMP-HIPAA-001")
    assert any(e.target_rule == "COMP-GDPR-001" for e in equivalents)


def test_harmonization_detects_conflict_between_osfi_and_gdpr():
    conflicts = ConflictDetector().detect({"claim_id": "X", "jurisdictions": ["CA", "EU"]}, {"OSFI-B20-001", "COMP-GDPR-001"})
    assert conflicts
    assert conflicts[0].severity == "high"


def test_harmonization_detects_hipaa_gdpr_phi_conflict():
    conflicts = ConflictDetector().detect({"jurisdictions": ["US", "DE"], "cross_border_phi": True}, {"COMP-HIPAA-001", "COMP-GDPR-001"})
    assert conflicts[0].rules == ("COMP-HIPAA-001", "COMP-GDPR-001")
