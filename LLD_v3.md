# Agentic Insurance Platform – Low Level Design (Consolidated v3)

> **Single-source-of-truth Low Level Design** for the Insurance Claims & Underwriting platform.
>
> **v3 Revision** — Consolidates v2 (Payments flow) and adds: five-persona workbench architecture, Voice Agent (Azure OpenAI Realtime), Property & Casualty claims, Automotive claims multimodal module, Mortgage underwriting (OSFI B-20), RAG-augmented Ask IQ chat, Azure AI Foundry agent backends, Agent365 / M365 Copilot integration, expanded 13-domain rules engine, reference-code validation, Content Understanding 8-analyzer suite, glossary & prompt catalog, comprehensive Bicep infrastructure (4 Container Apps, 2 Logic Apps), and full database schema (39+ PostgreSQL tables, Cosmos DB, pgvector).

---

## Table of Contents

1. [Objective (Platform Scope)](#1-objective-platform-scope)
2. [Architecture Overview](#2-architecture-overview)
3. [Persona Workbenches](#3-persona-workbenches)
4. [User Interface](#4-user-interface)
5. [Voice Agent](#5-voice-agent)
6. [Storage Layout](#6-storage-layout)
7. [Eventing and Triggering](#7-eventing-and-triggering)
8. [Canonical Transaction Identity](#8-canonical-transaction-identity)
9. [Cosmos DB claimDocument](#9-cosmos-db-claimdocument)
10. [PostgreSQL Operational Store](#10-postgresql-operational-store)
11. [Agents](#11-agents)
12. [Rules Engine](#12-rules-engine)
13. [Reference Code Validation](#13-reference-code-validation)
14. [Extraction & Content Understanding](#14-extraction--content-understanding)
15. [RAG System (Ask IQ)](#15-rag-system-ask-iq)
16. [Mortgage Underwriting Module](#16-mortgage-underwriting-module)
17. [Automotive Claims Multimodal Module](#17-automotive-claims-multimodal-module)
18. [Payments Flow](#18-payments-flow)
19. [Azure AI Foundry Integration](#19-azure-ai-foundry-integration)
20. [Agent365 / M365 Copilot Agents](#20-agent365--m365-copilot-agents)
21. [Glossary & Prompt Catalog](#21-glossary--prompt-catalog)
22. [Observability & Telemetry](#22-observability--telemetry)
23. [Idempotency and Failure Handling](#23-idempotency-and-failure-handling)
24. [Security](#24-security)
25. [Infrastructure & Deployment](#25-infrastructure--deployment)
26. [Configuration & Settings](#26-configuration--settings)
27. [API Surface](#27-api-surface)
28. [Data Flow Diagrams](#28-data-flow-diagrams)
29. [Acceptance Criteria](#29-acceptance-criteria)

---

## 1. Objective (Platform Scope)

The platform is a multi-persona, agentic insurance workbench that handles:

| Capability | Status |
|-----------|--------|
| Life & Health (L&H) claims processing (8 domains) | **Implemented** |
| Property & Casualty claims processing | **Implemented** |
| Automotive claims processing (multimodal) | **Implemented** |
| Mortgage underwriting (OSFI B-20) | **Implemented** |
| Life & Health underwriting analysis | **Implemented** |
| Voice-based claim submission & status inquiry | **Implemented** |
| RAG-augmented policy chat (Ask IQ) | **Implemented** |
| Payments pipeline (post-approval) | **Implemented** |
| Agent365 / M365 Copilot integration | **Implemented** |

When a new file arrives in Azure Storage under `incomingclaims/` or `incomingpropertyclaims/`, the AI Orchestrator starts automatically via Event Grid → Logic App → Azure Function. The system classifies the claim domain, extracts maximum usable data via Azure AI Content Understanding, persists a canonical `claimDocument` in Cosmos DB, routes to exactly one specialty agent, persists normalized operational data in PostgreSQL, applies deterministic rules (253 rules across 13 domains), and decides one of: **auto-approved**, **auto-rejected**, or **review-needed**.

If `confidenceScore < 0.75` or extraction / validation signals conflict, the claim routes to Human Review and the file moves to `claims/DocumentNeedsAttention/`.

After a claim reaches an **Approved** outcome (auto-approved or human-approved), the system optionally submits the approved claim summary to a Payments pipeline (external target + internal record + storage export), controlled by the `AUTO_SUBMIT_FOR_PAYMENT` configuration setting.

---

## 2. Architecture Overview

### 2.1 System Components

| Component | Technology | Container App | Port | Image |
|-----------|-----------|---------------|------|-------|
| API Server | Python FastAPI (3,600+ lines) | `api` | 80 | `{acr}/insurance-claims/api-claims-hack` |
| Frontend | Next.js / TypeScript / Tailwind | `frontend` | 3000 | `{acr}/insurance-claims/frontend-claims-hack` |
| Claims Function | Python Azure Functions v2 | `claims-function` | 80 | `{acr}/insurance-claims/claims-function-claims-hack` |
| Voice Agent | Python FastAPI + Azure OpenAI Realtime | `voice-agent` | 8080 | `{acr}/insurance-claims/voice-agent-claims-hack` |

### 2.2 Azure Services

| Service | SKU / Tier | Purpose |
|---------|-----------|---------|
| Azure AI Services | S0 | Content Understanding (document extraction), AI Foundry host |
| Azure OpenAI | 5 model deployments | LLM inference + vector embeddings |
| Azure Cosmos DB | Serverless | Canonical claim document store (NoSQL) |
| Azure PostgreSQL Flexible Server | B1ms, v16, `pgvector` + `pgcrypto` | Relational claims data, RAG vector store |
| Azure Blob Storage | Standard_RAGRS | Document / file storage |
| Azure Key Vault | Standard | Secret management (4 secrets) |
| Azure Container Registry | Basic | Container image hosting |
| Azure Container Apps Environment | Consumption | Hosting all 4 container apps |
| Azure Event Grid | System Topic | Blob-created event routing |
| Azure Logic Apps (×2) | Consumption | Claims orchestration workflows (L&H + Property) |
| Azure Communication Services | — | SMS for voice agent document upload links |
| Azure Log Analytics | — | Centralized logging |
| Azure Application Insights | — | APM and distributed tracing |

### 2.3 Model Deployments

| Deployment Name | Model | SKU | Capacity (TPM) | Used By |
|----------------|-------|-----|-----------------|---------|
| `gpt-4.1` | gpt-4.1 | GlobalStandard | 425K | Claims extraction, analysis, Foundry agents |
| `gpt-5-mini` | gpt-5-mini | GlobalStandard | 500K | Chat completions, lightweight analysis |
| `gpt-4.1-mini` | gpt-4.1-mini | GlobalStandard | 500K | Cost-optimized analysis |
| `text-embedding-3-small` | text-embedding-3-small | GlobalStandard | 500K | RAG policy embeddings (1536 dims) |
| `text-embedding-3-large` | text-embedding-3-large | GlobalStandard | 115K | High-fidelity embeddings |
| `gpt-4o-realtime-preview` | gpt-4o-realtime-preview | GlobalStandard | — | Voice Agent (real-time audio) |

### 2.4 Managed Identities (5 User-Assigned)

| Identity Resource | Used By | Key RBAC Roles |
|------------------|---------|----------------|
| `id-api-{token}` | API Container App | AcrPull, KV Secrets User, Storage Blob Contributor, Cog Services User/Contributor, OpenAI User, AI Developer |
| `id-frontend-{token}` | Frontend Container App | AcrPull, KV Secrets User |
| `id-func-{token}` | Claims Function Container App | AcrPull, KV Secrets User, Storage Blob Owner, Queue Contributor, Cog Services Contributor/OpenAI User, AI Developer |
| `id-voice-{token}` | Voice Agent Container App | AcrPull, KV Secrets User |
| `id-deploy-script-{token}` | Deployment scripts | Cog Services Contributor |

---

## 3. Persona Workbenches

The platform provides 5 distinct persona-based workbenches, each with its own: policies, RAG index, glossary terms, CU analyzers, and chat context.

| Persona ID | Display Name | Color | Claim Domains |
|-----------|-------------|-------|---------------|
| `underwriting` | Life & Health Underwriting | Purple (#7c3aed) | — (underwriting analysis, not claims) |
| `life_health_claims` | Life & Health Claims | Indigo (#6366f1) | medical_professional, medical_institutional, dental, pharmacy, vision_medical, vision_benefit, reimbursement, life |
| `automotive_claims` | Automotive Claims | Red (#dc2626) | auto (multimodal) |
| `property_casualty_claims` | Property & Casualty Claims | Cyan (#0891b2) | property |
| `mortgage` | Mortgage Underwriting | Emerald (#059669) | mortgage (OSFI B-20 evaluation) |

Each persona has a dedicated:
- **Policy file** in `prompts/` (e.g., `life-health-claims-policies.json`)
- **RAG vector table** in PostgreSQL (e.g., `health_claims_policy_chunks`)
- **CU analyzer** in Azure AI Services
- **Chat configuration** (role + context type for Ask IQ)

---

## 4. User Interface

### 4.1 Frontend Architecture

- **Framework:** Next.js (TypeScript), Tailwind CSS, lucide-react icons
- **Package manager:** pnpm
- **30+ React components** across claims, mortgage, chat, and admin modules

### 4.2 Page Routes

| Path | Component | Purpose |
|------|----------|---------|
| `/` | Landing | Default persona workbench (underwriting) |
| `/claims` | AutomotiveClaimsOverview | Automotive claims with multimodal evidence |
| `/lh-claims` | LifeHealthClaimsOverview | L&H claims: queue sidebar, detail panel, human review |
| `/property-claims` | PropertyCasualtyClaimsOverview | Property & casualty claims processing |
| `/admin` | Admin | Admin panel: policies, analyzers, RAG management |

### 4.3 File Ingestion UI

The Life & Health Claims and Property Claims screens provide a file browse control and upload button. On upload, the UI places the file directly into the appropriate blob prefix (`incomingclaims/` or `incomingpropertyclaims/`). The UI does not invoke agents directly. Uploading the file is sufficient to trigger downstream processing.

### 4.4 Claims Queue Layout (L&H and Property)

Two-pane layout:
- **Left pane:** Continuously-refreshing claims queue with metadata (claim number, domain, member/beneficiary, amount, status, last updated). Toggle between: **Review Needed**, **Rejected**, **Approved**.
- **Right pane:** Claim details view for the selected claim with: extracted data, decision, confidence, rules evaluation, service lines, audit trail.

### 4.5 Approved Queue: Payment Submission UX

If `AutoSubmitForPayment` is **OFF**: The Approved list allows multi-select of eligible claims. A "Submit to Payment" action submits selected items and marks them Paid.

If `AutoSubmitForPayment` is **ON**: Approved claims move to Paid automatically. The UI still shows them for audit/visibility.

### 4.6 Automotive Claims UI

- Multimodal evidence gallery (images, video, PDF)
- Damage viewer with AI-detected regions
- Video timeline component
- Policy search with citations
- Damage / Liability / Fraud / Payout assessment panels

### 4.7 Mortgage UI

- Data worksheet with borrower/income/property details
- Calculations panel (GDS, TDS, LTV, stress-test rates)
- Policy checks panel (OSFI B-20 rule evaluation)
- Risk panel with findings and severity
- Decision footer with recommendation (Approve / Refer / Decline)
- Evidence panel with document provenance

### 4.8 Ask IQ Chat

- Per-application chat with RAG-augmented responses
- Persona-aware context injection (policies, glossary terms)
- Conversation history management
- Citation display from policy chunks

---

## 5. Voice Agent

### 5.1 Overview

A real-time voice conversation interface for insurance claim submission, status inquiry, and document upload coordination. Uses **Azure OpenAI Realtime API** (VoiceLive mode) with bidirectional WebSocket audio streaming.

### 5.2 Architecture

```
Browser (microphone + speaker)
    ← WebSocket (PCM16 audio) →
        FastAPI Backend (/ws/voice)
            ← WebSocket →
                Azure OpenAI Realtime API (gpt-4o-realtime-preview)
                    ← Tool calls →
                        PostgreSQL (claim_policies, domain tables)
                        Azure Communication Services (SMS)
```

**Audio configuration:** PCM16 format, 24kHz sample rate, mono channel
**Voice:** alloy
**Transcription:** Whisper-1 (input audio → text)
**VAD:** Server-side voice activity detection (threshold 0.5, silence 500ms)

### 5.3 Conversation Flow

1. **Greeting** — Agent introduces itself as SafeHaven Insurance representative
2. **Caller Verification** — Collects and verifies: policy number, phone number, first name, last name, last 4 digits of SSN, address
3. **Request Handling** — One of:
   - **Claim Status Check** — Searches all 13 domain claim tables by policy ID
   - **New Claim Submission** — Inserts claim with `VOICE-` prefix into appropriate domain table
   - **Document Upload** — Generates secure token, sends SMS link via Azure Communication Services
   - **Policy Details** — Returns coverage and benefit details from policy record

### 5.4 Voice Agent Tools (5)

| Tool | Parameters | Action |
|------|-----------|--------|
| `verify_caller` | policy_number, phone, first_name, last_name, ssn_last4, address | Lookup `claim_policies` + name fuzzy match |
| `check_claim_status` | policy_id | Query all 13 domain tables for matching claims |
| `submit_voice_claim` | claim_type, description, date_of_loss, amount, policy_id | INSERT into domain table (VOICE- claim number) |
| `send_document_upload_link` | phone_number, claim_id, policy_id | Generate token → SMS via ACS |
| `get_policy_details` | policy_id | Full policy record from `claim_policies` |

### 5.5 Voice-Specific Database Tables

| Table | Key Columns | Purpose |
|-------|------------|---------|
| `voice_sessions` | session_id (PK), caller_phone, policy_id, verified, agent_state, started_at, ended_at | Session tracking |
| `voice_transcripts` | id (PK), session_id (FK), role, content, timestamp | Utterance-level storage |
| `voice_document_tokens` | token (PK), session_id, policy_id, claim_id, expires_at, used | Secure upload tokens |

### 5.6 Voice Frontend UI

- Browser-based single-page application (`voice/static/index.html`)
- Microphone access via `getUserMedia()` + `AudioContext` (24kHz PCM16 capture)
- Real-time audio playback of agent responses
- Live transcript display (caller and agent utterances)
- Tool result cards (verification status, claim details, SMS confirmation)
- Audio level visualizer
- Quick-action buttons (file claim, check status, policy question)
- Connection status indicator + session ID display

### 5.7 Deployment

- **Container:** `voice-agent` (port 8080)
- **Image:** Python 3.11 slim + FastAPI + uvicorn
- **Environment variables:** `AZURE_OPENAI_ENDPOINT`, `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_REALTIME_DEPLOYMENT`, `POSTGRESQL_*`, `API_BASE_URL`, `ACS_CONNECTION_STRING`, `SMS_SENDER`

---

## 6. Storage Layout

The `claims` blob container uses logical prefixes:

| Prefix | Purpose |
|--------|---------|
| `incomingclaims/` | L&H claim file ingestion point |
| `incomingpropertyclaims/` | Property claim ingestion point |
| `medical-professional/` | Processed medical professional claims |
| `medical-institutional/` | Processed medical institutional claims |
| `dental/` | Processed dental claims |
| `pharmacy/` | Processed pharmacy claims |
| `vision-medical/` | Processed vision medical claims |
| `vision-benefit/` | Processed vision benefit claims |
| `reimbursement/` | Processed reimbursement claims |
| `life/` | Processed life claims |
| `property/` | Processed property claims |
| `DocumentNeedsAttention/` | Files escalated to human review |
| `payments/` | Payment submission export artifacts |

Files enter only through `incomingclaims/` or `incomingpropertyclaims/`. The Orchestrator moves files exactly once and records all moves in Cosmos DB audit history.

---

## 7. Eventing and Triggering

### 7.1 Event Grid System Topic

An Azure Event Grid System Topic on the Storage Account emits `Microsoft.Storage.BlobCreated` events.

### 7.2 Logic Apps (2)

| Logic App | Trigger Filter | Function Invoked |
|-----------|---------------|-----------------|
| Claims Orchestrator | BlobCreated on `incomingclaims/` | `POST /api/process_claim` |
| Property Claims Orchestrator | BlobCreated on `incomingpropertyclaims/` | `POST /api/process_property_claim` |

### 7.3 Azure Function Endpoints

| Function | Trigger | Purpose |
|----------|---------|---------|
| `process_claim` | HTTP POST (from Logic App) | Process L&H claims (8 domains) |
| `process_property_claim` | HTTP POST (from Logic App) | Process property claims |

The function reads `AGENT_BACKEND` from the `app_runtime_settings` PostgreSQL table (supports per-domain override) and routes to the appropriate processing backend: `function` (local orchestrator), `foundry` (Foundry prompt agent), or `foundry_workflow` (declarative workflow).

Polling-based blob triggers are **disabled** to prevent double-processing.

---

## 8. Canonical Transaction Identity

The `transactionId` is always equal to `claimDocument.id` in Cosmos DB. No other component generates transaction IDs. Every PostgreSQL table stores `transaction_id` as a primary or unique key referencing Cosmos DB.

---

## 9. Cosmos DB claimDocument

### 9.1 Structure

- **Database:** `ClaimsDB`
- **Container:** `claimDocuments`
- **Partition key:** `/detectedDomain`
- **Consistency:** Session
- **Composite indexes:**
  - `status` (ASC) + `createdAt` (DESC)
  - `detectedDomain` (ASC) + `createdAt` (DESC)

### 9.2 Document Fields

The claimDocument is created before any routing or PostgreSQL writes:

```
id / transactionId
submissionType            (image | pdf | document | spreadsheet | unknown)
detectedDomain            (medical_professional | medical_institutional | dental |
                           pharmacy | vision_medical | vision_benefit |
                           reimbursement | life | property)
status                    (processing | auto-approved | auto-rejected |
                           review-needed | human-approved | human-rejected)
extractedData             (raw extraction output)
decision                  (APPROVE | DENY | REVIEW | PARTIAL_APPROVAL)
decisionReason            (rules evaluation explanation)
confidenceScore           (0.0 – 1.0)
auditTrail[]              (timestamped entries for every state change)
storageMetadata           (container, blobName, blobUrl, sourcePath, processedPath)
policyLookupResults       (matched policy data)
approval:
    approved              (bool)
    approvedAt            (datetime)
    approvedBy            ("system:auto-approve" | user principal)
    approvalMode          (AUTO | HUMAN)
payment:
    autoSubmitForPayment  (bool snapshot at approval time)
    paymentStatus         (NOT_READY | READY | PAID)
    paymentSubmittedAt    (datetime, nullable)
    paymentSubmittedBy    ("system:auto-submit" | user principal, nullable)
    paymentRecordId       (uuid, nullable)
    paymentExportBlobPath (string, nullable)
createdAt, updatedAt
```

All state transitions are appended to `auditTrail`.

---

## 10. PostgreSQL Operational Store

### 10.1 Full Schema (39+ tables)

PostgreSQL 16 with `pgvector` and `pgcrypto` extensions.

#### Core Tables (3)

| Table | Key Columns | Purpose |
|-------|------------|---------|
| `claim_policies` | policy_id (PK), member_id, group_number, plan_type, coverage fields (23 cols) | Policy master data |
| `claim_service_lines` | id (PK), transaction_id, policy_id, service fields | Itemized service lines per claim |
| `payments` | payment_id (PK), transaction_id (UNIQUE), claim_number, domain, amounts, status, payload, export path | Payment records |

#### Domain Claims Tables (13)

| Table | Domain |
|-------|--------|
| `claims_medical_professional` | Medical professional |
| `claims_medical_institutional` | Medical institutional |
| `claims_dental` | Dental |
| `claims_pharmacy` | Pharmacy |
| `claims_vision_medical` | Vision medical |
| `claims_vision_benefit` | Vision benefit |
| `claims_reimbursement` | Reimbursement |
| `claims_life` | Life |
| `claims_property` | Property |
| `claims_auto` | Automotive |
| `claims_fsa` | Flexible Spending Account |
| `claims_international_health` | International health |
| `claims_mortgage` | Mortgage |

Each domain table includes: `transaction_id`, `policy_id`, `claim_number`, member/beneficiary identifiers, dates, claimed amount, extracted codes, decision, confidence score, `raw_extract_snapshot` (JSONB), and timestamps.

#### Reference Code Tables (10)

| Table | Standard |
|-------|----------|
| `cpt_codes` | CPT medical procedure codes |
| `cdt_codes` | CDT dental procedure codes |
| `hcpcs_level_ii` | HCPCS Level II codes |
| `icd10_cm` | ICD-10-CM diagnosis codes |
| `icd10_pcs` | ICD-10-PCS procedure codes |
| `life_claim_icd10` | Life claim ICD-10 codes |
| `ncpdp_fields` | NCPDP pharmacy fields |
| `ndc_codes` | NDC drug codes |
| `revenue_codes` | Revenue codes |
| `app_runtime_settings` | Runtime configuration (agent backend per domain) |

#### Domain Rules Tables (13)

One rules table per domain, all sharing the same schema (`rule_id`, `rule_name`, `condition_field`, `operator`, `threshold_value`, `action`, `severity`, `description`, `enabled`):

`auto_claims_rules`, `dental_rules`, `fsa_claim_rules`, `international_health_rules`, `life_claim_rules`, `medical_institutional_rules`, `medical_professional_rules`, `mortgage_rules`, `pharmacy_rules`, `property_claim_rules`, `reimbursement_rules`, `vision_benefit_rules`, `vision_medical_rules`

**Total seeded:** 253 rules across 13 tables, 21 reference codes across 9 tables, 36 sample policies.

#### Human Review (1)

| Table | Purpose |
|-------|---------|
| `document_needs_attention` | Escalated claims pending human review |

#### RAG Vector Tables (5 — one per persona)

| Table | Persona | Dimensions |
|-------|---------|-----------|
| `policy_chunks` | underwriting | 1536 |
| `health_claims_policy_chunks` | life_health_claims | 1536 |
| `claim_policy_chunks` | automotive_claims | 1536 |
| `pc_claims_policy_chunks` | property_casualty_claims | 1536 |
| `mortgage_policy_chunks` | mortgage | 1536 |

Each table: `id`, `policy_id`, `chunk_type`, `chunk_text`, `embedding` (vector), `metadata` (JSONB).

#### Voice Agent Tables (3)

| Table | Purpose |
|-------|---------|
| `voice_sessions` | Voice call session tracking |
| `voice_transcripts` | Utterance-level transcript storage |
| `voice_document_tokens` | Secure upload tokens (SMS flow) |

---

## 11. Agents

### 11.1 Claim Orchestrator Agent

**File:** `agents/orchestrator.py` (362 lines)

8-step processing pipeline:

1. `determine_submission_type()` — maps file extensions to submission type
2. Download blob from Azure Storage
3. Extract data via Azure AI Content Understanding
4. `classify_domain()` — keyword-based classification into 9 domains
5. Create Cosmos DB `claimDocument` via `ClaimDocumentStore`
6. Confidence check — `>= 0.50` → specialty agent; `< 0.50` → human review
7. Route to exactly one specialty agent (or Human Review)
8. Move blob to processed / rejected / review folder

### 11.2 Classifier

**File:** `agents/classifier.py` (200 lines)

- **Keyword-based** domain classification (no LLM required, deterministic)
- 9 recognized domains: `medical_professional`, `medical_institutional`, `dental`, `pharmacy`, `vision_medical`, `vision_benefit`, `reimbursement`, `life`, `property`
- `determine_submission_type()` — file extension → `{image, pdf, document, spreadsheet, unknown}`
- `select_extraction_tool()` — maps submission type to Content Understanding method

### 11.3 Specialty Agents (10)

**File:** `agents/specialty_agents.py` (1,232 lines)

**Base class** (`BaseSpecialtyAgent`): abstract 8-step `process()` method:

1. Lookup policy from `claim_policies`
2. Normalize extracted data (domain-specific)
3. Upsert/validate the matched policy
4. Validate reference codes (ICD-10, CPT, HCPCS, CDT, NDC)
5. Evaluate deterministic rules via `ClaimRulesEngine`
6. Upsert service lines into `claim_service_lines`
7. Upsert normalized row into domain-specific PostgreSQL table
8. Submit payment (if approved and `AUTO_SUBMIT_FOR_PAYMENT=true`)

Decision mapping: `APPROVE` → `auto-approved`, `DENY` → `auto-rejected`, `REVIEW` → `review-needed`

| Agent Class | Domain | PG Table | Key Normalized Fields |
|------------|--------|----------|----------------------|
| `MedicalProfessionalAgent` | medical_professional | claims_medical_professional | diagnosis_codes, procedure_codes, claimed_amount, provider_in_network |
| `MedicalInstitutionalAgent` | medical_institutional | claims_medical_institutional | diagnosis_codes, procedure_codes, drg_covered, los_exceeds_threshold |
| `DentalAgent` | dental | claims_dental | procedure_codes (CDT), waiting_period_met, remaining_benefit |
| `PharmacyAgent` | pharmacy | claims_pharmacy | ndc_codes, on_formulary, prior_auth, quantity_exceeds_limit, refill_too_soon |
| `VisionMedicalAgent` | vision_medical | claims_vision_medical | diagnosis_codes, procedure_codes, exam_frequency_exceeded |
| `VisionBenefitAgent` | vision_benefit | claims_vision_benefit | procedure_codes, item_covered, exceeds_allowance |
| `ReimbursementAgent` | reimbursement | claims_reimbursement | receipt_present, service_eligible, currency_match, reimbursement_cap |
| `LifeClaimAgent` | life | claims_life | policy_active_at_death, in_contestability, cause_excluded, death_certificate, beneficiary_match |
| `PropertyClaimAgent` | property | claims_property | property_address, loss_date, loss_type, claim_type |
| *(AutoClaimAgent)* | auto | claims_auto | *(Handled via automotive multimodal module)* |

**Agent Registry:** `AGENT_REGISTRY` maps both hyphenated and underscored domain keys → agent classes. Factory: `get_specialty_agent(domain, pg_pool)`.

### 11.4 Human Review Agent

**File:** `agents/human_review_agent.py` (200 lines)

- `escalate(transaction_id, domain, reason, claim_data, claim_doc)` → inserts into `document_needs_attention`, updates Cosmos status to `review-needed`, moves blob to `DocumentNeedsAttention/`
- `resolve(attention_id, resolution, reviewer, notes, original_decision)` → updates PG + Cosmos, submits auto-payment if resolution is approved

### 11.5 Payment Agent

**File:** `agents/payment_agent.py` (279 lines)

- `submit_payment(transaction_id, domain, amount, payee, claim_data, claim_doc)` → idempotent insert into `payments` PG table
- Exports payment JSON to Azure Blob (`claims/payments/` prefix)
- File naming: `{SSmmHHddMMyyyy}-claim-{claim_number}.json`
- Status tracking: `pending` → `processing` → `completed` / `failed`
- Updates `claimDocument.payment.*` fields and appends `auditTrail` entries

### 11.6 Claim Processing Runtime

**File:** `agents/claim_processing_runtime.py` (188 lines)

Entry point `run_claim_processing(blob_name, container)` routes to one of three backends based on `AGENT_BACKEND`:

| Backend | Module | Description |
|---------|--------|-------------|
| `function` | `agents/orchestrator.py` | Local Python orchestrator (default) |
| `foundry` | `agents/foundry_agent.py` | Azure AI Foundry Prompt Agent |
| `foundry_workflow` | `agents/foundry_workflow_agent.py` | Foundry Declarative Workflow Agent |

Fallback chain: `foundry_workflow` → `foundry` → `function`.

---

## 12. Rules Engine

**File:** `agents/rules_engine.py` (692 lines)

`ClaimRulesEngine.evaluate(domain, claim_data)` → `(decision, reasons[])`

### Decision Priority

1. First `DENY` rule match → **DENY** (immediate)
2. Any `REVIEW` rule match → **REVIEW**
3. Any `PARTIAL_APPROVAL` → **PARTIAL_APPROVAL**
4. All pass → **APPROVE**

### Global Checks

- `confidenceScore < 0.75` → automatic **REVIEW**
- `_check_condition()` — ~500 lines of pattern-matching covering all 13 domain rule types

### Rules Data

13 CSV files in `agents/rules/` with 253 total rules:

| Domain | Rules Count |
|--------|------------|
| medical_professional | 24 |
| medical_institutional | 21 |
| dental | 21 |
| pharmacy | 21 |
| vision_medical | 17 |
| vision_benefit | 16 |
| reimbursement | 17 |
| life | 20 |
| property | 20 |
| auto | varies |
| FSA | varies |
| international_health | varies |
| mortgage | varies |

---

## 13. Reference Code Validation

Specialty agents validate extracted clinical/billing codes against reference tables:

| Code Standard | PG Table | Validation Applied By |
|--------------|----------|----------------------|
| ICD-10-CM (diagnosis) | `icd10_cm` | Medical Professional, Medical Institutional, Vision Medical |
| ICD-10-PCS (procedure) | `icd10_pcs` | Medical Institutional |
| CPT (procedure) | `cpt_codes` | Medical Professional, Vision Medical |
| CDT (dental procedure) | `cdt_codes` | Dental |
| HCPCS Level II | `hcpcs_level_ii` | Medical Professional, Vision Benefit |
| NDC (drug) | `ndc_codes` | Pharmacy |
| Revenue codes | `revenue_codes` | Medical Institutional |
| NCPDP fields | `ncpdp_fields` | Pharmacy |

**Code type auto-detection** via regex:
- CPT: 5 digits (`^\d{5}$`)
- CDT: `D` + 4 digits (`^D\d{4}$`)
- HCPCS: letter + 4 digits (`^[A-Z]\d{4}$`)
- ICD-10: letter + digit pattern (`^[A-Z]\d{2}`)
- NDC: various dash-separated digit formats

---

## 14. Extraction & Content Understanding

### 14.1 Client

**File:** `app/content_understanding_client.py` (1,201 lines)

Azure AI Content Understanding REST API client (API version `2025-11-01` GA). Supports Azure AD and API key authentication, retry with exponential backoff.

### 14.2 Analyzers (8)

Custom CU analyzers are created by `scripts/setup_all_analyzers.py` (idempotent, runs in `postdeploy.ps1`):

| Analyzer | Persona | Input Type | Fields Extracted |
|----------|---------|-----------|-----------------|
| L&H claims analyzer | life_health_claims | PDF | Policy #, member, diagnosis, procedure codes, amounts, dates |
| Property claims analyzer | property_casualty_claims | PDF | Policy #, property address, loss type, damage description, amounts |
| Automotive image analyzer | automotive_claims | Image | Damage location, severity, part identification |
| Automotive video analyzer | automotive_claims | Video | Timeline events, damage progression |
| Automotive document analyzer | automotive_claims | PDF | Estimates, police reports, invoices |
| Mortgage income analyzer | mortgage | PDF | T4, paystub, employment letter fields |
| Mortgage property analyzer | mortgage | PDF | Appraisal, listing, property details |
| General document analyzer | underwriting | PDF | Application data, medical records |

### 14.3 Extraction Tool Selection

Deterministic selection based on submission type:

| Submission Type | Extraction Method |
|----------------|-------------------|
| PDF (digital) | Document Content Understanding |
| PDF (scanned) / Image | OCR + Content Understanding |
| EDI / Text | Text/EDI parser |
| Spreadsheet | Structured parser |

All tools return: raw text, structured fields, tables, detected codes, and confidence score.

---

## 15. RAG System (Ask IQ)

### 15.1 Architecture

Persona-aware Retrieval-Augmented Generation for policy Q&A chat:

```
User query → Category inference (keyword) → Semantic search (pgvector cosine) → Context assembly (token budget) → LLM completion → Response with citations
```

### 15.2 Components

| Component | File | Purpose |
|-----------|------|---------|
| `RAGService` | `app/rag/service.py` | Orchestrator: category → search → context → fallback |
| `PolicySearchService` | `app/rag/search.py` | Semantic + hybrid search over policy chunks |
| `EmbeddingService` | `app/rag/embeddings.py` | Azure OpenAI embeddings (text-embedding-3-small, 1536 dims) |
| `RAGContextBuilder` | `app/rag/context.py` | Assemble search results into LLM context with token budget (tiktoken) |
| `CategoryInference` | `app/rag/inference.py` | Keyword-based category detection (12 medical categories) |
| `UnifiedPolicyIndexer` | `app/rag/unified_indexer.py` | Single parameterized indexer for all 5 personas |

### 15.3 Per-Persona RAG Tables

| Persona | Policy File | PG Table |
|---------|------------|----------|
| underwriting | `life-health-underwriting-policies.json` | `policy_chunks` |
| life_health_claims | `life-health-claims-policies.json` | `health_claims_policy_chunks` |
| automotive_claims | `automotive-claims-policies.json` | `claim_policy_chunks` |
| property_casualty_claims | `property-casualty-claims-policies.json` | `pc_claims_policy_chunks` |
| mortgage | `mortgage-underwriting-policies.json` | `mortgage_policy_chunks` |

### 15.4 Chat Flow

- Glossary terms injected into system prompt (per-persona)
- Conversation history persisted (disk-based JSON)
- Citation tracking with chunk references
- Category-filtered search for relevance

---

## 16. Mortgage Underwriting Module

**Folder:** `app/mortgage/` (14 files)

### 16.1 OSFI B-20 Compliance

| Constant | Value | Regulation |
|----------|-------|-----------|
| GDS limit | 39% | Guideline B-20 |
| TDS limit | 44% | Guideline B-20 |
| LTV conventional max | 80% | Guideline B-20 |
| LTV insured max | 95% | Guideline B-20 |
| Mortgage Qualifying Rate (MQR) floor | 5.25% | Guideline B-20 |
| MQR buffer above contract | +2.0% | Guideline B-20 |

### 16.2 Components

| Component | Purpose |
|-----------|---------|
| `MortgageCalculator` | Monthly payment (amortization), GDS, TDS, LTV ratios. Income haircuts: salary=100%, commission/bonus/overtime/rental=50%. Condo fee factor=50% |
| `MortgagePolicyEvaluator` | Evaluates against B-20 rules → `Finding` (rule_id, severity, category, message, evidence, remediation, rag_citations) |
| `RecommendationEngine` | Decision: APPROVE / REFER / DECLINE with conditions |
| `MortgageDocProcessor` | Canadian document processing (T4, paystub, employment letter field mappings) |
| `MortgageDocRouter` | Routes doc types → CU analyzers. Validates file types (.pdf, .jpg, .png, .tiff) |

### 16.3 API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/mortgage/analyze` | Full B-20 analysis (ratios + rules + decision) |
| POST | `/api/mortgage/upload` | Upload mortgage document |
| POST | `/api/mortgage/query` | Query mortgage policies via RAG |
| GET | `/api/mortgage/applications` | List mortgage applications |
| GET | `/api/mortgage/applications/{id}` | Get app with ratios/decision/findings |
| POST | `/api/mortgage/applications` | Create mortgage application |

---

## 17. Automotive Claims Multimodal Module

**Folder:** `app/multimodal/` + `app/claims/`

### 17.1 Multimodal Processing

`MultimodalProcessor` — parallel processing of documents, images, and videos:
- Routes via `AnalyzerRouter` to appropriate CU analyzers
- `ProcessingStatus` enum tracks per-file progress
- `BatchResult` aggregates across mixed media types

### 17.2 Claims Policy Engine

`ClaimsPolicyEngine` — automotive claims evaluation with:

| Assessment | Key Fields |
|-----------|-----------|
| `DamageAssessment` | severity, repair_cost_range, frame_inspection, total_loss |
| `LiabilityAssessment` | fault_percentage, subrogation_potential |
| `FraudAssessment` | siu_referral, examination_under_oath |
| `PayoutAssessment` | recommended payout, deductible, limits |

### 17.3 RAG Search for Claims Policies

`ClaimsPolicySearchService` — semantic search over automotive claims policy chunks with vector similarity (cosine distance), filtering, and hybrid search.

---

## 18. Payments Flow

### 18.1 Trigger Conditions

A payment submission runs after a claim reaches **Approved** (auto-approved or human-approved):

| Setting | Behavior |
|---------|----------|
| `AUTO_SUBMIT_FOR_PAYMENT = true` | System automatically submits → Payments record + export file → Paid |
| `AUTO_SUBMIT_FOR_PAYMENT = false` | Claim stays Approved; user multi-selects in UI → submits → Paid |

### 18.2 Payment Agent Actions

1. Build `PaymentSummary` payload from claimDocument + specialty table row
2. Insert `payments` record in PostgreSQL (idempotent by `transaction_id`)
3. Export payment JSON to `claims/payments/` blob prefix
4. Optionally call external Payments Target System API (Managed Identity)
5. Update `claimDocument.payment.*` fields
6. Append `auditTrail` entries

### 18.3 Export Artifact

- **Location:** `claims/payments/`
- **Naming:** `{SSmmHHddMMyyyy}-claim-{claimnumber}.json`
- **Content:** transactionId, claimNumber, approval info (approvedAt, approvedBy, approvalMode), payment submission info (paymentSubmittedAt, paymentSubmittedBy), approved claim summary (amounts, codes, payee/member, policy reference, dates)

### 18.4 Idempotency

Per `transaction_id`: if a `payments` record already exists or `claimDocument.payment.paymentRecordId` is set, no duplicate record or export is created.

---

## 19. Azure AI Foundry Integration

### 19.1 Foundry Prompt Agent

**File:** `agents/foundry_agent.py` (378 lines)

`FoundryClaimAgent` wraps the orchestrator flow as an Azure AI Foundry Prompt Agent with 3 function tools:

| Tool | Purpose |
|------|---------|
| `process_blob_claim` | Process a claim from blob storage |
| `check_claim_status` | Check claim status by transaction ID |
| `list_recent_claims` | List recent claims with optional domain filter |

Uses Azure AI Projects SDK (`azure.ai.projects.aio`).

### 19.2 Foundry Workflow Agent

**File:** `agents/foundry_workflow_agent.py` (427 lines)

`FoundryClaimsWorkflowAgent` — declarative workflow agent that creates per-specialty prompt agents (one per domain) via YAML workflow definition. Used when `AGENT_BACKEND=foundry_workflow`.

### 19.3 Foundry Runtime

**File:** `agents/foundry_runtime.py` (157 lines)

`FoundryRunExecutor` — manages Foundry Agent run lifecycle with `RunHook` / `ToolHook` middleware for observability.

---

## 20. Agent365 / M365 Copilot Agents

**Folder:** `agent365/manifests/`

10 agent manifests for Microsoft 365 Copilot integration:

| Manifest | Description |
|----------|-------------|
| `claim-orchestrator` | Main claims orchestrator |
| `dental-claims-agent` | Dental claims processing |
| `human-review-agent` | Human review workflow |
| `life-claims-agent` | Life claims processing |
| `medical-institutional-agent` | Medical institutional claims |
| `medical-professional-agent` | Medical professional claims |
| `pharmacy-claims-agent` | Pharmacy claims |
| `reimbursement-agent` | Reimbursement claims |
| `vision-benefit-agent` | Vision benefit claims |
| `vision-medical-agent` | Vision medical claims |

Generated by `scripts/generate_agent365_manifests.py`. Blueprint mapping in `agent365/blueprint-map.example.json`.

---

## 21. Glossary & Prompt Catalog

### 21.1 Glossary

Per-persona glossary management (`app/glossary.py`). Terms injected into Ask IQ chat system prompts. CRUD via API endpoints.

### 21.2 Prompt Catalog

Persisted prompt templates for LLM analysis. CRUD via `/api/prompts/*` endpoints. Templates used for underwriting analysis, risk assessment, claims evaluation.

### 21.3 Policy Files

| File | Persona |
|------|---------|
| `prompts/life-health-underwriting-policies.json` | underwriting |
| `prompts/life-health-claims-policies.json` | life_health_claims |
| `prompts/automotive-claims-policies.json` | automotive_claims |
| `prompts/property-casualty-claims-policies.json` | property_casualty_claims |
| `prompts/mortgage-underwriting-policies.json` | mortgage |
| `prompts/prompts.json` | Prompt templates |
| `prompts/glossary.json` | Glossary terms |
| `prompts/risk-analysis-prompts.json` | Risk analysis templates |
| `prompts/large-document-prompts.json` | Large document handling |

---

## 22. Observability & Telemetry

### 22.1 Application Insights

- Connection string injected into all 4 container apps via Key Vault secret
- Frontend integration via `appInsights.ts` + console interceptor

### 22.2 Agent Observability

**File:** `agents/agent_observability.py` (78 lines)

- `create_foundry_hooks()` → logging hooks for Foundry agent runs
- `claim_processing_hook_factory()` → claims-specific telemetry

### 22.3 Structured Logging

All agents and API endpoints use structured logging with domain context, transaction IDs, and processing durations.

---

## 23. Idempotency and Failure Handling

- **Event Grid retries** handled using blob name + etag deduplication
- **Duplicate PostgreSQL writes** prevented by `transaction_id` unique constraints and `ON CONFLICT DO UPDATE`
- **File move failures** and system errors route to Human Review
- **Cosmos DB** remains the source of truth
- **Payment submissions** idempotent per `transaction_id` (no duplicate records or duplicate exports)
- **Foundry fallback chain:** `foundry_workflow` → `foundry` → `function` (cascading retry)

---

## 24. Security

- **Managed Identity** used throughout — no secrets in code
- **Least privilege access** enforced via 25+ scoped RBAC role assignments
- **Key Vault** for all secrets (PostgreSQL password, App Insights connection string, AI Services key, Storage key)
- **Container registry** — image pull via managed identity (no admin credentials)
- **PostgreSQL** — SSL required (`sslmode=require`)
- **Voice agent** — secure document upload tokens with expiry (24 hours, single-use)
- **CORS** configured per container app

---

## 25. Infrastructure & Deployment

### 25.1 Bicep Files

| File | Purpose |
|------|---------|
| `infra/main.bicep` | Entry point (subscription scope). Parameters: environmentName, location, postgresAdminPassword, agentBackend |
| `infra/resources.bicep` | All resources: 14 numbered sections, 1,335 lines |
| `infra/claims.logicapp.bicep` | Logic App for L&H claims |
| `infra/claims.property.logicapp.bicep` | Logic App for property claims |

### 25.2 azd Configuration (`azure.yaml`)

4 services with Docker builds, lifecycle hooks:

| Hook | Script | Purpose |
|------|--------|---------|
| `preprovision` | `scripts/preprovision.ps1` | Pre-provision setup, deployer principal detection |
| `postprovision` | `scripts/postprovision.ps1` | Post-provision configuration |
| `predeploy` | `scripts/package_function.ps1` | Package `agents/` and `app/` into `functions/` |
| `postdeploy` | `scripts/postdeploy.ps1` | (1) Create CU analyzers, (2) Seed PostgreSQL, (3) Register Foundry agents, (4) Register workflow agents, (5) Backfill Event Grid, (6) Smoke checks |

### 25.3 Container Apps

| App | Resources | Scale | Ingress |
|-----|----------|-------|---------|
| `api` | 0.5 CPU / 1 Gi | 1–10 | External, port 80 |
| `frontend` | 0.5 CPU / 1 Gi | 1–10 | External, port 3000 |
| `claims-function` | 1.0 CPU / 2 Gi | 1–5 | External, port 80 |
| `voice-agent` | 0.5 CPU / 1 Gi | 1–5 | External, port 8080 |

### 25.4 Operational Scripts

| Script | Purpose |
|--------|---------|
| `replay_failed_logicapp_runs.ps1` | Replay failed Logic App runs with audit CSV |
| `reprocess_claims.ps1` | Reprocess failed claims |
| `smoke_claims_endpoints.ps1` | Smoke test all API endpoints |
| `bootstrap_new_subscription.ps1` | Bootstrap a new Azure subscription |
| `generate_test_claims.py` | Generate test claim data |

---

## 26. Configuration & Settings

### 26.1 Application Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `AUTO_SUBMIT_FOR_PAYMENT` | bool | false | Auto-submit approved claims to payments |
| `AGENT_BACKEND` | enum | `function` | Agent processing backend (`function`, `foundry`, `foundry_workflow`) |
| `DATABASE_BACKEND` | enum | `postgresql` | Database backend (`file`, `postgresql`) |
| `STORAGE_BACKEND` | enum | `azure_blob` | Storage backend |

### 26.2 Runtime Settings Table (`app_runtime_settings`)

Per-domain override for agent backend. Queried at claim processing time by the Azure Function.

### 26.3 Environment Variables (per container)

All injected via Bicep → Key Vault secrets or direct values. Key groups:
- Azure OpenAI (endpoint, deployment, version)
- PostgreSQL (host, port, database, user, password, ssl)
- Azure Storage (account name, container)
- Azure AI Services (endpoint, key)
- Azure Cosmos DB (endpoint)
- Application Insights (connection string)
- Voice-specific (Realtime deployment, ACS connection string, SMS sender)

---

## 27. API Surface

### 27.1 API Server (`api_server.py`) — 60+ endpoints

| Group | Prefix | Key Endpoints |
|-------|--------|--------------|
| Health & Config | `/`, `/api/config/status`, `/api/health/database` | Health check, config validation, DB health |
| Personas | `/api/personas` | List/get persona configurations |
| Applications | `/api/applications` | CRUD, extract, analyze, process, risk-analysis |
| Ask IQ Chat | `/api/applications/{id}/chat` | RAG-augmented persona chat |
| Conversations | `/api/applications/{id}/conversations` | Chat history management |
| Prompts | `/api/prompts` | Prompt catalog CRUD |
| Glossary | `/api/glossary` | Per-persona glossary CRUD |
| Analyzers | `/api/analyzer` | CU analyzer management |
| Policies | `/api/policies` | Underwriting policy CRUD + RAG reindex |
| RAG Admin | `/api/admin/policies` | Reindex, index stats |
| Mortgage | `/api/mortgage` | B-20 analysis, upload, query, applications |
| General Chat | `/api/chat` | Multi-persona chat |

### 27.2 L&H Claims API (`/api/lh-claims`) — Key Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/lh-claims/claims` | List all L&H claims (Cosmos DB) |
| GET | `/api/lh-claims/claims/{id}` | Get claim detail |
| GET | `/api/lh-claims/pg-claims` | List claims from PostgreSQL (paginated) |
| GET | `/api/lh-claims/review-items` | List human review items |
| POST | `/api/lh-claims/review-items/{id}/resolve` | Resolve review item |
| POST | `/api/lh-claims/submit-payments` | Batch submit approved claims for payment |
| GET | `/api/lh-claims/payments` | List payment records |
| GET | `/api/lh-claims/rules` | List all L&H rules |
| GET | `/api/lh-claims/{domain}/rules` | List rules for specific domain |
| GET | `/api/lh-claims/reference-codes/{table}` | List reference codes |
| GET | `/api/lh-claims/agent-config` | Get agent backend configuration |
| PUT | `/api/lh-claims/agent-config` | Update agent backend configuration |

### 27.3 Property Claims API (`/api/property-claims`)

Mirrors L&H Claims API structure with property-specific tables and domains.

### 27.4 Automotive Claims API (`/api/claims`)

File-based assessment generation with multimodal evidence processing.

### 27.5 Voice Agent API

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Voice agent UI |
| GET | `/health` | Health check |
| WS | `/ws/voice` | Real-time voice WebSocket |
| GET | `/api/sessions` | List voice sessions |
| GET | `/api/sessions/{id}/transcript` | Get session transcript |
| GET | `/api/upload/validate` | Validate document upload token |

### 27.6 Claims Function API

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/api/process_claim` | Process L&H claim (from Logic App) |
| POST | `/api/process_property_claim` | Process property claim (from Logic App) |

---

## 28. Data Flow Diagrams

### 28.1 Claims Processing (Event-Driven)

```
Azure Blob Storage (incomingclaims/ or incomingpropertyclaims/)
    → Event Grid (BlobCreated)
        → Logic App (claims orchestrator OR property orchestrator)
            → Claims Function (POST /api/process_claim or process_property_claim)
                → claim_processing_runtime.run_claim_processing()
                    → [function | foundry | foundry_workflow] backend
                        → Orchestrator.process():
                            1. determine_submission_type()
                            2. Download blob
                            3. Content Understanding extraction
                            4. classify_domain() [9 domains]
                            5. Cosmos DB claimDocument creation
                            6. Confidence check (≥ 0.50 → agent, < 0.50 → review)
                            7a. SpecialtyAgent.process():
                                → Validate reference codes (ICD/CPT/CDT/NDC/HCPCS)
                                → Rules engine evaluation (253 rules)
                                → PostgreSQL upsert
                                → Auto-payment (if approved + AUTO_SUBMIT=true)
                            7b. HumanReviewAgent.escalate()
                            8. Move blob to processed/rejected/review folder
```

### 28.2 Voice Agent Flow

```
Browser (microphone + speaker)
    ←→ WebSocket (PCM16 24kHz) ←→ FastAPI /ws/voice
        ←→ Azure OpenAI Realtime API (gpt-4o-realtime-preview)
            ← Tool calls:
                verify_caller      → claim_policies table
                check_claim_status → all 13 domain tables
                submit_voice_claim → domain table INSERT
                send_document_upload_link → ACS SMS + token
                get_policy_details → claim_policies table
            → Transcripts → voice_transcripts table
```

### 28.3 Ask IQ Chat Flow

```
POST /api/applications/{app_id}/chat
    → Load persona config
    → Load glossary terms
    → RAGService.query():
        → CategoryInference (keyword-based)
        → PolicySearchService.semantic_search() [pgvector cosine]
        → RAGContextBuilder.build() [token budget, citations]
    → System prompt (role + RAG context + glossary + app data)
    → Azure OpenAI chat completion
    → Save conversation history
    → Response with citations
```

### 28.4 Mortgage Analysis Flow

```
POST /api/mortgage/analyze
    → Validate borrower / income / property / loan data
    → MortgageCalculator (monthly payment, GDS, TDS, LTV)
    → MortgagePolicyEvaluator (OSFI B-20 rules)
    → RecommendationEngine → Decision (APPROVE / REFER / DECLINE)
    → Return: ratios, decision, findings, conditions
```

---

## 29. Acceptance Criteria

### 29.1 Claims Processing

- [ ] Uploading a file to `incomingclaims/` or `incomingpropertyclaims/` triggers orchestration via Event Grid → Logic App → Function
- [ ] Cosmos DB claimDocument is created before any routing or PG writes
- [ ] Files are classified into the correct domain (9 domains)
- [ ] Reference codes are validated against standard tables (ICD-10, CPT, CDT, NDC, HCPCS)
- [ ] Rules engine evaluates 253 rules across 13 domains
- [ ] PostgreSQL domain table is updated with normalized claim data
- [ ] Files are moved to correct processed/rejected/review folder
- [ ] Review-needed cases insert into `document_needs_attention` and move blob

### 29.2 Payments

- [ ] When AUTO_SUBMIT=ON and claim is Approved → Payments record created, export file created under `claims/payments/`, claim marked Paid
- [ ] When AUTO_SUBMIT=OFF → Approved claims visible in queue; user multi-selects and submits → Payments record + export + Paid
- [ ] Payment submissions idempotent by `transaction_id`

### 29.3 Voice Agent

- [ ] Browser connects via WebSocket to `/ws/voice`
- [ ] Bidirectional audio streams between browser and Azure OpenAI Realtime API
- [ ] Caller verification collects: policy number, phone, first name, last name, SSN-4, address
- [ ] Verified callers can check claim status across all 13 domain tables
- [ ] Voice claim submission creates record with `VOICE-` prefix
- [ ] SMS document upload link sent with secure token (24h expiry, single-use)
- [ ] All utterances stored in `voice_transcripts` table

### 29.4 RAG / Ask IQ

- [ ] Per-persona RAG index maintained in PostgreSQL pgvector tables
- [ ] Semantic search returns relevant policy chunks with cosine similarity
- [ ] Chat responses include citations from matched policy chunks
- [ ] Glossary terms injected into system prompts

### 29.5 Mortgage

- [ ] OSFI B-20 calculations correct (GDS ≤ 39%, TDS ≤ 44%, LTV ≤ 80%/95%)
- [ ] Decision output: APPROVE / REFER / DECLINE with findings
- [ ] Canadian document types (T4, paystub, employment letter) processed correctly

### 29.6 Infrastructure

- [ ] All 4 container apps deploy from ACR with correct managed identities
- [ ] RBAC role assignments grant least-privilege access
- [ ] Secrets stored in Key Vault, referenced by container apps
- [ ] Logic Apps trigger correctly on blob events
- [ ] postdeploy hook creates CU analyzers, seeds PG, registers Foundry agents

---

*End of LLD v3*
