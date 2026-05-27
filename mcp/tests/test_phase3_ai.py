from __future__ import annotations

import asyncio
import os

import numpy as np

from mcp.llm.azure_openai import AzureOpenAIProvider
from mcp.llm.factory import get_llm_provider
from mcp.llm.mock import MockLLMProvider
from mcp.observability.tracing import get_tracer
from mcp.rag.chunker import SlidingWindowChunker
from mcp.rag.embeddings import EmbeddingGenerator
from mcp.rag.indexer import RAGIndexer
from mcp.rag.retriever import RAGRetriever
from mcp.rag.vector_store import InMemoryFAISS, VectorRecord
from mcp.memory.conversation_store import get_conversation_store


def call(client, agent_headers, resource, tool, arguments):
    return client.post("/mcp/call", headers=agent_headers, json={"resource": resource, "tool": tool, "arguments": arguments})


def test_chunker_single_short_doc():
    chunks = SlidingWindowChunker(chunk_size=20, overlap=5).chunk_document("d1", "short text")
    assert len(chunks) == 1
    assert chunks[0].chunk_index == 0


def test_chunker_long_doc_overlap_correctness():
    text = "abcdefghijklmnopqrstuvwxyz"
    chunks = SlidingWindowChunker(chunk_size=10, overlap=3).chunk_document("abc", text)
    assert len(chunks) == 4
    assert chunks[0].text[-3:] == chunks[1].text[:3]


def test_chunker_rejects_bad_overlap():
    try:
        SlidingWindowChunker(chunk_size=10, overlap=10)
    except ValueError as exc:
        assert "overlap" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_embedding_fallback_is_deterministic(monkeypatch):
    monkeypatch.delenv("AZURE_OPENAI_KEY", raising=False)
    emb = EmbeddingGenerator(dimensions=32)
    a, b = asyncio.run(emb.embed(["deductible", "deductible"]))
    assert a == b
    assert emb.use_fallback


def test_vector_store_cosine_similarity_handcrafted():
    store = InMemoryFAISS()
    store.add([
        VectorRecord("x", [1.0, 0.0], "x", {"doc_id": "x"}),
        VectorRecord("y", [0.0, 1.0], "y", {"doc_id": "y"}),
    ])
    hits = store.search([1.0, 0.0], k=2)
    assert hits[0][1].id == "x"
    assert np.isclose(hits[0][0], 1.0)


def test_vector_store_filters_metadata():
    store = InMemoryFAISS()
    store.add([VectorRecord("a", [1, 0], "a", {"domain": "a"}), VectorRecord("b", [1, 0], "b", {"domain": "b"})])
    assert store.search([1, 0], filters={"domain": "b"})[0][1].id == "b"


def test_rag_roundtrip_top1_source_doc():
    docs = [
        {"id": "deductible-doc", "title": "Deductible", "text": "deductible member pays before benefits apply"},
        {"id": "coinsurance-doc", "title": "Coinsurance", "text": "coinsurance percentage share after deductible"},
        {"id": "fraud-doc", "title": "Fraud", "text": "fraud indicators duplicate billing suspicious provider"},
        {"id": "network-doc", "title": "Network", "text": "in network provider coverage"},
        {"id": "drug-doc", "title": "Drug", "text": "pharmacy ndc formulary drug"},
    ]
    indexer = RAGIndexer(chunker=SlidingWindowChunker(chunk_size=200, overlap=20), embeddings=EmbeddingGenerator(dimensions=64))
    asyncio.run(indexer.index_documents(docs))
    results = asyncio.run(RAGRetriever(store=indexer.store, embeddings=indexer.embeddings).search("duplicate billing fraud provider", k=1))
    assert results[0].id == "fraud-doc"


def test_indexer_stats_for_five_docs():
    docs = [{"id": f"d{i}", "title": f"doc {i}", "text": "policy text " * 20} for i in range(5)]
    indexer = RAGIndexer(chunker=SlidingWindowChunker(chunk_size=80, overlap=10))
    stats = asyncio.run(indexer.index_documents(docs))
    assert stats["documents"] == 5
    assert stats["chunks"] >= 5


def test_search_tool_returns_rag_metadata(client, agent_headers):
    result = call(client, agent_headers, "glossary", "search", {"query": "deductible member pays", "top_k": 3}).json()["result"]
    assert result["results"]
    meta = result["results"][0]["metadata"]
    assert {"source_doc", "chunk_index", "embedding_model"} <= set(meta)


def test_policy_search_still_has_source(client, agent_headers):
    result = call(client, agent_headers, "policies", "search", {"query": "in network provider coverage", "top_k": 2}).json()["result"]
    assert all("source" in item for item in result["results"])


def test_qa_tool_returns_answer_and_citation(client, agent_headers):
    result = call(client, agent_headers, "glossary", "qa", {"question": "What is a deductible?"}).json()["result"]
    assert result["answer"]
    assert len(result["citations"]) >= 1


def test_chat_tool_memory_across_three_turns(client, agent_headers):
    get_conversation_store().clear()
    turns = []
    for msg in ["Analyze claim MP-0001", "What rules applied?", "Summarize prior answer"]:
        turns.append(call(client, agent_headers, "claims", "chat", {"session_id": "s1", "message": msg}).json()["result"]["memory_turns"])
    assert turns == [2, 4, 6]


def test_chat_tool_returns_citations(client, agent_headers):
    result = call(client, agent_headers, "claims", "chat", {"session_id": "s2", "message": "deductible coverage"}).json()["result"]
    assert isinstance(result["citations"], list)


def test_llm_factory_defaults_mock(monkeypatch):
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    assert isinstance(get_llm_provider(), MockLLMProvider)


def test_llm_factory_selects_azure(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "azure_openai")
    assert isinstance(get_llm_provider(), AzureOpenAIProvider)


def test_mock_provider_chat_is_deterministic():
    provider = MockLLMProvider()
    first = asyncio.run(provider.chat_completion([{"role": "user", "content": "hello"}]))
    second = asyncio.run(provider.chat_completion([{"role": "user", "content": "hello"}]))
    assert first["content"] == second["content"]


def test_tracer_noop_when_otel_absent(monkeypatch):
    monkeypatch.delenv("OTEL_EXPORTER_OTLP_ENDPOINT", raising=False)
    tracer = get_tracer()
    with tracer.span("test", {"tool": "unit"}) as span:
        span.set_attribute("ok", True)
    assert not tracer.enabled


def test_discover_includes_phase3_tools(client, agent_headers):
    names = {t["name"] for t in client.post("/mcp/discover", headers=agent_headers).json()["tools"]}
    assert {"chat", "qa"} <= names


def test_analyze_includes_rag_source_when_enabled(client, agent_headers):
    result = call(client, agent_headers, "claims", "analyze", {"claim_id": "MP-0001", "domain": "medical_professional"}).json()["result"]
    assert result["rag_sources"]


def test_explain_uses_provider_and_keeps_claim_id(client, agent_headers):
    result = call(client, agent_headers, "claims", "explain", {"claim_id": "MP-0001", "decision": "allow", "rule_citations": [{"rule_id": "R1", "reason": "ok"}]}).json()["result"]
    assert "MP-0001" in result["explanation"]


def test_manifest_declares_chat_tool():
    import json
    from pathlib import Path
    data = json.loads((Path("agents") / "copilot_manifest.json").read_text())
    assert "chat" in json.dumps(data)
