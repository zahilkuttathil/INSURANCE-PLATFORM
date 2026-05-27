# MCP RAG Guide

## Index sources

The default indexer reads policy/reference documents from `domain/reference/`, claim fixtures from `domain/test_data/`, and built-in glossary/policy snippets exposed through `mcp.tools._domain_data.reference_documents()`.

## Reindex

```powershell
python -m mcp.rag.cli reindex
```

The CLI builds an in-process FAISS/NumPy index and prints document/chunk counts plus the embedding model. MCP tools lazily rebuild the same index on first query.

## Custom documents

Use `RAGIndexer.index_documents()` with dictionaries containing `id`, `title`, `text`, and optional metadata such as `source`, `persona`, or `domain`. When `AZURE_OPENAI_KEY` and `AZURE_OPENAI_ENDPOINT` are absent, deterministic hash embeddings are used for tests.
