from __future__ import annotations

import asyncio

import pytest

from agents.marketplace.registry import AgentRegistry
from agents.marketplace.manifest_loader import ManifestLoader
from mcp.analytics.conversation_metrics import ConversationMetricsStore
from mcp.compliance.bias_audit import BiasAudit
from mcp.compliance.explainability import ExplainabilityRecord, ExplainabilityStore
from mcp.compliance.human_review import HumanReviewQueue
from mcp.llm.canary import CanaryRollout
from mcp.llm.registry import ModelRegistry
from mcp.llm.rollback import rollback_model
from mcp.llm.shadow_mode import ShadowModeRunner
from mcp.rag.health import check_versioned_health
from mcp.rag.index_versioning import VersionedIndexManager
from mcp.rag.quality_monitor import RetrievalQualityMonitor
from mcp.rag.vector_store import VectorRecord


def _manifest(agent_id="demo-agent"):
    return {"id": agent_id, "name": "Demo Agent", "description": "Demo", "capabilities": ["demo"], "version": "2.0.0"}


def _record(record_id="r1"):
    return VectorRecord(id=record_id, vector=[1.0, 0.0], text="policy text", metadata={"doc_id": record_id})


def test_marketplace_install_lists_agent():
    registry = AgentRegistry()
    registry.install(_manifest())
    assert registry.list()[0]["id"] == "demo-agent"


def test_marketplace_uninstall_removes_agent():
    registry = AgentRegistry()
    registry.install(_manifest())
    assert registry.uninstall("demo-agent") is True
    assert registry.list() == []


def test_marketplace_verify_manifest_required_fields():
    registry = AgentRegistry()
    registry.install(_manifest())
    assert registry.verify("demo-agent")["valid"] is True


def test_marketplace_invoke_registered_agent():
    registry = AgentRegistry()
    registry.install(_manifest())
    registry.register_handler("demo-agent", lambda payload: {"echo": payload["x"]})
    assert asyncio.run(registry.invoke("demo-agent", {"x": 7}))["echo"] == 7


def test_manifest_loader_discovers_json(tmp_path):
    (tmp_path / "a.json").write_text('{"id":"a","name":"A","description":"A"}', encoding="utf-8")
    assert ManifestLoader(tmp_path).discover()[0].id == "a"


def test_mcp_agents_endpoint(client, agent_headers):
    response = client.get("/mcp/agents", headers=agent_headers)
    assert response.status_code == 200 and response.json()["count"] >= 1


def test_mcp_agent_invoke_endpoint(client, agent_headers):
    response = client.post("/mcp/agents/claim-orchestrator/invoke", headers=agent_headers, json={"claim_id": "MP-0001"})
    assert response.status_code == 200 and response.json()["agent_id"] == "claim-orchestrator"


def test_index_versioning_tracks_active_version():
    manager = VersionedIndexManager()
    version = manager.create_version([_record()], "hash")
    assert manager.active().version_id == version.version_id


def test_index_versioning_rollback_to_prior():
    manager = VersionedIndexManager()
    first = manager.create_version([_record("a")], "hash")
    manager.create_version([_record("b")], "hash")
    assert manager.rollback().version_id == first.version_id


def test_versioned_health_reports_size():
    manager = VersionedIndexManager()
    manager.create_version([_record()], "hash")
    assert check_versioned_health(manager)["size"] == 1


def test_quality_monitor_alerts_on_drift():
    summary = RetrievalQualityMonitor(min_precision=0.8, min_score=0.5).record(0.5, 0.2)
    assert summary["drift"] is True and summary["alerts"]


def test_shadow_mode_comparison_flags_divergence():
    async def prod(prompt): return "approve claim"
    async def shadow(prompt): return "deny claim"
    result = asyncio.run(ShadowModeRunner(prod, shadow, divergence_threshold=0.1).run("claim"))
    assert result["flagged"] is True


def test_model_canary_increment_sequence():
    rollout = CanaryRollout("model", min_eval_score=0.8)
    assert [rollout.advance(0.9).percentage for _ in range(3)] == [5, 25, 50]


def test_model_canary_blocks_low_eval_score():
    rollout = CanaryRollout("model", min_eval_score=0.95)
    assert rollout.advance(0.8).status == "blocked"


def test_model_registry_tracks_current_and_rollback():
    registry = ModelRegistry()
    registry.register("m1", "1", "d1", active=True)
    registry.register("m2", "1", "d2", active=True)
    assert rollback_model(registry)["model"] == "m1"


def test_conversation_analytics_summary():
    store = ConversationMetricsStore()
    store.record_turn("c1", 100, "thanks", resolved=True)
    store.record_turn("c1", 300, "great")
    summary = store.summary()
    assert summary["conversations"] == 1 and summary["resolution_rate"] == 1.0


def test_conversation_analytics_endpoint_admin(client, agent_headers):
    response = client.get("/mcp/analytics/conversations", headers={**agent_headers, "X-Agent-Role": "admin"})
    assert response.status_code == 200 and "summary" in response.json()


def test_explainability_record_required_fields():
    record = ExplainabilityRecord.create("t1", "gpt-4o", "prompt", [{"id": "c1"}], ["rule-1"], "approve")
    stored = ExplainabilityStore().persist(record)
    assert {"trace_id", "model", "prompt_hash", "rag_chunks", "rule_citations"} <= set(stored.to_dict())


def test_human_review_routes_low_confidence():
    result = HumanReviewQueue().route_if_needed({"claim_id": "1"}, confidence=0.4, fraud_score=0.1)
    assert result["routed"] is True and "low_confidence" in result["reasons"]


def test_human_review_routes_high_fraud():
    result = HumanReviewQueue().route_if_needed({"claim_id": "1"}, confidence=0.9, fraud_score=0.8)
    assert result["routed"] is True and "fraud_risk" in result["reasons"]


def test_human_review_allows_safe_decision():
    assert HumanReviewQueue().route_if_needed({}, confidence=0.9, fraud_score=0.1)["routed"] is False


def test_bias_audit_parity_computation_passes():
    report = BiasAudit(["gender"]).compute([
        {"gender": "F", "decision": "approved"}, {"gender": "F", "decision": "denied"},
        {"gender": "M", "decision": "approved"}, {"gender": "M", "decision": "denied"},
    ])
    assert report["attributes"]["gender"]["parity_gap"] == 0.0


def test_bias_audit_parity_computation_flags_gap():
    report = BiasAudit(["geography"]).compute([
        {"geography": "A", "decision": "approved"}, {"geography": "B", "decision": "denied"},
    ])
    assert report["attributes"]["geography"]["passes"] is False
