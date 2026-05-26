# Insurance-Claims Application — Comprehensive Codebase Inventory

> **Generated for Low Level Design (LLD) Update**  
> **Application Version:** 0.3.0 (api_server.py)  
> **Voice Agent Version:** 1.0.0  

---

## Table of Contents

1. [Architecture Overview](#1-architecture-overview)
2. [API Server (`api_server.py`)](#2-api-server)
3. [Agents Folder (`agents/`)](#3-agents-folder)
4. [App Folder (`app/`)](#4-app-folder)
5. [Functions Folder (`functions/`)](#5-functions-folder)
6. [Frontend (`frontend/`)](#6-frontend)
7. [Voice Agent (`voice/`)](#7-voice-agent)
8. [Infrastructure (`infra/`)](#8-infrastructure)
9. [Scripts (`scripts/`)](#9-scripts)
10. [Configuration & Data Files](#10-configuration--data-files)
11. [Specs (`specs/`)](#11-specs)
12. [Tests (`tests/`)](#12-tests)
13. [Agent365 (`agent365/`)](#13-agent365)
14. [Data Flow Diagrams](#14-data-flow-diagrams)
15. [Database Schema Summary](#15-database-schema-summary)

---

## 1. Architecture Overview

### System Components

| Component | Technology | Deployment | Port |
|-----------|-----------|------------|------|
| API Server | Python FastAPI | Azure Container App (`api`) | 80 |
| Frontend | Next.js (TypeScript, Tailwind) | Azure Container App (`frontend`) | 3000 |
| Claims Function | Python Azure Functions v2 | Azure Container App (`claims-function`) | 80 |
| Voice Agent | Python FastAPI + Azure OpenAI Realtime | Azure Container App (`voice-agent`) | 8080 |

### Azure Services

| Service | SKU/Tier | Purpose |
|---------|----------|---------|
| Azure AI Services | S0 | Content Understanding (document extraction), AI Foundry host |
| Azure OpenAI | 5 deployments | LLM inference + embeddings |
| Azure Cosmos DB | Serverless | Claim document store (NoSQL) |
| Azure PostgreSQL Flexible Server | B1ms, v16 | Relational claims data, RAG vector store (pgvector) |
| Azure Blob Storage | Standard_RAGRS | Document/file storage |
| Azure Key Vault | Standard | Secret management |
| Azure Container Registry | Basic | Container image hosting |
| Azure Container Apps Environment | Consumption | Hosting all 4 container apps |
| Azure Event Grid | System Topic | Blob-created event routing |
| Azure Logic Apps | Consumption | Claims orchestration workflows |
| Azure Log Analytics | — | Centralized logging |
| Azure Application Insights | — | APM and telemetry |

### Model Deployments

| Deployment | Model | SKU | Capacity (TPM) |
|------------|-------|-----|-----------------|
| `gpt-4.1` | gpt-4.1 | GlobalStandard | 425K |
| `gpt-5-mini` | gpt-5-mini | GlobalStandard | 500K |
| `gpt-4.1-mini` | gpt-4.1-mini | GlobalStandard | 500K |
| `text-embedding-3-small` | text-embedding-3-small | GlobalStandard | 500K |
| `text-embedding-3-large` | text-embedding-3-large | GlobalStandard | 115K |

### Personas (5 Workbenches)

| Persona ID | Display Name | Color | Icon |
|------------|-------------|-------|------|
| `underwriting` | Life & Health Underwriting | Purple (#7c3aed) | Shield |
| `life_health_claims` | Life & Health Claims | Indigo (#6366f1) | Stethoscope |
| `automotive_claims` | Automotive Claims | Red (#dc2626) | Car |
| `property_casualty_claims` | Property Claims | Cyan (#0891b2) | Home |
| `mortgage` | Mortgage Underwriting | Emerald (#059669) | Home |

### Managed Identities (5 User-Assigned)

| Identity | Used By |
|----------|---------|
| `id-api` | API Container App |
| `id-frontend` | Frontend Container App |
| `id-func` | Claims Function Container App |
| `id-voice` | Voice Agent Container App |
| `id-deploy-script` | Deployment scripts |

### RBAC Role Assignments (~25)

AcrPull, Storage Blob Data Contributor/Owner, Storage Queue Data Contributor, Storage Account Contributor, Cognitive Services User/Contributor, Cognitive Services OpenAI User/Contributor, Key Vault Secrets User, Azure AI User/Owner/Developer/Project Manager/Account Owner — distributed across all 5 managed identities.

---

## 2. API Server

**File:** `api_server.py` (3,614 lines)  
**Framework:** FastAPI  
**Entry point:** `uvicorn.run(app, host="0.0.0.0", port=8000)`

### Complete Route Inventory

#### Health & Config
| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Health check (returns version 0.3.0) |
| GET | `/api/config/status` | Configuration validation |
| GET | `/api/health/database` | PostgreSQL health check |

#### Personas
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/personas` | List all personas |
| GET | `/api/personas/{persona_id}` | Get persona config |

#### Applications (Core CRUD + Processing)
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/applications` | List apps (filtered by persona query param) |
| POST | `/api/applications` | Create app with file upload |
| GET | `/api/applications/{app_id}` | Get application detail |
| DELETE | `/api/applications/{app_id}` | Delete application |
| GET | `/api/applications/{app_id}/files/{filename}` | Serve uploaded files |
| POST | `/api/applications/{app_id}/extract` | Content Understanding extraction (sync/background) |
| POST | `/api/applications/{app_id}/analyze` | LLM analysis (sync/background) |
| POST | `/api/applications/{app_id}/process` | Full extract+analyze pipeline (background) |
| POST | `/api/applications/{app_id}/reset-status` | Reset stuck processing status |
| POST | `/api/applications/{app_id}/risk-analysis` | Policy-based risk analysis |
| GET | `/api/applications/{app_id}/risk-analysis` | Get risk analysis results |

#### Ask IQ Chat
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/applications/{app_id}/chat` | Chat with RAG (persona-aware, glossary injection) |
| GET | `/api/applications/{app_id}/conversations` | List conversations |
| POST | `/api/applications/{app_id}/conversations` | Create conversation |
| GET | `/api/applications/{app_id}/conversations/{conv_id}` | Get conversation |
| DELETE | `/api/applications/{app_id}/conversations/{conv_id}` | Delete conversation |
| GET | `/api/conversations` | List all conversations cross-application |

#### Prompt Catalog
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/prompts/catalog` | List prompt catalog |
| GET | `/api/prompts/{prompt_id}` | Get prompt by ID |
| POST | `/api/prompts` | Create prompt |
| PUT | `/api/prompts/{prompt_id}` | Update prompt |
| DELETE | `/api/prompts/{prompt_id}` | Delete prompt |

#### Glossary Management
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/glossary` | List glossary terms (per-persona) |
| GET | `/api/glossary/{term_id}` | Get glossary term |
| POST | `/api/glossary` | Add glossary term |
| PUT | `/api/glossary/{term_id}` | Update glossary term |
| DELETE | `/api/glossary/{term_id}` | Delete glossary term |

#### Content Understanding Analyzers
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/analyzer` | List CU analyzers |
| POST | `/api/analyzer` | Create CU analyzer |
| DELETE | `/api/analyzer/{analyzer_id}` | Delete CU analyzer |
| GET | `/api/analyzer/schema` | Get analyzer schema |

#### Underwriting Policies
| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/policies` | List policies (persona-filtered) |
| GET | `/api/policies/{policy_id}` | Get policy by ID |
| GET | `/api/policies/category/{category}` | Get policies by category |
| POST | `/api/policies` | Create policy (triggers background RAG reindex) |
| PUT | `/api/policies/{policy_id}` | Update policy (triggers background RAG reindex) |
| DELETE | `/api/policies/{policy_id}` | Delete policy |

#### RAG Admin
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/admin/policies/reindex` | Reindex policies for persona |
| GET | `/api/admin/policies/index-stats` | Get RAG index statistics for persona |
| POST | `/api/admin/policies/{id}/reindex` | Reindex single policy |

#### Claims Policy Admin (Deprecated)
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/admin/claims-policies/reindex` | [DEPRECATED] Redirects to unified endpoint |
| GET | `/api/admin/claims-policies/index-stats` | [DEPRECATED] Redirects to unified endpoint |

#### Mortgage Endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/mortgage/analyze` | Analyze mortgage app against OSFI B-20 |
| POST | `/api/mortgage/upload` | Upload mortgage document |
| POST | `/api/mortgage/query` | Query mortgage policies via RAG |
| GET | `/api/mortgage/applications` | List mortgage applications |
| GET | `/api/mortgage/applications/{app_id}` | Get mortgage app with ratios/decision/findings |
| POST | `/api/mortgage/applications` | Create mortgage application |

#### General Chat
| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat` | General chat (multi-persona, loads policies as context) |

### Key Configuration

- **PERSONA_CHAT_CONFIG**: Maps 5 personas → role + context_type for Ask IQ chat
- **Background tasks**: Uses `asyncio.create_task` for extract/analyze/reindex
- **Conversation storage**: Disk-based JSON persistence
- **Glossary injection**: Glossary terms injected into chat system prompts

---

## 3. Agents Folder

### 3.1 Orchestrator (`agents/orchestrator.py`, 362 lines)

**8-step claim processing pipeline:**

1. `determine_submission_type()` — maps file extensions to types (image/pdf/document/spreadsheet)
2. Download blob from Azure Storage
3. Extract data via Azure AI Content Understanding
4. `classify_domain()` — keyword-based classification into 9 domains
5. Create Cosmos DB claim document via `ClaimDocumentStore`
6. Route decision — confidence ≥ 0.50 → specialty agent, else → human review
7. Specialty agent processing (or human review escalation)
8. Move blob to processed/rejected/review folder

**Factory:** `create_orchestrator()` initializes with PG pool, Cosmos store, Storage client

### 3.2 Classifier (`agents/classifier.py`, 200 lines)

- **Keyword-based** domain classification (no LLM dependency)
- **9 domains:** medical_professional, medical_institutional, dental, pharmacy, vision_medical, vision_benefit, reimbursement, life, property
- `determine_submission_type()` — extension → {image, pdf, document, spreadsheet, unknown}
- `select_extraction_tool()` — maps submission type to CU extraction method

### 3.3 Specialty Agents (`agents/specialty_agents.py`, 1,232 lines)

**BaseSpecialtyAgent (ABC):**
- `process()` — 8-step method: lookup policy → normalize → upsert policy → validate reference codes → evaluate rules → upsert service lines → upsert postgres → submit payment
- Decision mapping: `APPROVE` → auto-approved, `DENY` → auto-rejected, `REVIEW` → review-needed
- Auto payment when `AUTO_SUBMIT_FOR_PAYMENT=true`
- Reference code validation against: ICD-10-CM, CPT, HCPCS Level II, CDT, NDC
- Service line extraction from 10+ field name variants
- Code type auto-detection via regex (CPT=5 digits, CDT=D+4 digits, HCPCS=letter+4 digits, ICD10=A-Z+digit pattern)

**10 Concrete Agents:**

| Agent Class | Domain | Postgres Table | Key Normalized Fields |
|------------|--------|----------------|----------------------|
| `MedicalProfessionalAgent` | medical_professional | claims_medical_professional | diagnosis_codes, procedure_codes, claimed_amount, provider_in_network |
| `MedicalInstitutionalAgent` | medical_institutional | claims_medical_institutional | diagnosis_codes, procedure_codes, drg_covered, los_exceeds_threshold |
| `DentalAgent` | dental | claims_dental | procedure_codes (CDT), waiting_period_met, remaining_benefit |
| `PharmacyAgent` | pharmacy | claims_pharmacy | ndc_codes, on_formulary, prior_auth, quantity_exceeds_limit, refill_too_soon |
| `VisionMedicalAgent` | vision_medical | claims_vision_medical | diagnosis_codes, procedure_codes, exam_frequency_exceeded |
| `VisionBenefitAgent` | vision_benefit | claims_vision_benefit | procedure_codes, item_covered, exceeds_allowance |
| `ReimbursementAgent` | reimbursement | claims_reimbursement | receipt_present, service_eligible, currency_match, reimbursement_cap |
| `LifeClaimAgent` | life | claims_life | policy_active_at_death, in_contestability, cause_excluded, death_certificate, beneficiary_match |
| `PropertyClaimAgent` | property | claims_property | property_address, loss_date, loss_type, claim_type |
| *(auto_claims)* | — | — | Handled via `app/claims/` module (separate flow) |

**Agent Registry:** `AGENT_REGISTRY` dict maps both hyphenated and underscored domain keys → agent classes; `get_specialty_agent(domain, pg_pool)` factory

### 3.4 Rules Engine (`agents/rules_engine.py`, 692 lines)

- `ClaimRulesEngine.evaluate(domain, claim_data)` → `(decision, reasons[])`
- Decision priority: first DENY wins → any REVIEW → PARTIAL_APPROVAL → APPROVE
- Global confidence check: confidence < 0.75 → REVIEW
- `_check_condition()` — ~500 lines of pattern-matching for all 13 domain rule types
- Rules loaded from `agents/rules/` CSV files (13 files)

### 3.5 Cosmos Store (`agents/cosmos_store.py`, 300 lines)

- **Database:** `ClaimsDB`
- **Container:** `claimDocuments`
- `ClaimDocumentStore` class: CRUD + `query_by_status()`, `query_by_domain()`, `add_audit_entry()`
- `new_claim_document()` — canonical document structure with fields: id, transactionId, submissionType, detectedDomain, status, extractedData, decision, auditTrail, timestamps, etc.

### 3.6 Human Review Agent (`agents/human_review_agent.py`, 200 lines)

- `escalate(transaction_id, domain, reason, claim_data, claim_doc)` → inserts into `document_needs_attention` PG table + updates Cosmos status to `review-needed`
- `resolve(attention_id, resolution, reviewer, notes, original_decision)` → updates PG + Cosmos, auto-payment if approved

### 3.7 Payment Agent (`agents/payment_agent.py`, 279 lines)

- `submit_payment(transaction_id, domain, amount, payee, claim_data, claim_doc)` → idempotent insert into `payments` PG table
- Exports payment JSON to Azure Blob storage (`claims/payments/` prefix)
- Status tracking: pending → processing → completed/failed

### 3.8 Prompts (`agents/prompts.py`, 313 lines)

- System prompts for 11 agent types + orchestrator
- `DOMAIN_TO_AGENT_NAME` mapping (9 domains → agent display names)
- Each prompt instructs the agent on extraction format, decision criteria, and output structure

### 3.9 Foundry Agent (`agents/foundry_agent.py`, 378 lines)

- `FoundryClaimAgent` — wraps orchestrator flow as an Azure AI Foundry Prompt Agent
- 3 function tools: `process_blob_claim`, `check_claim_status`, `list_recent_claims`
- Uses Azure AI Projects SDK (`azure.ai.projects.aio`)

### 3.10 Foundry Runtime (`agents/foundry_runtime.py`, 157 lines)

- `FoundryRunExecutor` — manages Foundry Agent run lifecycle
- `RunHook` / `ToolHook` middleware interfaces for observability
- Tool call execution with automatic JSON serialization

### 3.11 Foundry Workflow Agent (`agents/foundry_workflow_agent.py`, 427 lines)

- `FoundryClaimsWorkflowAgent` — declarative workflow agent
- Creates per-specialty prompt agents (one per domain) via YAML workflow definition
- Used when `AGENT_BACKEND=foundry_workflow`

### 3.12 Agent Observability (`agents/agent_observability.py`, 78 lines)

- `create_foundry_hooks()` → logging hooks for Foundry agent runs
- `claim_processing_hook_factory()` → claims-specific telemetry

### 3.13 Claim Processing Runtime (`agents/claim_processing_runtime.py`, 188 lines)

- `run_claim_processing(blob_name, container)` — entry point for all backends
- Routes to `function` (local orchestrator), `foundry` (prompt agent), or `foundry_workflow` (declarative) based on `AGENT_BACKEND` env var
- Fallback chain: foundry_workflow → foundry → function

### 3.14 Function App (`agents/function_app.py`, 130 lines)

- Standalone Azure Functions v2 event trigger (alternative to container-based function)
- Event Grid trigger for `Microsoft.Storage.BlobCreated` on `claims` container
- Filters: prefix `incomingclaims/`, excludes `processed/`, `rejected/`, `review/`

### 3.15 Seed Scripts

| File | Lines | Purpose |
|------|-------|---------|
| `agents/seed_postgres.py` | 285 | Seeds 39 tables: schema DDL, 9 reference code CSVs, 13 rules CSVs, ~20 sample policies |
| `agents/seed_cosmos.py` | 318 | Seeds sample `claimDocuments` per domain |
| `agents/backfill_claim_policies_and_services.py` | 422 | Backfills policy master data and claim_service_lines rows |

### 3.16 Data Files (`agents/data/`, 9 CSVs)

| File | Content |
|------|---------|
| cdt_codes.csv | CDT dental procedure codes |
| cpt_codes.csv | CPT medical procedure codes |
| hcpcs_level_ii.csv | HCPCS Level II codes |
| icd10_cm.csv | ICD-10-CM diagnosis codes |
| icd10_pcs.csv | ICD-10-PCS procedure codes |
| life_claim_icd10.csv | Life claim ICD-10 codes |
| ncpdp_fields.csv | NCPDP pharmacy fields |
| ndc_codes.csv | NDC drug codes |
| revenue_codes.csv | Revenue codes |

### 3.17 Rules Files (`agents/rules/`, 13 CSVs)

auto_claims_rules, dental_rules, fsa_claim_rules, international_health_rules, life_claim_rules, medical_institutional_rules, medical_professional_rules, mortgage_rules, pharmacy_rules, property_claim_rules, reimbursement_rules, vision_benefit_rules, vision_medical_rules

---

## 4. App Folder

### 4.1 Config (`app/config.py`, 317 lines)

Settings dataclasses loaded from environment variables:
- `AppSettings`: storage_root, public_files_base_url
- `OpenAISettings`: endpoint, deployment, api_key, api_version
- `ContentUnderstandingSettings`: endpoint, analyzer_id, api_version (2025-11-01 GA)
- `RAGSettings`: embedding_model, embedding_dimensions, top_k, similarity_threshold, embedding_deployment
- `DatabaseSettings`: backend (file/postgresql), host, port, database, user, password, ssl_mode
- `Settings`: composite of all above
- `load_settings()` — singleton factory

### 4.2 Processing (`app/processing.py`, 887 lines)

- `run_content_understanding_for_files(files, settings, persona)` — routes files to doc/image/video CU analyzers
- `run_underwriting_prompts(extracted_fields, files, settings, persona)` — LLM analysis pipeline
- `detect_media_type(filename)` — MIME type detection for routing between analyzers

### 4.3 Storage (`app/storage.py`, 420 lines)

- `ApplicationMetadata` dataclass — core entity (id, persona, status, files, extracted_fields, llm_outputs, created_at)
- `StoredFile` dataclass — uploaded file reference
- `new_metadata()`, `save_metadata()`, `load_application()`, `list_applications()`, `delete_application()`
- File-system and PostgreSQL backend support

### 4.4 Content Understanding Client (`app/content_understanding_client.py`, 1,201 lines)

- Azure AI Content Understanding REST API client
- API version: `2025-11-01` (GA)
- Operations: create/list/delete analyzers, extract (sync), extract (async + poll)
- Retry logic with exponential backoff
- Supports Azure AD and API key authentication

### 4.5 OpenAI Client (`app/openai_client.py`)

- `chat_completion(messages, settings)` — wrapper for Azure OpenAI chat completions

### 4.6 Glossary (`app/glossary.py`)

- Persona-specific glossary management
- Supports CRUD operations on glossary terms
- Terms injected into Ask IQ chat prompts

### 4.7 Utilities & Other

| File | Purpose |
|------|---------|
| `app/utils.py` | Logging setup, common utilities |
| `app/personas.py` | Persona configuration definitions |
| `app/prompts.py` | LLM prompt templates for underwriting analysis |
| `app/underwriting_policies.py` | Policy CRUD (file-based + PostgreSQL) |
| `app/large_document_processor.py` | Handles large documents via chunking |

### 4.8 Claims Module (`app/claims/`)

| File | Lines | Purpose |
|------|-------|---------|
| `api.py` | 1,251 | Automotive Claims API Router (`/api/claims`) — file-based fallback assessment generation |
| `lh_api.py` | 1,426 | Life & Health Claims API Router (`/api/lh-claims`) — Cosmos-backed claim list/detail, human review, payment management, PG claims queries, reference code & rules management |
| `property_api.py` | 1,513 | Property Claims API Router (`/api/property-claims`) — mirrors lh_api.py structure with property-specific tables |
| `engine.py` | 972 | `ClaimsPolicyEngine` — automotive claims evaluation with dataclasses: PolicyCitation, DamageAssessment (severity, repair_cost_range, frame_inspection, total_loss), LiabilityAssessment (fault_percentage, subrogation_potential), FraudAssessment (siu_referral, examination_under_oath), PayoutAssessment |
| `policies.py` | 294 | `ClaimsPolicyLoader` — loads automotive claims policies from JSON; dataclasses: ClaimsPolicy, PolicyCriterion, ModifyingFactor |
| `chunker.py` | 290 | `ClaimsPolicyChunker` — splits automotive claims policies into chunks (policy_header, criteria, modifying_factor, reference) |
| `indexer.py` | 415 | `ClaimsPolicyIndexer` — orchestrates: load policies → chunk → embed → store in PostgreSQL `claim_policy_chunks` table |
| `search.py` | 473 | `ClaimsPolicySearchService` — semantic search over automotive claims policy chunks with vector similarity (cosine distance), filtering, hybrid search |

**Pydantic Models (shared across lh_api/property_api):**
ClaimSummary, ClaimDetail, PGClaimSummary, PaginatedPGClaimsResponse, HumanReviewItem, ResolveRequest, SubmitPaymentsRequest, UpdateClaimStatusRequest, PaymentRecord, ReferenceCode, ClaimRule

### 4.9 RAG Module (`app/rag/`)

| File | Lines | Purpose |
|------|-------|---------|
| `service.py` | 403 | `RAGService` — persona-aware orchestrator: category inference → semantic/hybrid search → context assembly → fallback. `RAGQueryResult` dataclass with latency metrics |
| `search.py` | 505 | `PolicySearchService` — generic semantic search over policy chunks with vector similarity, filtered search, hybrid search, intelligent search with category inference |
| `embeddings.py` | 295 | `EmbeddingService` — Azure OpenAI embeddings (text-embedding-3-small, 1536 dims). Supports batch (100 max), retry with backoff, Azure AD and API key auth |
| `context.py` | 366 | `RAGContextBuilder` — assembles search results into LLM-ready context with token budget management (tiktoken), citation tracking, persona-aware headers |
| `inference.py` | 502 | `CategoryInference` — keyword-based category inference from queries. Categories: cardiovascular, metabolic, endocrine, respiratory, oncology, musculoskeletal, neurological, renal, hepatic, mental_health, substance_use, lifestyle |
| `chunker.py` | — | `PolicyChunker` — splits policies into chunks (policy_header, criteria, modifying_factor, reference, description) |
| `indexer.py` | — | Policy indexing pipeline |
| `unified_indexer.py` | 769 | `UnifiedPolicyIndexer` — single parameterized indexer for ALL personas. `PERSONA_CONFIG` maps 6 persona keys to policy files + table names |
| `persona_indexer.py` | 55 | Re-exports from `unified_indexer.py` for backwards compatibility |
| `persona_search.py` | — | Persona-specific search routing |
| `repository.py` | — | Generic chunk repository |
| `router.py` | — | Search routing logic |

**PERSONA_CONFIG (unified_indexer):**

| Persona | Policies File | Table |
|---------|--------------|-------|
| underwriting | life-health-underwriting-policies.json | policy_chunks |
| life_health_claims | life-health-claims-policies.json | health_claims_policy_chunks |
| automotive_claims | automotive-claims-policies.json | claim_policy_chunks |
| property_casualty_claims | property-casualty-claims-policies.json | pc_claims_policy_chunks |
| mortgage_underwriting | mortgage-underwriting-policies.json | mortgage_policy_chunks |
| mortgage (alias) | mortgage-underwriting-policies.json | mortgage_policy_chunks |

### 4.10 Mortgage Module (`app/mortgage/`)

| File | Lines | Purpose |
|------|-------|---------|
| `calculator.py` | 386 | `MortgageCalculator` — OSFI B-20 compliant calculations: monthly payment (amortization formula), GDS ratio, TDS ratio, LTV ratio. Income haircuts: salary=100%, commission/bonus/overtime/rental=50%. Condo fee factor=50% |
| `policy_engine.py` | 527 | `MortgagePolicyEvaluator` — evaluates against OSFI B-20 rules. `Finding` dataclass (rule_id, severity, category, message, evidence, remediation, rag_citations). `RecommendationEngine` → Decision (APPROVE/REFER/DECLINE). Constants: GDS_LIMIT=39%, TDS_LIMIT=44%, LTV_CONVENTIONAL_MAX=80%, LTV_INSURED_MAX=95%, MQR_FLOOR=5.25%, MQR_BUFFER=2.0% |
| `processor.py` | 327 | `MortgageDocProcessor` — Canadian mortgage document processing. Field mappings: T4_FIELDS, PAYSTUB_FIELDS, EMPLOYMENT_LETTER_FIELDS |
| `router.py` | 115 | `MortgageDocRouter` — routes doc types (income/property/financial/application) to CU analyzers. Validates file types (.pdf, .jpg, .png, .tiff) |
| `risk_analysis.py` | — | Risk analysis module |
| `aggregator.py` | — | Data aggregation |
| `constants.py` | — | Constants and thresholds |
| `doc_classifier.py` | — | Document type classification |
| `provenance.py` | — | Data provenance tracking |
| `storage.py` | — | Mortgage-specific storage |
| `stress_test.py` | — | Stress test calculations |
| `extractors/` | — | Field extractors sub-module |
| `rag/` | — | Mortgage-specific RAG sub-module |

### 4.11 Multimodal Module (`app/multimodal/`)

| File | Lines | Purpose |
|------|-------|---------|
| `processor.py` | 427 | `MultimodalProcessor` — parallel processing of docs/images/videos for automotive claims. `ProcessingStatus` enum, `FileInfo`/`ProcessingResult`/`BatchResult` dataclasses. Routes via `AnalyzerRouter` to CU |
| `aggregator.py` | — | Result aggregation |
| `mime_detector.py` | — | MIME type detection |
| `repository.py` | — | Storage repository |
| `router.py` | — | Analyzer routing |
| `extractors/` | — | Media-type specific extractors |

### 4.12 Database Module (`app/database/`)

| File | Lines | Purpose |
|------|-------|---------|
| `pool.py` | 46 | asyncpg connection pool singleton with pgvector codec registration. `init_pool()`, `get_pool()`, `close_pool()` |
| `settings.py` | — | Database settings |

### 4.13 Storage Providers (`app/storage_providers/`)

Abstraction layer for different storage backends (file system, Azure Blob, etc.)

---

## 5. Functions Folder

**File:** `functions/function_app.py` (383 lines)

Azure Functions v2 programming model, deployed as Container App (not traditional App Service).

### Function Endpoints

| Function | Trigger | Path | Purpose |
|----------|---------|------|---------|
| `process_claim` | HTTP POST | `/api/process_claim` | Process claim from Logic App (L&H domains) |
| `process_property_claim` | HTTP POST | `/api/process_property_claim` | Process property claim from Logic App |
| *(blob trigger)* | *(DISABLED)* | — | Commented out to prevent double-processing with Event Grid |

### Key Behaviors
- Reads `AGENT_BACKEND` from `app_runtime_settings` PostgreSQL table (per-domain override supported)
- Routes to `run_claim_processing()` from `agents/claim_processing_runtime.py`
- Returns structured JSON: `{transaction_id, domain, decision, status, reason}`

---

## 6. Frontend

**Framework:** Next.js (TypeScript), Tailwind CSS, lucide-react icons  
**Package manager:** pnpm

### Page Routes

| Path | Page Component | Purpose |
|------|---------------|---------|
| `/` | `page.tsx` | Landing / default persona workbench |
| `/claims` | `claims/page.tsx` | Automotive Claims workbench |
| `/lh-claims` | `lh-claims/page.tsx` | Life & Health Claims workbench |
| `/property-claims` | `property-claims/page.tsx` | Property & Casualty Claims workbench |
| `/admin` | `admin/page.tsx` | Admin panel |
| `/[...slug]` | Catch-all | Dynamic routing |

### Component Inventory (30+ components)

**Claims Components (18):**
AutomotiveClaimsOverview, ClaimDetailPanel, ClaimsQueueSidebar, ClaimsSummary, DamageViewer, EligibilityPanel, EvidenceGallery, LifeHealthClaimsOverview, MedicalRecordsPanel, PDFViewer, PolicySearchResults, PropertyCasualtyClaimsOverview, PropertyClaimDetailPanel, PropertyClaimsQueueSidebar, VideoTimeline, plus modal components

**Mortgage Components (8):**
CalculationsPanel, DataWorksheet, DecisionFooter, EvidencePanel, MortgageWorkbench, PolicyChecksPanel, RiskPanel

**Other Component Groups:**
- `chat/` — Ask IQ chat interface
- `auth/` — Authentication components
- Top-level: ApplicationCard, ApplicationStatusBadge, ConfidenceIndicator, ExtractionResults, FilePreview, FileUploader, Header, LLMResults, Loading, MarkdownRenderer, PersonaSelector, PromptEditor, Sidebar, TabPanel

### Library Files (`frontend/src/lib/`)

| File | Lines | Purpose |
|------|-------|---------|
| `api.ts` | 1,847 | TypeScript API client wrapping ALL backend endpoints. `APIError` class, `apiFetch()` wrapper |
| `types.ts` | 457 | TypeScript interfaces: Persona, StoredFile, ConfidenceSummary, ExtractedField, MarkdownPage, ParsedOutput, SubsectionOutput, LLMOutputs |
| `personas.ts` | 118 | 5 PersonaIds with PersonaConfig (colors, icons, descriptions) |
| `PersonaContext.tsx` | — | React context for persona state |
| `auth.ts` | — | Authentication utilities |
| `appInsights.ts` | — | Application Insights integration |
| `consoleInterceptor.ts` | — | Console logging interception |
| `utils.ts` | — | General utilities |

---

## 7. Voice Agent

**File:** `voice/main.py` (1,015 lines)  
**Framework:** FastAPI + Azure OpenAI Realtime API  
**Model:** `gpt-4o-realtime-preview`

### Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Serve voice agent UI (static HTML) |
| GET | `/health` | Health check |
| WebSocket | `/ws/voice` | Real-time voice conversation |
| GET | `/api/sessions` | List recent voice sessions |
| GET | `/api/sessions/{session_id}/transcript` | Get session transcript |
| GET | `/api/upload/validate` | Validate document upload token |

### Tools (5 function tools for Realtime API)

| Tool | Purpose |
|------|---------|
| `verify_caller` | Policy lookup + name match verification |
| `check_claim_status` | Searches ALL domain claims tables by policy_id |
| `submit_voice_claim` | Inserts claim with `VOICE-` prefix into domain table |
| `send_document_upload_link` | Generates secure token, sends SMS via Azure Communication Services |
| `get_policy_details` | Returns full policy details from `claim_policies` table |

### Database Tables (Voice-specific)

| Table | Purpose |
|-------|---------|
| `voice_sessions` | Session tracking (session_id, caller_phone, policy_id, verified, agent_state, timestamps) |
| `voice_transcripts` | Transcript storage (session_id, role, content, timestamp) |
| `voice_document_tokens` | Secure upload tokens (token, session_id, policy_id, claim_id, expires_at, used) |

### Architecture

- `RealtimeVoiceSession` class — bidirectional WebSocket relay between browser and Azure OpenAI Realtime API
- Session config: modalities=[text, audio], voice=alloy, VAD threshold=0.5, silence=500ms
- Audio format: pcm16 (input and output)
- Transcription: Whisper-1 for input audio
- Tool call handling: intercepts `response.function_call_arguments.done`, executes tool, sends result back

### Conversation Flow (System Prompt)
1. Greeting → 2. Caller verification (name + policy lookup) → 3. Request handling (status check / new claim / document upload / policy details)

---

## 8. Infrastructure

### Files

| File | Lines | Purpose |
|------|-------|---------|
| `infra/main.bicep` | 200 | Entry point for `azd provision`. Subscription scope. Parameters: environmentName, location, postgresAdminPassword, agentBackend |
| `infra/resources.bicep` | 1,335 | All Azure resources (14 numbered sections) |
| `infra/claims.logicapp.bicep` | — | Logic App for L&H claims orchestration |
| `infra/claims.property.logicapp.bicep` | — | Logic App for property claims orchestration |

### Resource Sections (resources.bicep)

| # | Resources |
|---|-----------|
| 1 | Log Analytics Workspace |
| 2 | Application Insights |
| 3 | Azure Container Registry (Basic) |
| 4 | Storage Account (Standard_RAGRS) + `claims` container |
| 5 | 5 User-Assigned Managed Identities |
| 6a | Azure AI Services (S0) |
| 6b | Azure AI Foundry Project (CognitiveServices kind) |
| 7 | 5 Model Deployments (gpt-4.1, gpt-5-mini, text-embedding-3-small, gpt-4.1-mini, text-embedding-3-large) |
| 8 | Cosmos DB (Serverless, Session consistency, composite indexes) |
| 9 | Key Vault (4 secrets: postgresql-password, appinsights-connection-string, ai-services-key, storage-account-key) |
| 10 | PostgreSQL Flexible Server (B1ms, v16, pgvector extension) |
| 11 | Container Apps Environment + 4 Container Apps |
| 12 | Event Grid System Topic (storage blob events) |
| 13 | 2 Logic Apps (claims + property claims) |
| 14 | RBAC role assignments (~25) + Cosmos SQL role assignments (2) |

### Container Apps

| App | Image | CPU/Memory | Port | Probes |
|-----|-------|------------|------|--------|
| `api` | `{acr}/api:latest` | 0.5 / 1Gi | 80 | /health |
| `frontend` | `{acr}/frontend:latest` | 0.5 / 1Gi | 3000 | / |
| `claims-function` | `{acr}/claims-function:latest` | 1.0 / 2Gi | 80 | /api/health |
| `voice-agent` | `{acr}/voice-agent:latest` | 0.5 / 1Gi | 8080 | /health |

### Cosmos DB Configuration

- **Database:** `ClaimsDB`
- **Container:** `claimDocuments` (partition key: `/detectedDomain`)
- **Consistency:** Session
- **Composite indexes:**
  - `status` (ASC) + `createdAt` (DESC)
  - `detectedDomain` (ASC) + `createdAt` (DESC)

### Logic Apps (2)

| Logic App | Trigger | Function Called | Blob Prefix |
|-----------|---------|----------------|-------------|
| Claims Orchestrator | BlobCreated on `incomingclaims/` | `process_claim` | `incomingclaims/` |
| Property Claims | BlobCreated on `incomingpropertyclaims/` | `process_property_claim` | `incomingpropertyclaims/` |

### `azure.yaml` (azd configuration)

4 services defined: api, frontend, claims-function, voice-agent  
Lifecycle hooks: `preprovision.ps1`, `postprovision.ps1`, `package_function.ps1`, `postdeploy.ps1`

---

## 9. Scripts

### Deployment Lifecycle Scripts

| Script | Purpose |
|--------|---------|
| `scripts/preprovision.ps1` | Pre-provision setup |
| `scripts/postprovision.ps1` | Post-provision configuration |
| `scripts/postdeploy.ps1` (261 lines) | Post-deploy hook: (1) Create CU analyzers, (2) Seed PostgreSQL, (3) Register Foundry agents, (4) Register workflow agents, (5) Backfill Event Grid, (6) Smoke checks |
| `scripts/package_function.ps1` | Package Azure Functions for deployment |

### Setup Scripts

| Script | Purpose |
|--------|---------|
| `setup_all_analyzers.py` | Creates all Content Understanding custom analyzers (idempotent) |
| `setup_automotive_analyzers.py` | Automotive-specific CU analyzers |
| `setup_life_health_analyzer.py` | L&H-specific CU analyzer |
| `setup_mortgage_analyzers.py` | Mortgage-specific CU analyzers |
| `setup_content_understanding.py` | General CU setup |
| `setup_foundry_agents.py` | Register Azure AI Foundry prompt agents |
| `rebuild_foundry_workflow_agents.py` | Register Foundry declarative workflow agents |
| `setup_postgresql_rag.py` | Initialize PostgreSQL RAG tables and indexes |
| `setup_entra_frontend_auth.ps1` | Configure Entra ID auth for frontend |

### Data Scripts

| Script | Purpose |
|--------|---------|
| `seed_expanded_policies.py` | Seed expanded policy sets |
| `index_policies.py` | Index underwriting policies for RAG |
| `index_claims_policies.py` | Index automotive claims policies for RAG |
| `index_mortgage_policies.py` | Index mortgage policies for RAG |

### Operational Scripts

| Script | Purpose |
|--------|---------|
| `smoke_claims_endpoints.ps1` | Smoke test all claims API endpoints |
| `replay_failed_logicapp_runs.ps1` | Replay failed Logic App runs |
| `reprocess_claims.ps1` | Reprocess failed claims |
| `batch_process_aps.py` | Batch process APS documents |
| `generate_test_claims.py` | Generate test claim data |
| `transform_review_csv.py` | Transform review data to CSV |
| `generate_agent365_manifests.py` | Generate Agent365 manifest files |
| `bootstrap_new_subscription.ps1` | Bootstrap a new Azure subscription |

### Runtime Scripts

| Script | Purpose |
|--------|---------|
| `startup.sh` | Container startup script |
| `run_frontend.sh` / `run_frontend.bat` | Run frontend locally |
| `set_webapp_settings.sh` | Configure web app settings |
| `setup_automotive_claims.ps1` | Set up automotive claims environment |
| `setup_mortgage_underwriting.ps1` | Set up mortgage environment |

---

## 10. Configuration & Data Files

### Root Configuration

| File | Purpose |
|------|---------|
| `pyproject.toml` | Python project metadata |
| `requirements.txt` | Python dependencies |
| `Dockerfile` | API server container image |
| `frontend/Dockerfile` | Frontend container image |
| `azure.yaml` | azd service definitions + lifecycle hooks |

### Prompt & Policy Files (`prompts/`)

| File | Purpose |
|------|---------|
| `prompts.json` | LLM prompt templates for underwriting analysis |
| `automotive-claims-policies.json` | Automotive claims evaluation policies |
| `life-health-claims-policies.json` | L&H claims processing policies |
| `life-health-underwriting-policies.json` | L&H underwriting policies |
| `property-casualty-claims-policies.json` | P&C claims policies |
| `mortgage-underwriting-policies.json` | OSFI B-20 mortgage policies |
| `glossary.json` | Domain glossary terms |
| `large-document-prompts.json` | Prompts for large document handling |
| `risk-analysis-prompts.json` | Risk analysis prompt templates |

### Other Data Files

| File | Purpose |
|------|---------|
| `eg_subs.json` | Example subscription data |
| `la_def.json` | Logic App definition |
| `la_run.json` | Logic App run data |
| `la_state.txt` / `logic_app_state.txt` | Logic App state snapshots |
| `seed_sync.py` | Sync seeding utility |
| `tmp_property_workflow_patch.json` | Property workflow patch data |
| `tmp_workflow.yaml` | Temporary workflow definition |
| `claimsDB.session.sql` / `hack.session.sql` | SQL session files |

---

## 11. Specs

7 specification directories documenting feature designs:

| Spec | Topic |
|------|-------|
| `003-azure-blob-storage-integration` | Blob storage integration design |
| `004-underwriting-policy-integration` | Underwriting policy RAG integration |
| `006-azure-postgresql-rag-integration` | PostgreSQL RAG vector store design |
| `007-automotive-claims-multimodal` | Multimodal automotive claims processing |
| `008-mortgage-underwriting` | Canadian mortgage underwriting |
| `009-glossary-feature` | Glossary feature design |
| `009-large-document-processing` | Large document handling |

---

## 12. Tests

### Test Organization

Tests organized by persona and phase:

| Directory | Phases | Focus |
|-----------|--------|-------|
| `auto_claims/` | Phases 1-9 | Automotive claims end-to-end |
| `mortgage/` | Phases 1-11 | Mortgage underwriting end-to-end |
| `glossary/` | Phases 1-5 | Glossary feature |

### Additional Test Files

| File | Purpose |
|------|---------|
| `test_config.py` | Configuration tests |
| `test_phase3_search.py` | RAG search tests |
| `test_phase4_chat.py` | Chat/Ask IQ tests |
| `test_postgresql_rag.py` | PostgreSQL RAG integration tests |
| `fixtures/` | Test fixture data |

---

## 13. Agent365

### Overview

Agent365 manifests for Microsoft 365 Copilot agent integration.

### Manifest Directory (`agent365/manifests/`)

10 agent manifests + zip packages + `index.json`:

| Agent Manifest | Description |
|---------------|-------------|
| `claim-orchestrator` | Main claims orchestrator agent |
| `dental-claims-agent` | Dental claims processing |
| `human-review-agent` | Human review workflow |
| `life-claims-agent` | Life claims processing |
| `medical-institutional-agent` | Medical institutional claims |
| `medical-professional-agent` | Medical professional claims |
| `pharmacy-claims-agent` | Pharmacy claims processing |
| `reimbursement-agent` | Reimbursement claims |
| `vision-benefit-agent` | Vision benefit claims |
| `vision-medical-agent` | Vision medical claims |

**Blueprint:** `agent365/blueprint-map.example.json` — example blueprint mapping

---

## 14. Data Flow Diagrams

### Claims Processing Flow (Event-Driven)

```
Azure Blob Storage (incomingclaims/)
    → Event Grid (BlobCreated)
        → Logic App (claims orchestrator)
            → Claims Function (POST /api/process_claim)
                → claim_processing_runtime.run_claim_processing()
                    → [function|foundry|foundry_workflow] backend
                        → Orchestrator.process()
                            1. determine_submission_type()
                            2. Download blob
                            3. Content Understanding extraction
                            4. Classifier.classify_domain() [9 domains]
                            5. Cosmos DB document creation
                            6. Confidence check (≥0.50)
                            7a. SpecialtyAgent.process()
                                → Validate reference codes (ICD/CPT/NDC)
                                → Rules engine evaluation
                                → PostgreSQL upsert
                                → Auto-payment (if approved + AUTO_SUBMIT=true)
                            7b. HumanReviewAgent.escalate()
                            8. Move blob to processed/rejected/review
```

### Ask IQ Chat Flow

```
POST /api/applications/{app_id}/chat
    → Load persona config (PERSONA_CHAT_CONFIG)
    → Load glossary terms for persona
    → RAGService.query() [persona-aware]
        → CategoryInference (keyword-based)
        → PolicySearchService.semantic_search() [pgvector cosine]
        → RAGContextBuilder.build() [token budget, citations]
    → Build system prompt (role + RAG context + glossary + application data)
    → Azure OpenAI chat completion
    → Save conversation history (disk-based JSON)
    → Return response with citations
```

### Mortgage Analysis Flow

```
POST /api/mortgage/analyze
    → Validate borrower/income/property/loan data
    → MortgageCalculator.compute_mortgage_payment()
    → Calculate GDS, TDS, LTV ratios
    → MortgagePolicyEvaluator.evaluate_all() [OSFI B-20]
    → RecommendationEngine.generate_recommendation()
    → Return: ratios, decision (APPROVE/REFER/DECLINE), findings, conditions
```

### Voice Agent Flow

```
Browser WebSocket → /ws/voice
    → RealtimeVoiceSession.start()
        → Azure OpenAI Realtime API (wss://)
        → Bidirectional audio relay
        → Tool calls intercepted:
            verify_caller → claim_policies table lookup
            check_claim_status → all 13 domain tables search
            submit_voice_claim → domain table insert (VOICE- prefix)
            send_document_upload_link → token generation + SMS via ACS
            get_policy_details → full policy lookup
        → Transcripts stored in voice_transcripts table
```

---

## 15. Database Schema Summary

### PostgreSQL (39 tables)

**Core Tables (3):**
- `claim_policies` — policy master data (policy_id PK, member_id, coverage, benefits)
- `claim_service_lines` — itemized service lines per claim
- `payments` — payment records

**Domain Claims Tables (13):**
claims_medical_professional, claims_medical_institutional, claims_dental, claims_pharmacy, claims_vision_medical, claims_vision_benefit, claims_reimbursement, claims_life, claims_property, claims_auto, claims_fsa, claims_international_health, claims_mortgage

**Reference Code Tables (10):**
cpt_codes, cdt_codes, hcpcs_level_ii, icd10_cm, icd10_pcs, life_claim_icd10, ncpdp_fields, ndc_codes, revenue_codes, app_runtime_settings

**Domain Rules Tables (13):**
auto_claims_rules, dental_rules, fsa_claim_rules, international_health_rules, life_claim_rules, medical_institutional_rules, medical_professional_rules, mortgage_rules, pharmacy_rules, property_claim_rules, reimbursement_rules, vision_benefit_rules, vision_medical_rules

**Human Review (1):**
document_needs_attention

**RAG Vector Tables (5 — one per persona):**
policy_chunks, health_claims_policy_chunks, claim_policy_chunks, pc_claims_policy_chunks, mortgage_policy_chunks  
*(All use pgvector with 1536-dimension embeddings)*

**Voice Agent Tables (3):**
voice_sessions, voice_transcripts, voice_document_tokens

### Cosmos DB

- **Database:** `ClaimsDB`
- **Container:** `claimDocuments` (partition key: `/detectedDomain`)
- **Document structure:** id, transactionId, submissionType, detectedDomain, status, extractedData, decision, decisionReason, confidenceScore, auditTrail[], createdAt, updatedAt

---

*End of Codebase Inventory*
