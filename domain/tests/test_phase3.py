"""Phase 3 tests for reference scale, telemetry, explanations, jurisdictions, versions, and composites."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from domain.explanation import ExplanationBuilder
from domain.reference import CodeRef, ReferenceCatalog
from domain.rules import Decision, FieldEqualsRule, RulesEngine, approve_network_auth_nonexperimental_rule, total_loss_composite_rule
from domain.rules.base import Rule, RuleCategory, RuleResult
from domain.rules.compliance import HIPAAMinimumNecessaryRule, OSFIB20RuleV1, OSFIB20RuleV2, OSFIB20RuleV3
from domain.rules.medical import ExperimentalProcedureRule, InNetworkCoverageRule, NCCIBundlingRule, PriorAuthRequiredRule
from domain.telemetry import LogExporter, PrometheusFormatExporter, RuleMetrics
from domain.models.mortgage_application import MortgageApplication


@dataclass
class Provider:
    name: str = "Clinic"
    npi: str = "1234567893"
    in_network: bool = True


@dataclass
class Line:
    cpt_hcpcs_code: str
    modifiers: list[str] | None = None


class StaticRule(Rule):
    rule_id = "STATIC"
    category = RuleCategory.COMPLIANCE

    def __init__(self, decision=Decision.ALLOW, *, deprecated=False):
        self._decision = decision
        self.deprecated = deprecated

    def evaluate(self, claim):
        return RuleResult(self._decision, "static", self.rule_id, self.category)


@pytest.mark.parametrize(
    "system,code,prefix",
    [
        ("icd10_cm", "A01.1", "ICD-10-CM"),
        ("icd10_cm", "Z200.0", "ICD-10-CM"),
        ("icd10_pcs", "0JH6000", "ICD-10-PCS"),
        ("cpt", "00001", "CPT"),
        ("hcpcs", "A0001", "HCPCS"),
        ("cdt", "D0001", "CDT"),
        ("ndc", "00001-0001-01", "NDC"),
        ("pos", "11", "Office"),
        ("revenue", "0001", "NUBC"),
    ],
)
def test_reference_catalog_scaled_lookup(system, code, prefix):
    entry = ReferenceCatalog().lookup(system, code)
    assert entry is not None
    assert entry.description.startswith(prefix) or prefix in entry.description


def test_reference_catalog_search_scores_substrings():
    results = ReferenceCatalog().search("cholera", limit=3)
    assert results
    assert results[0].code == "A00.0"


def test_reference_catalog_bulk_validate():
    results = ReferenceCatalog().bulk_validate([
        CodeRef(system="cpt", code="99213"),
        CodeRef(system="icd10_cm", code="NOPE"),
    ])
    assert results["cpt:99213"].valid
    assert not results["icd10_cm:NOPE"].valid


def test_reference_catalog_lazy_loads_shard():
    catalog = ReferenceCatalog()
    catalog._load_file.cache_clear()
    catalog.lookup("icd10_cm", "M010.0")
    assert catalog._load_file.cache_info().currsize <= 1


@pytest.mark.parametrize("query", ["diabetes", "office", "dental", "drug", "revenue", "hospital"])
def test_reference_catalog_search_returns_limit(query):
    results = ReferenceCatalog().search(query, limit=5)
    assert len(results) <= 5


def test_rule_metrics_increment_from_engine():
    engine = RulesEngine().register_rule(StaticRule(Decision.NEEDS_REVIEW))
    result = engine.evaluate(SimpleNamespace())
    snapshot = engine.metrics_snapshot()
    assert result.overall == Decision.NEEDS_REVIEW
    assert snapshot["evaluations_total"][0]["count"] == 1
    assert "STATIC" in snapshot["evaluation_duration_seconds"]


def test_prometheus_exporter_format():
    metrics = RuleMetrics()
    metrics.observe("R1", "allow", 0.25)
    text = PrometheusFormatExporter().export(metrics.snapshot())
    assert 'rules_engine_evaluations_total{rule_id="R1",outcome="allow"} 1' in text
    assert 'rules_engine_evaluation_duration_seconds_sum{rule_id="R1"}' in text


def test_log_exporter_returns_json(caplog):
    metrics = RuleMetrics()
    metrics.observe("R2", "deny", 0.1)
    payload = LogExporter().export(metrics.snapshot())
    assert '"rule_id": "R2"' in payload


@pytest.mark.parametrize(
    "rule,result_contains",
    [
        (InNetworkCoverageRule(), "network"),
        (PriorAuthRequiredRule(required_codes={"70553"}), "Prior authorization"),
        (ExperimentalProcedureRule(experimental_codes={"0019T"}), "Experimental"),
        (HIPAAMinimumNecessaryRule(), "HIPAA"),
        (NCCIBundlingRule(), "NCCI"),
    ],
)
def test_explanation_builder_snapshots(rule, result_contains):
    claim = SimpleNamespace(
        billing_provider=Provider(in_network=False),
        service_lines=[Line("70553"), Line("0019T"), Line("99213"), Line("99214")],
        disclosed_fields=["diagnosis", "ssn"],
        minimum_necessary_fields=["diagnosis"],
    )
    result = rule.evaluate(claim)
    explanation = ExplanationBuilder().build(result, claim)
    assert result_contains in explanation.summary or result_contains in explanation.details
    assert explanation.recommendations
    assert explanation.citations


def test_osfi_explanation_uses_ratio_metadata(load_fixture):
    payload = load_fixture("mortgage_fail_tds.json")
    result = OSFIB20RuleV2().evaluate(MortgageApplication.model_validate(payload))
    explanation = ExplanationBuilder().build(result)
    assert "OSFI" in explanation.summary
    assert "GDS" in explanation.details


def test_ca_jurisdiction_skips_hipaa():
    payload = {"jurisdiction": "CA", "disclosed_fields": ["ssn"], "minimum_necessary_fields": []}
    result = RulesEngine().register_rule(HIPAAMinimumNecessaryRule()).evaluate(payload, jurisdiction="CA")
    assert result.results == []
    assert result.overall == Decision.ALLOW


def test_us_jurisdiction_runs_hipaa():
    payload = {"jurisdiction": "US-CA", "disclosed_fields": ["diagnosis", "ssn"], "minimum_necessary_fields": ["diagnosis"]}
    result = RulesEngine().register_rule(HIPAAMinimumNecessaryRule()).evaluate(payload, jurisdiction="US-CA")
    assert result.overall == Decision.NEEDS_REVIEW
    assert result.results[0].rule_id == "COMP-HIPAA-001"


def test_ncci_only_runs_for_us():
    claim = SimpleNamespace(service_lines=[Line("99213"), Line("99214")])
    ca = RulesEngine().register_rule(NCCIBundlingRule()).evaluate(claim, jurisdiction="CA")
    us = RulesEngine().register_rule(NCCIBundlingRule()).evaluate(claim, jurisdiction="US-NY")
    assert ca.results == []
    assert us.overall == Decision.NEEDS_REVIEW


def _mortgage_with_tds_between_v1_v2(load_fixture):
    payload = load_fixture("mortgage_valid_1.json")
    payload["monthly_other_debt"]["amount"] = "1400"
    return MortgageApplication.model_validate(payload)


def test_effective_dating_applies_osfi_v1(load_fixture):
    app = _mortgage_with_tds_between_v1_v2(load_fixture)
    engine = RulesEngine().register_rule(OSFIB20RuleV1()).register_rule(OSFIB20RuleV2())
    result = engine.evaluate(app, jurisdiction="CA", evaluation_date=date(2021, 6, 1))
    assert result.overall == Decision.DENY
    assert result.results[0].metadata["tds_limit"] == "0.40"


def test_effective_dating_applies_osfi_v2(load_fixture):
    app = _mortgage_with_tds_between_v1_v2(load_fixture)
    engine = RulesEngine().register_rule(OSFIB20RuleV1()).register_rule(OSFIB20RuleV2())
    result = engine.evaluate(app, jurisdiction="CA", evaluation_date=date(2025, 6, 1))
    assert result.overall == Decision.ALLOW
    assert result.results[0].metadata["tds_limit"] == "0.44"


def test_future_rule_skipped_before_effective_date(load_fixture):
    app = _mortgage_with_tds_between_v1_v2(load_fixture)
    engine = RulesEngine().register_rule(OSFIB20RuleV3())
    assert engine.evaluate(app, jurisdiction="CA", evaluation_date=date(2025, 1, 1)).results == []


def test_deprecated_rule_skipped():
    engine = RulesEngine().register_rule(StaticRule(Decision.DENY, deprecated=True))
    assert engine.evaluate(SimpleNamespace()).results == []


@pytest.mark.parametrize(
    "in_network,prior_auth,experimental,expected",
    [
        (True, True, False, Decision.ALLOW),
        (False, True, False, Decision.DENY),
        (True, False, False, Decision.DENY),
        (True, True, True, Decision.DENY),
        (False, False, False, Decision.DENY),
        (False, True, True, Decision.DENY),
        (True, False, True, Decision.DENY),
        (False, False, True, Decision.DENY),
    ],
)
def test_composite_and_truth_table(in_network, prior_auth, experimental, expected):
    claim = {"in_network": in_network, "prior_auth_present": prior_auth, "experimental": experimental}
    assert approve_network_auth_nonexperimental_rule().evaluate(claim).decision == expected


@pytest.mark.parametrize(
    "damage_ratio,airbag,expected",
    [
        (Decimal("0.80"), False, Decision.NEEDS_REVIEW),
        (Decimal("0.50"), True, Decision.NEEDS_REVIEW),
        (Decimal("0.80"), True, Decision.NEEDS_REVIEW),
        (Decimal("0.50"), False, Decision.ALLOW),
    ],
)
def test_composite_or_total_loss_truth_table(damage_ratio, airbag, expected):
    claim = {"damage_ratio": damage_ratio, "airbag_deployed": airbag}
    assert total_loss_composite_rule().evaluate(claim).decision == expected


def test_not_composite_with_field_rule():
    from domain.rules import CompositeRule
    rule = CompositeRule("COMP-NOT", "Not experimental", "NOT", [FieldEqualsRule("experimental", True)])
    assert rule.evaluate({"experimental": False}).decision == Decision.ALLOW


def test_phase3_fixture_inventory(fixture_dir: Path):
    fixtures = list(fixture_dir.glob("phase3_*.json"))
    assert len(fixtures) >= 20
    jurisdictions = {json.loads(path.read_text())["jurisdiction"] for path in fixtures}
    assert {"CA", "UK"}.issubset(jurisdictions)
    assert any(j.startswith("US") for j in jurisdictions)
