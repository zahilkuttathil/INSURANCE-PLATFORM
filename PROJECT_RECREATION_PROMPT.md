# Insurance Domain FSI Platform — Enterprise-Grade AI & Cloud Architecture v2.0

> **Architecture Review Architects:** This specification has been enhanced by enterprise AI architects, cloud solution architects, and insurance domain experts debating best practices in AI integrations, MCP standardization, cost optimization, and production-grade documentation patterns.

> **Usage:** Copy this prompt (or the relevant sections) into your AI coding assistant, project scaffolding tool, or development environment. Replace all `[CUSTOMIZE: ...]` placeholders with your own values before starting. Each section is self-contained so you can use them individually.

---

## MASTER PROMPT — ENHANCED

```
Build a production-grade, multi-persona AI-powered Insurance Domain Platform for the Financial Services Industry (FSI) on Microsoft Azure. The platform automates end-to-end claims intake, triage, adjudication, and payment across 5 workbench personas using event-driven document processing, deterministic rules engines, large language models, and retrieval-augmented generation (RAG).

CRITICAL ENHANCEMENTS (v2.0):
- Multi-layer documentation system (API docs, architecture runbooks, SOP playbooks)
- All REST APIs natively exposed as Model Context Protocol (MCP) endpoints for seamless Copilot agent integration
- @agent_only decorator to restrict API endpoints from non-AI callers
- Azure Cosmos Analytics Sandbox integration for actuarial projections, stress-testing, and claims severity modeling
- First-class MCP resource management and tool registration for Copilot discovery
- Demo-ready features with customer value showcases (UI theater + backend orchestration)

---

### PROJECT IDENTITY
- Project name:         [CUSTOMIZE: INSURANCE-DOMAIN-FSI]
- Python package name:  [CUSTOMIZE: underwriting-assistant]
- Version:              [CUSTOMIZE: 0.3.0]
- Organization:         [CUSTOMIZE: Your Company Name]
- Azure environment:    [CUSTOMIZE: dev | staging | prod]
- Primary region:       [CUSTOMIZE: eastus]

---

### BUSINESS DOMAIN
The platform serves insurance companies with 5 distinct user personas, each with their own  UI, AI prompts, RAG policy index, and API surface:

1. **Life & Health Underwriting** — Analyze APS (Attending Physician Statements) and application documents to surface medical risks, impairments, and underwriting requirements. Output JSON with customer_profile, existing_policies, family_history, hypertension, high_cholesterol, other_medical_findings, other_risks, requirements_summary.

2. **Life & Health Claims** — Process and adjudicate 8 claim types:
   - Medical Professional (CMS-1500 / HCFA), ICD-10-CM diagnosis, CPT/HCPCS procedure codes
   - Medical Institutional (UB-04), DRG codes, revenue codes, ICD-10-PCS
   - Dental (ADA claim form), CDT codes, tooth numbers, surfaces
   - Pharmacy (NCPDP), NDC codes, formulary/prior-auth checks
   - Vision Medical (VSP-like), exam frequency rules
   - Vision Benefit, optical items coverage and allowance checks
   - Reimbursement (out-of-pocket receipts), receipt validation, currency matching
   - Life (death benefit), death certificate, contestability period (2 years), policy active-at-death

3. **Automotive Claims** — Multimodal (PDF, images, video). Damage assessment, liability analysis, fraud detection, payout calculation.

4. **Property & Casualty Claims** — Property damage claims, loss type classification, field adjuster report processing.

5. **Mortgage Underwriting** — Canadian OSFI B-20 compliant. GDS ≤ 39%, TDS ≤ 44%, LTV ≤ 80% (conventional) / 95% (insured), MQR floor 5.25%. Process T4, paystub, employment letter documents.

---

### OVERALL ARCHITECTURE

Event-driven microservices on Azure Container Apps:

```
Document uploaded to Azure Blob Storage (incomingdocuments/ or incomingpropertydocuments/)
  → Azure Event Grid (BlobCreated)
  → Azure Logic App (L&H or Property)
  → Azure Function HTTP endpoint (POST /process_claim or /process_property_claim)
  → ClaimOrchestratorAgent (8-step pipeline):
      1. Dedup check (Cosmos DB)
      2. Distributed blob lock (Cosmos DB)
      3. Submission type detection (file extension mapping)
      4. Blob download (Azure Storage SDK)
      5. Content extraction (Azure AI Content Understanding)
      6. Domain classification (keyword-based, 9 domains)
      7. Cosmos DB claimDocument creation
      8. Confidence routing:
         - ≥ 0.50 → SpecialtyAgent → RulesEngine → decision → PostgreSQL → (optional) PaymentAgent
         - < 0.50 → HumanReviewAgent → document_needs_attention table
```

4 containerized services in Azure Container Apps:
- `api` (FastAPI, port 80) — backend API, 60+ endpoints
- `frontend` (Next.js 14, port 3000) — multi-persona workbench UI
- `claims-function` (Azure Functions v2, port 80) — HTTP triggers for Logic App
- `voice-agent` (FastAPI + WebSocket, port 8080) — real-time voice AI

---

### BACKEND — FastAPI API Server

**File:** `api_server.py`
**Framework:** FastAPI 0.115+, Python 3.10+, Uvicorn, asyncpg

#### Startup sequence:
1. Configure Azure Monitor OpenTelemetry (APPLICATIONINSIGHTS_CONNECTION_STRING)
2. Initialize storage provider (local OR azure_blob based on STORAGE_BACKEND env var)
3. If DATABASE_BACKEND=postgresql: create asyncpg connection pool, bootstrap DB schema (auto-create all 39+ tables, seed rules, reference codes, sample policies)
4. If AZURE_COSMOS_ENDPOINT set: initialize Cosmos DB ClaimDocumentStore

#### CORS:
Allow origins: http://localhost:3000, http://127.0.0.1:3000, $FRONTEND_URL

#### Modular routers (lazy-loaded via importlib):
- `app.claims.api`           → /api/claims          (automotive)
- `app.claims.lh_api`        → /api/lh-claims        (life & health)
- `app.claims.property_api`  → /api/property-claims  (property)
- `app.claims.auto_api`      → /api/claims           (additional auto)

#### All 60+ endpoints:

**Health / Config:**
- GET  /                             → {"status":"ok","version":"0.3.0","name":"[project-name]"}
- GET  /api/config/status            → validate all required env vars
- GET  /api/health/database          → asyncpg pool health

**Personas:**
- GET  /api/personas                 → list 5 personas
- GET  /api/personas/{persona_id}    → persona config

**Applications (Underwriting Workbench):**
- GET  /api/applications             → list, optional ?persona= filter
- POST /api/applications             → create with multipart file upload
- GET  /api/applications/{id}        → full metadata
- DELETE /api/applications/{id}
- GET  /api/applications/{id}/files/{filename}  → serve file
- POST /api/applications/{id}/extract           → Content Understanding extraction (sync or ?background=true)
- POST /api/applications/{id}/analyze           → LLM prompt analysis (sync or background)
- POST /api/applications/{id}/process           → full pipeline (extract + analyze) background
- POST /api/applications/{id}/reset-status
- POST /api/applications/{id}/risk-analysis     → underwriting risk analysis
- GET  /api/applications/{id}/risk-analysis
- POST /api/applications/{id}/chat              → RAG-augmented Ask IQ chat
- GET  /api/applications/{id}/conversations
- GET  /api/applications/{id}/conversations/{conv_id}

**Prompts (CRUD):**
- GET  /api/prompts?persona=
- GET|PUT|DELETE|POST /api/prompts/{section}/{subsection}

**Glossary (CRUD per persona):**
- GET  /api/glossary                          → all
- GET  /api/glossary/{persona}                → full persona glossary
- GET  /api/glossary/{persona}/search?q=
- POST /api/glossary/{persona}/categories
- PUT|DELETE /api/glossary/{persona}/categories/{id}
- POST /api/glossary/{persona}/terms/{category_id}
- PUT|DELETE /api/glossary/{persona}/terms/{abbreviation}
- GET  /api/glossary/{persona}/formatted      → prompt-injectable string

**Analyzers:**
- GET  /api/analyzer/status?persona=
- GET  /api/analyzer/schema?persona=
- POST /api/analyzer/create
- DELETE /api/analyzer/{analyzer_id}
- GET  /api/analyzer/list

**Policies (RAG):**
- GET|POST|PUT|DELETE /api/policies
- POST /api/admin/policies/reindex    → pgvector re-embed
- GET  /api/admin/policies/stats

**General Chat:**
- POST /api/chat                      → multi-persona RAG chat

**Claims (via routers):**
- GET  /api/lh-claims                 → list L&H claims from Cosmos DB
- GET  /api/lh-claims/{id}            → claim detail
- POST /api/lh-claims/{id}/approve    → human approval
- POST /api/lh-claims/{id}/reject     → human rejection
- POST /api/lh-claims/{id}/payment    → trigger payment
- (similar patterns for /api/property-claims and /api/claims)

**Mortgage:**
- POST /api/mortgage/analyze
- POST /api/mortgage/upload
- POST /api/mortgage/query
- GET  /api/mortgage/applications
- GET  /api/mortgage/applications/{id}
- POST /api/mortgage/applications

#### Key Pydantic models:
- ApplicationListItem, AnalyzeRequest, ChatMessage, ChatRequest, ConversationSummary, Conversation
- MortgageBorrowerInfo, MortgageIncomeInfo, MortgagePropertyInfo, MortgageLoanInfo, MortgageAnalyzeRequest
- PromptUpdateRequest, GlossaryTermRequest, AnalyzerCreateRequest

---

### FRONTEND — Next.js 14

**Directory:** `frontend/`
**Framework:** Next.js 14 App Router, TypeScript 5, Tailwind CSS 3.4
**Package manager:** pnpm

#### Pages (App Router):
- `/`                   → default workbench (underwriting persona)
- `/lh-claims`          → L&H claims (sets persona in localStorage)
- `/property-claims`    → P&C claims
- `/auto-claims`        → Automotive claims
- `/admin`              → Admin panel (prompts, glossary, analyzers, policies)
- `[...slug]`           → catch-all

#### State management:
- No Redux/Zustand — React useState + useEffect
- PersonaContext (React Context) stored in localStorage
- API client: lib/api.ts with typed apiFetch<T>() wrapper, API_BASE_URL from NEXT_PUBLIC_API_URL

#### Authentication:
- lib/auth.ts — MSAL v3 (@azure/msal-browser, @azure/msal-react)
- Entra ID app registration (NEXT_PUBLIC_ENTRA_CLIENT_ID, NEXT_PUBLIC_ENTRA_TENANT_ID)

#### Telemetry:
- @microsoft/applicationinsights-web + @microsoft/applicationinsights-react-js
- lib/appInsights.ts, lib/consoleInterceptor.ts

#### Components to implement (30+):

**Shared layout:**
- TopNav, Sidebar, ApplicationSidebar, PersonaSelector, LoadingSpinner, ErrorBoundary
- CollapsibleSection, ConfidenceIndicator, CitationTooltip, CitableValue
- GlossaryDropdown, GlossaryManager, PolicyReportModal, PolicySummaryPanel, RiskRatingPopover
- ChatDrawer (slide-over RAG chat panel)

**Underwriting workbench:**
- PatientHeader, PatientSummary, AllergiesPanel, FamilyHistoryPanel, LabResultsPanel
- OccupationPanel, SubstanceUsePanel, ChronologicalOverview, BatchSummariesPanel
- SourcePagesPanel, DocumentsPanel

**Claims-specific (components/claims/):**
- LifeHealthClaimsOverview, ClaimsQueueSidebar, ClaimDetailPanel, ClaimsSummary
- AutomotiveClaimsOverview, AutoClaimsQueueSidebar, AutoClaimDetailPanel
- PropertyCasualtyClaimsOverview, PropertyClaimsQueueSidebar, PropertyClaimDetailPanel
- DamageViewer, EvidenceGallery, VideoTimeline, PDFViewer

#### Mobile-First Responsive Design (CRITICAL FOR v2.0)

**Design Philosophy:**
All UI components MUST be responsive and work seamlessly across:
- 📱 **Mobile phones** (320px - 480px) — Primary smart app interface
- 📱 **Tablets** (481px - 768px) — Split-view layouts possible
- 💻 **Desktop** (769px+) — Full multi-pane workbench

**Responsive Breakpoints (Tailwind CSS):**
```
sm:  640px   — Phones (landscape)
md:  768px   — Tablets (portrait)
lg:  1024px  — Tablets (landscape) + small laptops
xl:  1280px  — Desktop
2xl: 1536px  — Large desktop
```

**Mobile Layout Patterns:**

1. **Navigation (Mobile-First)**
   - Hamburger menu (≤md) → Sidebar hidden by default
   - TopNav always visible with persona selector
   - Bottom tab navigation (mobile-only) for fast context switching:
     - Inbox (claims queue)
     - Current Claim (detail view)
     - Chat (RAG copilot)
     - Analytics (quick stats)
     - Settings (account + preferences)

2. **Claims List View**
   - **Desktop (lg+):** Table with 7 columns (ID, Status, Confidence, Amount, Submitted, Action)
   - **Tablet (md-lg):** Card grid (2 cols), showing ID + Status + Confidence
   - **Mobile (sm):** Single column stack, swipeable cards with:
     ```
     [Claim ID] ⭐ Status
     Confidence: 94% | $1,050
     [Action buttons: Review | Approve | Chat]
     ```

3. **Claim Detail View (Mobile Smart App)**
   - **Desktop:** 3-pane layout (list | detail | rag-chat)
   - **Tablet:** 2-pane (list collapses, detail + mini chat)
   - **Mobile:** Single pane (full screen detail, bottom sheet for chat)
   
   **Mobile Detail Card Stack:**
   ```
   ┌─────────────────────┐
   │ Claim Header        │ (sticky, show ID + status)
   ├─────────────────────┤
   │ Extracted Data      │ (collapsible sections)
   │ • Patient Info      │
   │ • Medical Codes     │
   │ • Charges           │
   ├─────────────────────┤
   │ Policy Context      │ (RAG results, swipeable)
   ├─────────────────────┤
   │ Decision            │ (prominent, color-coded)
   ├─────────────────────┤
   │ [Action Buttons]    │ (full-width, touch-friendly)
   └─────────────────────┘
   ```

4. **Sidebar Behavior (Responsive)**
   - **Desktop:** Always open (lg+)
   - **Tablet:** Collapsible drawer (md-lg)
   - **Mobile:** Hidden by default, slide-in from left (sm)
   - Hamburger menu icon visible on mobile (≤md)

5. **Chat Panel (Responsive)**
   - **Desktop:** Right sidebar (optional, sticky)
   - **Tablet:** Modal dialog or bottom sheet
   - **Mobile:** Bottom sheet (slide up from bottom, 60% height)
   - Full-screen on small devices if needed

6. **Touch-Friendly Design (Mobile)**
   - **Button sizes:** ≥48px × 48px minimum tap target
   - **Spacing:** 8px minimum between interactive elements
   - **Form inputs:** Large tap targets, proper keyboard handling
   - **Gestures:**
     - Swipe left/right to navigate claims in queue
     - Swipe up/down to collapse/expand sections
     - Long-press for context menus
     - Pinch-zoom for PDFs/images (video evidence)

7. **Responsive Tables & Data Displays**
   - **Desktop:** Full HTML table with sorting/filtering
   - **Tablet:** Simplified table (hide low-priority columns)
   - **Mobile:** Card-based layout with horizontal scroll for key metrics
   
   **Mobile Card Example:**
   ```jsx
   <div className="space-y-3 sm:space-y-0 sm:grid sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
     {claims.map(claim => (
       <MobileClaimCard key={claim.id} claim={claim} />
     ))}
   </div>
   ```

8. **Modal & Dialog Behavior**
   - **Desktop:** Centered modal (max-width: 600px)
   - **Tablet:** Modal with scroll (md+), full-screen on sm
   - **Mobile:** Full-screen modal with close button at top
   - Avoid nested modals on mobile (use wizards instead)

9. **Image & Evidence Gallery (Mobile Optimized)**
   - Responsive image grid:
     - Mobile: 1 column (full-width)
     - Tablet: 2 columns
     - Desktop: 3 columns
   - Lazy-load images (Intersection Observer)
   - Swipeable full-screen viewer on mobile
   - Auto-rotate images based on device orientation

10. **Landscape vs Portrait Orientation**
    - **Portrait (default):** Standard responsive layout
    - **Landscape:**
      - On mobile: Reduce font sizes, collapse sections
      - On tablet: Side-by-side layout becomes possible (2 panes)
      - Store user preference (localStorage)
    - Listen for `orientationchange` events

**Responsive Tailwind CSS Patterns:**

```jsx
// Example: Responsive claim list
<div className="space-y-2 sm:space-y-0 sm:grid sm:grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
  {/* Mobile: Stacked cards */}
  {/* Tablet (md): 2-column grid */}
  {/* Desktop (lg): 3-column grid */}
</div>

// Example: Responsive sidebar + content
<div className="flex flex-col md:flex-row">
  {/* Sidebar: Hidden on mobile (md:block), always hidden until needed */}
  <aside className="hidden md:block md:w-64 lg:w-72 flex-shrink-0">
    {/* Sidebar content */}
  </aside>
  
  {/* Main content: Full width on mobile, grows on desktop */}
  <main className="flex-1 w-full md:min-w-0">
    {/* Main content */}
  </main>
</div>

// Example: Responsive text sizes
<h1 className="text-2xl sm:text-3xl md:text-4xl font-bold">
  Claim Details
</h1>
<p className="text-xs sm:text-sm md:text-base">
  Supporting information
</p>
```

**Mobile Smart App Features:**

1. **Offline Support (Service Worker)**
   - Cache critical UI components
   - Queue actions while offline (approve/reject claims)
   - Sync when reconnected
   - Show offline indicator with sync status

2. **App Shell Architecture**
   - Bottom tab navigation (mobile-only)
   - Top search bar (always accessible)
   - Persona context switcher (sticky on mobile)
   - No full-page reloads (SPA navigation)

3. **Progressive Web App (PWA) Ready**
   - manifest.json for mobile homescreen install
   - Responsive icons (192px, 512px)
   - Splash screen for launch
   - Touch-friendly status bar

4. **Performance Optimizations (Mobile)**
   - Code splitting per route
   - Image optimization (next/image with responsive sizes)
   - Lazy load claim detail sections
   - Virtual scrolling for large lists (10,000+ claims)
   - Minimize JavaScript bundles (target: <150KB core)

5. **Accessibility (Mobile)**
   - Proper heading hierarchy (h1-h6)
   - ARIA labels for screen readers
   - Focus management for modals
   - Color contrast > 4.5:1 for text
   - Larger default text size on small screens

**Component Example: Responsive Claim Card**

```jsx
// components/mobile/ResponsiveClaimCard.tsx
import { useState } from 'react';
import { useMediaQuery } from '@react-hookz/web';

export function ResponsiveClaimCard({ claim }) {
  const [expanded, setExpanded] = useState(false);
  const isMobile = useMediaQuery('(max-width: 640px)');
  const isTablet = useMediaQuery('(max-width: 1024px)');
  
  return (
    <div className="
      bg-white rounded-lg border border-gray-200 p-3 sm:p-4
      hover:shadow-md transition-shadow
      sm:flex sm:items-center sm:justify-between
    ">
      {/* Mobile: Stack layout | Desktop: Flex layout */}
      <div className="flex-1 min-w-0">
        <h3 className="text-sm sm:text-base font-semibold truncate">
          {claim.id}
        </h3>
        <p className="text-xs sm:text-sm text-gray-500 mt-1">
          {claim.type} • ${claim.amount}
        </p>
      </div>
      
      {/* Status badge - responsive sizing */}
      <div className="mt-2 sm:mt-0 sm:ml-4">
        <StatusBadge 
          status={claim.status}
          confidence={claim.confidence}
          compact={isMobile}
        />
      </div>
      
      {/* Action buttons - stacked on mobile, horizontal on tablet+ */}
      <div className="mt-3 sm:mt-0 sm:ml-4 flex flex-col sm:flex-row gap-2">
        <button className="flex-1 sm:flex-none px-3 py-2 text-xs sm:text-sm">
          Review
        </button>
        <button className="flex-1 sm:flex-none px-3 py-2 text-xs sm:text-sm">
          Approve
        </button>
      </div>
    </div>
  );
}
```

**Testing Requirements (Mobile)**

- [ ] Test on real devices (iPhone SE, iPhone 14, iPad, Android phone)
- [ ] Test all breakpoints (320px, 640px, 768px, 1024px, 1280px)
- [ ] Test orientation changes (portrait ↔ landscape)
- [ ] Test touch interactions (tap, swipe, long-press)
- [ ] Test on slow 3G network (simulate with DevTools)
- [ ] Lighthouse audit (target: >90 performance, >95 accessibility)
- [ ] VoiceOver (iOS) and TalkBack (Android) for accessibility
- [ ] Test offline mode and sync behavior
- EligibilityPanel, MedicalRecordsPanel, PolicySearchResults

**Mortgage (components/mortgage/):**
- MortgageWorkbench, DataWorksheet, CalculationsPanel, PolicyChecksPanel
- RiskPanel, DecisionFooter, EvidencePanel

**Chat (components/chat/):** Chat interface with streaming support

---

### AGENTS — AI Processing Pipeline

**Directory:** `agents/`

#### 1. ClaimOrchestratorAgent (agents/orchestrator.py)
Main entry: process_incoming_claim(storage_account, container, blob_name, blob_url, etag)
8-step pipeline (see architecture above).
Also implements: run_extraction_background(), run_analysis_background()

#### 2. Domain Classifier (agents/classifier.py)
Functions: classify_domain_from_text(), determine_submission_type(), select_extraction_tool(), domain_to_storage_prefix()
9 claim domains (keyword-based, no LLM):
- medical_professional, medical_institutional, dental, pharmacy, vision_medical, vision_benefit, reimbursement, life, property

#### 3. BaseSpecialtyAgent (agents/specialty_agents.py) — abstract
method: process(claim_doc) → 8-step pattern:
1. Parse extracted data
2. Validate required fields
3. Look up claim_policies in PostgreSQL
4. Run domain-specific business logic (ICD-10 validation, CPT check, etc.)
5. Apply ClaimRulesEngine
6. Make decision (APPROVE/DENY/REVIEW/PARTIAL_APPROVAL)
7. INSERT into domain-specific PG table
8. Return structured result

**10 concrete agents (AGENT_REGISTRY dict for factory pattern):**
- MedicalProfessionalAgent → claims_medical_professional table
- MedicalInstitutionalAgent → claims_medical_institutional table
- DentalAgent → claims_dental table
- PharmacyAgent → claims_pharmacy table
- VisionMedicalAgent → claims_vision_medical table
- VisionBenefitAgent → claims_vision_benefit table
- ReimbursementAgent → claims_reimbursement table
- LifeClaimAgent → claims_life table
- PropertyClaimAgent → claims_property table
- AutoClaimAgent → claims_auto table (via multimodal module)

Factory: get_specialty_agent(domain, pg_pool)

#### 4. ClaimRulesEngine (agents/rules_engine.py)
method: evaluate(domain, claim_data) → (decision, reasons[])
Decision priority: DENY > REVIEW > PARTIAL_APPROVAL > APPROVE
Global rule: confidenceScore < 0.75 → automatic REVIEW
253 rules loaded from CSV files at agents/rules/{domain}_rules.csv
13 rule domains: medical_professional, medical_institutional, dental, pharmacy, vision_medical, vision_benefit, reimbursement, life, property, auto, fsa, international_health, mortgage

#### 5. HumanReviewAgent (agents/human_review_agent.py)
- escalate(transaction_id, domain, reason, ...) → INSERT document_needs_attention, move blob to DocumentNeedsAttention/
- resolve(attention_id, resolution, reviewer, notes, original_decision)

#### 6. PaymentAgent (agents/payment_agent.py)
- submit_payment(transaction_id, domain, amount, payee, claim_data, claim_doc)
- Idempotent INSERT into payments PG table
- Export JSON to claims/payments/{timestamp}-claim-{number}.json
- Update Cosmos claimDocument.payment.* + append auditTrail

#### 7. ClaimDocumentStore (agents/cosmos_store.py)
Async Cosmos DB CRUD for claimDocuments container.
Methods: create_claim_document(), update_claim_document(), query_by_blob_name(), try_acquire_blob_lock(), release_blob_lock(), query_by_domain(), get_by_transaction_id()

#### 8. Azure AI Foundry Agents (agents/foundry_agent.py, foundry_workflow_agent.py, foundry_runtime.py)
- FoundryClaimAgent: 3 function tools (process_blob_claim, check_claim_status, list_recent_claims)
- FoundryClaimsWorkflowAgent: per-specialty declarative workflow agents
- FoundryRunExecutor: RunHook/ToolHook middleware for observability
- Controlled by AGENT_BACKEND env var (function | foundry | foundry_workflow)

#### 9. Agent System Prompts (agents/prompts.py)
AGENT_PROMPTS dict keyed by agent name:
- "Claim-Orchestrator", "MedicalProfessional-Specialist", "MedicalInstitutional-Specialist", "Dental-Specialist", "Pharmacy-Specialist", "VisionMedical-Specialist", "VisionBenefit-Specialist", "Reimbursement-Specialist", "LifeClaim-Specialist", "Property-Specialist", "AutoClaim-Specialist"
Functions: get_system_prompt(agent_name), get_agent_prompt_for_domain(domain)

---

### DATABASES

#### Cosmos DB
- Database: ClaimsDB
- Container: claimDocuments
- Partition key: /detectedDomain
- Consistency: Session
- Auth: Managed Identity (preferred) or AZURE_COSMOS_KEY

claimDocument schema (all fields):
```json
{
  "id": "uuid",
  "transactionId": "uuid",
  "submissionType": "image|pdf|document|spreadsheet|unknown",
  "detectedDomain": "medical_professional|...",
  "status": "processing|auto-approved|auto-rejected|review-needed|human-approved|human-rejected",
  "extractedData": {},
  "decision": "APPROVE|DENY|REVIEW|PARTIAL_APPROVAL",
  "decisionReason": "string",
  "confidenceScore": 0.0,
  "auditTrail": [{"timestamp":"", "action":"", "actor":"", "details":""}],
  "storageMetadata": {"container":"","blobName":"","blobUrl":"","sourcePath":"","processedPath":""},
  "policyLookupResults": {},
  "agentStatus": {},
  "approval": {"approved":false,"approvedAt":null,"approvedBy":null,"approvalMode":null},
  "payment": {"autoSubmitForPayment":false,"paymentStatus":null,"paymentSubmittedAt":null,"paymentRecordId":null,"paymentExportBlobPath":null},
  "createdAt": "ISO8601",
  "updatedAt": "ISO8601",
  "ingestion": {"blobName":"","blobUrl":"","storageAccount":"","container":"","etag":""}
}
```

#### PostgreSQL (Primary Operational Store)
Version: PostgreSQL 16
Extensions: pgvector, pgcrypto
Bootstrap: auto-run at API startup (agents/db_schema.py)
Connection: asyncpg pool (app/database/pool.py)
SSL: required (sslmode=require)

**39+ tables to create:**

Core:
```sql
CREATE TABLE claim_policies (
  policy_id VARCHAR PRIMARY KEY,
  member_id VARCHAR, member_name VARCHAR, dob DATE, plan_type VARCHAR,
  coverage_status VARCHAR, effective_date DATE, termination_date DATE,
  group_number VARCHAR, employer VARCHAR, network_tier VARCHAR,
  deductible DECIMAL, deductible_met DECIMAL, oop_max DECIMAL, oop_used DECIMAL,
  annual_benefit_max DECIMAL, benefit_used DECIMAL, coinsurance_pct DECIMAL,
  copay DECIMAL, waiting_period_days INT, contestability_months INT,
  created_at TIMESTAMPTZ DEFAULT NOW(), updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE payments (
  payment_id VARCHAR PRIMARY KEY DEFAULT gen_random_uuid()::VARCHAR,
  transaction_id VARCHAR UNIQUE NOT NULL,
  claim_number VARCHAR, domain VARCHAR,
  amount DECIMAL, currency VARCHAR DEFAULT 'USD',
  payee_name VARCHAR, payee_address VARCHAR,
  status VARCHAR DEFAULT 'submitted',
  payload JSONB, export_path VARCHAR,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE document_needs_attention (
  attention_id VARCHAR PRIMARY KEY DEFAULT gen_random_uuid()::VARCHAR,
  transaction_id VARCHAR UNIQUE NOT NULL,
  blob_name VARCHAR, detected_domain VARCHAR, reason VARCHAR,
  confidence_score DECIMAL, assigned_to VARCHAR,
  resolution VARCHAR, resolved_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
```

13 domain claim tables (each with):
- transaction_id VARCHAR UNIQUE NOT NULL
- policy_id VARCHAR REFERENCES claim_policies
- member_id, member_name, member_dob, member_gender (standard demographics)
- date_of_service / incident_date / date_of_death (domain-specific)
- diagnosis_codes JSONB (ICD-10), procedure_codes JSONB (CPT/CDT/NDC)
- billed_amount DECIMAL, approved_amount DECIMAL, deductible_applied DECIMAL, coinsurance_applied DECIMAL, patient_responsibility DECIMAL
- decision VARCHAR, decision_reason TEXT, confidence_score DECIMAL
- raw_extract JSONB
- created_at, updated_at TIMESTAMPTZ

Domain-specific additional columns:
- claims_medical_professional: drg_code, cpt_codes, hcpcs_codes, rendering_provider_npi, place_of_service
- claims_medical_institutional: revenue_codes JSONB, drg_code, admission_date, discharge_date, bill_type
- claims_dental: cdt_codes JSONB, tooth_numbers JSONB, surfaces JSONB, mouth_quadrant
- claims_pharmacy: ndc_code, drug_name, quantity, days_supply, on_formulary BOOLEAN, prior_auth_required BOOLEAN, prior_auth_approved BOOLEAN
- claims_vision_medical: exam_type, lens_type, exam_frequency_exceeded BOOLEAN
- claims_vision_benefit: item_type, item_covered BOOLEAN, exceeds_allowance BOOLEAN, allowance_amount DECIMAL
- claims_reimbursement: receipt_present BOOLEAN, currency_match BOOLEAN, original_currency, exchange_rate DECIMAL
- claims_life: death_cause, death_certificate_present BOOLEAN, beneficiary_name, policy_active_at_death BOOLEAN, within_contestability BOOLEAN
- claims_property: property_address, loss_type, loss_date DATE, estimated_damage DECIMAL, field_adjuster_id
- claims_auto: vehicle_make, vehicle_model, vehicle_year INT, vin, loss_type, at_fault_pct DECIMAL, repair_estimate DECIMAL
- claims_fsa, claims_international_health, claims_mortgage (create analogously)

9 reference code tables:
- icd10_cm (code PK, description, category)
- icd10_pcs (code PK, description, section)
- cpt_codes (code PK, description, category, rvu)
- cdt_codes (code PK, description, category)
- hcpcs_level_ii (code PK, description, category)
- ndc_codes (ndc_code PK, drug_name, manufacturer, dosage_form, strength)
- revenue_codes (code PK, description, category)
- ncpdp_fields (field_id PK, field_name, description)
- life_claim_icd10 (code PK, description, category)

13 rules tables (one per domain, e.g., medical_professional_rules):
- rule_id VARCHAR PRIMARY KEY
- rule_name VARCHAR, rule_description TEXT, condition TEXT, action VARCHAR
- decision_override VARCHAR (APPROVE|DENY|REVIEW|PARTIAL_APPROVAL)
- priority INT, active BOOLEAN DEFAULT true

5 RAG vector tables (one per persona):
- policy_chunks (underwriting)
- health_claims_policy_chunks (life_health_claims)
- claim_policy_chunks (automotive_claims)
- pc_claims_policy_chunks (property_casualty_claims)
- mortgage_policy_chunks (mortgage)

Each: id BIGSERIAL PK, policy_id VARCHAR, chunk_type VARCHAR, chunk_text TEXT, embedding vector(1536), metadata JSONB

3 voice tables:
- voice_sessions (session_id, caller_policy_id, start_time, end_time, transcript_count INT, status)
- voice_transcripts (id, session_id, role VARCHAR, content TEXT, timestamp, tool_calls JSONB)
- voice_document_tokens (token VARCHAR PK, policy_id, created_at, expires_at, used_at)

Runtime config table:
- app_runtime_settings (key VARCHAR PK, value VARCHAR, updated_at TIMESTAMPTZ)
  Seeds: AGENT_BACKEND=function, AUTO_SUBMIT_FOR_PAYMENT=false

---

### APP MODULE STRUCTURE

```
app/
├── config.py                    # Settings dataclasses, load_settings(), validate_settings()
├── personas.py                  # PersonaType enum + PersonaConfig + UNDERWRITING_FIELD_SCHEMA (30+ fields)
├── processing.py                # run_content_understanding_for_files(), run_underwriting_prompts(), run_risk_analysis()
├── openai_client.py             # Azure OpenAI async wrapper
├── content_understanding_client.py  # CU REST client with retry/backoff, 1200+ lines
├── storage.py                   # Application storage (local + azure_blob)
├── storage_providers/           # StorageProvider ABC + LocalStorage + AzureBlobStorage
├── prompts.py                   # load_prompts(), save_prompts() for prompts.json
├── glossary.py                  # Per-persona glossary CRUD (JSON-backed)
├── utils.py                     # setup_logging()
├── large_document_processor.py  # Large doc chunking/summarization with tiktoken budget
├── underwriting_policies.py     # Policy CRUD + RAG reindex trigger
├── claims/
│   ├── api.py                   # /api/claims router (automotive)
│   ├── lh_api.py                # /api/lh-claims router
│   ├── property_api.py          # /api/property-claims router
│   ├── auto_api.py              # additional auto claims routes
│   ├── engine.py                # ClaimsPolicyEngine (DamageAssessment, LiabilityAssessment, FraudAssessment, PayoutAssessment)
│   ├── policies.py              # ClaimsPolicyLoader
│   ├── search.py                # ClaimsPolicySearchService (semantic, pgvector cosine)
│   ├── chunker.py               # Policy text chunker (by paragraph, section)
│   └── indexer.py               # Policy vector indexer
├── database/
│   ├── pool.py                  # asyncpg pool: init_pool(), get_pool()
│   ├── settings.py              # DatabaseSettings dataclass
│   └── client.py                # DB client wrapper
├── rag/
│   ├── service.py               # RAGService orchestrator
│   ├── search.py                # PolicySearchService (pgvector cosine similarity)
│   ├── embeddings.py            # EmbeddingService (text-embedding-3-small, 1536 dims)
│   ├── context.py               # RAGContextBuilder (tiktoken token budget manager)
│   ├── inference.py             # CategoryInference (12 medical categories)
│   ├── indexer.py               # Policy indexer
│   ├── unified_indexer.py       # UnifiedPolicyIndexer (all 5 personas)
│   ├── persona_indexer.py       # Per-persona indexer
│   ├── persona_search.py        # Persona-specific search services
│   ├── router.py                # RAG API router
│   ├── repository.py            # Vector store repository (pgvector CRUD)
│   └── chunker.py               # Text chunking (fixed-size + overlap)
├── mortgage/
│   ├── calculator.py            # MortgageCalculator: GDS, TDS, LTV, amortization table
│   ├── policy_engine.py         # MortgagePolicyEvaluator (OSFI B-20 → Finding objects)
│   ├── risk_analysis.py         # RecommendationEngine (APPROVE/REFER/DECLINE)
│   ├── processor.py             # MortgageDocProcessor (T4, paystub, employment letter)
│   ├── router.py                # /api/mortgage router
│   ├── constants.py             # GDS_LIMIT=0.39, TDS_LIMIT=0.44, LTV_CONVENTIONAL=0.80, LTV_INSURED=0.95, MQR_FLOOR=5.25
│   ├── aggregator.py            # Results aggregator
│   ├── stress_test.py           # Stress test rate calc (max of MQR floor and contract_rate+2%)
│   ├── provenance.py            # Evidence provenance tracking
│   ├── doc_classifier.py        # Document type classifier
│   ├── storage.py               # Mortgage-specific storage
│   └── rag/                     # Mortgage RAG (search + indexer)
└── multimodal/
    ├── processor.py             # MultimodalProcessor (parallel: docs + images + videos)
    ├── aggregator.py            # aggregate_claim_results()
    ├── router.py                # AnalyzerRouter (routes to content understanding)
    ├── repository.py            # ClaimsMediaRepository
    ├── mime_detector.py         # detect_media_type() by extension + magic bytes
    └── extractors/              # DocExtractor, ImageExtractor, VideoExtractor
```

---

### AZURE FUNCTIONS

**Directory:** `functions/`
**Runtime:** Azure Functions v2 Python, deployed as Container App on port 80

```python
# function_app.py
import azure.functions as func
app = func.FunctionApp()

@app.route(route="process_claim", methods=["POST"])
async def ProcessClaim(req: func.HttpRequest) -> func.HttpResponse:
    # Parse storageUrl/subject from JSON body → extract container + blob_name
    # Call run_claim_processing(blob_name, container, backend=AGENT_BACKEND)
    # Return {"status", "transactionId", "domain", "decision"}

@app.route(route="process_property_claim", methods=["POST"])
async def ProcessPropertyClaim(req: func.HttpRequest) -> func.HttpResponse:
    # Temporarily override AZURE_CONTENT_UNDERSTANDING_ANALYZER_ID for property analyzer
    # Call _run_property_orchestrator()
```

Helper: `_get_agent_backend()` — reads app_runtime_settings PG table, falls back to AGENT_BACKEND env var

---

### VOICE AGENT

**Directory:** `voice/`
**Framework:** FastAPI + WebSocket, port 8080

Architecture:
```
Browser microphone (PCM16, 24kHz mono)
  ↔ WebSocket /ws/voice
  ↔ Azure OpenAI Realtime API (gpt-4o-realtime-preview)
      ← Tool calls → PostgreSQL (claim_policies + domain tables)
      ← Tool calls → Azure Communication Services (SMS)
```

Voice config: PCM16, 24kHz, mono, voice=alloy, transcription=whisper-1
VAD: server-side, threshold=0.5, silence=500ms
Persona: "[CUSTOMIZE: SafeHaven Insurance]" representative

5 voice tools:
1. verify_caller(policy_id, member_name) → fuzzy name match against claim_policies
2. check_claim_status(policy_id) → query all 13 domain tables by policy_id
3. submit_voice_claim(policy_id, domain, claim_data) → INSERT with "VOICE-" transaction_id prefix
4. send_document_upload_link(policy_id, phone_number) → generate 24h token → ACS SMS
5. get_policy_details(policy_id) → full claim_policies record

Endpoints:
- GET  /          → voice agent HTML UI (static/index.html)
- GET  /health
- WS   /ws/voice
- GET  /api/sessions
- GET  /api/sessions/{id}/transcript
- GET  /api/upload/validate?token=

Voice UI (voice/static/index.html): single-page with microphone button, audio playback, live transcript, tool result cards, audio level visualizer

---

### PROMPTS AND POLICIES

**Directory:** `prompts/`

Files to create:
- `prompts.json` — L&H underwriting LLM prompts. Structure:
```json
{
  "application_summary": {
    "customer_profile": {"system": "...", "user": "..."},
    "existing_policies": {"system": "...", "user": "..."},
    "family_history": {"system": "...", "user": "..."},
    "hypertension": {"system": "...", "user": "..."},
    "high_cholesterol": {"system": "...", "user": "..."},
    "other_medical_findings": {"system": "...", "user": "..."},
    "other_risks": {"system": "...", "user": "..."}
  },
  "medical_summary": { ... },
  "requirements": {
    "requirements_summary": {"system": "...", "user": "..."}
  }
}
```
All prompts must instruct the LLM to return strict JSON. Translate all content to English, convert measurements to US units.

- `life-health-underwriting-policies.json` — underwriting policy rules (RAG source)
- `life-health-claims-policies.json` — L&H claims adjudication policies
- `automotive-claims-policies.json` — auto claims policies
- `property-casualty-claims-policies.json` — P&C policies
- `mortgage-underwriting-policies.json` — OSFI B-20 rules
- `glossary.json` — per-persona domain glossary terms
- `risk-analysis-prompts.json` — risk analysis prompt templates
- `large-document-prompts.json` — large document processing prompts

Chat prompt engineering: Support 4 structured JSON response types in Ask IQ:
- risk_factors, policy_list, recommendation, comparison

---

### INFRASTRUCTURE (Bicep + azd)

**Directory:** `infra/`
**Tool:** Azure Developer CLI (azd)

`azure.yaml`:
```yaml
name: [CUSTOMIZE: INSURANCE-DOMAIN]
infra:
  provider: bicep
  path: ./infra
  module: main
hooks:
  preprovision:  scripts/preprovision.ps1
  postprovision: scripts/postprovision.ps1
  predeploy:     scripts/package_function.ps1
  postdeploy:    scripts/postdeploy.ps1
services:
  api:
    project: .
    host: containerapp
    docker: Dockerfile
  frontend:
    project: ./frontend
    host: containerapp
    buildArgs:
      - NEXT_PUBLIC_API_URL
      - APPINSIGHTS_CONNECTION_STRING
      - ENTRA_CLIENT_ID
      - ENTRA_TENANT_ID
  claims-function:
    project: ./functions
    host: containerapp
  voice-agent:
    project: ./voice
    host: containerapp
```

`infra/main.bicep` parameters (subscription scope):
- environmentName, location, resourceGroupName
- storageAccountName, aiServicesName, resourceToken
- postgresAdminPassword (secure string)
- principalId (for role assignments)
- agentBackend: 'function' | 'foundry' (default: 'function')
- contentUnderstandingAnalyzerId, propertyClaimsAnalyzerId
- useExistingResourceGroup bool
- deployRealtime bool (gpt-4o-realtime-preview optional)

Azure resources to provision (`infra/resources.bicep`):
1. Log Analytics Workspace (log-${resourceToken})
2. Application Insights (appi-${resourceToken}, web)
3. Container Registry (cr${resourceToken}, Basic, adminUserEnabled: false)
4. Storage Account (Standard_RAGRS, StorageV2) + claims blob container (private, softDelete 7d)
5. User-Assigned Managed Identities: id-api-{token}, id-frontend-{token}, id-func-{token}, id-voice-{token}, id-deploy-{token}
6. Azure AI Services (S0, AIServices kind, allowProjectManagement: true)
   + AI Foundry Project (aiproj-${resourceToken})
7. Model deployments (sequentially):
   - gpt-4.1: 425K TPM, standard
   - gpt-5-mini: 500K TPM, standard
   - text-embedding-3-small: 500K TPM, standard
   - gpt-4.1-mini: 500K TPM, standard
   - text-embedding-3-large: 115K TPM, standard
   - gpt-4o-realtime-preview: if deployRealtime=true
8. Cosmos DB (NoSQL, Serverless, ClaimsDB/claimDocuments, partitionKey=/detectedDomain)
9. Container Apps Environment (Consumption, Log Analytics linked)
10. Container Apps:
    - api: 0.5 CPU / 1Gi, port 80, min 1 replica
    - frontend: 0.5 CPU / 1Gi, port 3000, min 1 replica
    - claims-function: port 80
    - voice-agent: port 8080
11. Function App + storage + hosting plan
12. Event Grid System Topic (Microsoft.Storage, BlobCreated)
    + Event Grid Subscription → claims-function /process_claim
13. Logic Apps (×2):
    - L&H claims: triggered by Event Grid, calls claims-function/process_claim
    - Property claims: triggered by Event Grid, calls claims-function/process_property_claim
14. RBAC role assignments (25+):
    - Managed identities get: Storage Blob Data Contributor, Cognitive Services OpenAI Contributor, AcrPull, Key Vault Secrets User, Cosmos DB Built-in Data Contributor, PostgreSQL Flexible Server AD Admin (as needed)
15. Content Understanding analyzers (Bicep deployment script, idempotent)

Outputs: API_URL, FRONTEND_URL, APPINSIGHTS_CONNECTION_STRING, AZURE_COSMOS_ENDPOINT, POSTGRESQL_HOST, POSTGRESQL_DATABASE, AZURE_KEY_VAULT_NAME, AI_PROJECT_ENDPOINT, etc.

---

### ENVIRONMENT VARIABLES (`.env.example`)

```env
# Azure Content Understanding
AZURE_CONTENT_UNDERSTANDING_USE_AZURE_AD=true
AZURE_CONTENT_UNDERSTANDING_ENDPOINT=https://<ai-services>.cognitiveservices.azure.com
AZURE_CONTENT_UNDERSTANDING_API_KEY=          # optional if Azure AD
AZURE_CONTENT_UNDERSTANDING_ANALYZER_ID=prebuilt-documentSearch
AZURE_CONTENT_UNDERSTANDING_API_VERSION=2025-11-01

# Azure OpenAI
AZURE_OPENAI_ENDPOINT=https://<ai-services>.openai.azure.com
AZURE_OPENAI_API_KEY=                         # optional if Managed Identity
AZURE_OPENAI_DEPLOYMENT_NAME=gpt-4-1
AZURE_OPENAI_API_VERSION=2024-10-21
AZURE_OPENAI_MODEL_NAME=gpt-4.1
AZURE_OPENAI_CHAT_DEPLOYMENT_NAME=gpt-4-1-mini
AZURE_OPENAI_CHAT_MODEL_NAME=gpt-4.1-mini

# Storage
STORAGE_BACKEND=local                         # local | azure_blob
UW_APP_STORAGE_ROOT=data
AZURE_STORAGE_ACCOUNT_NAME=
AZURE_STORAGE_ACCOUNT_KEY=
AZURE_STORAGE_CONTAINER_NAME=[CUSTOMIZE: INSURANCE-DOMAIN-data]

# Database
DATABASE_BACKEND=postgresql                   # postgresql | json
POSTGRESQL_HOST=
POSTGRESQL_PORT=5432
POSTGRESQL_DATABASE=claimsdb
POSTGRESQL_USER=pgadmin
POSTGRESQL_PASSWORD=
POSTGRESQL_SSL_MODE=require

# Claims Processing
AGENT_BACKEND=function                        # function | foundry | foundry_workflow
AUTO_SUBMIT_FOR_PAYMENT=false
AZURE_COSMOS_ENDPOINT=

# RAG
RAG_ENABLED=false
RAG_TOP_K=5
RAG_SIMILARITY_THRESHOLD=0.5
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIMENSIONS=1536

# Voice Agent
AZURE_OPENAI_REALTIME_DEPLOYMENT=gpt-4o-realtime-preview
ACS_CONNECTION_STRING=
SMS_SENDER=+1[CUSTOMIZE: 5555550100]

# Mortgage
MORTGAGE_ENABLED=true
OSFI_MQR_FLOOR_PCT=5.25
GDS_LIMIT_STANDARD=0.39
TDS_LIMIT_STANDARD=0.44

# Azure AI Foundry
AI_PROJECT_ENDPOINT=

# Application Insights
APPLICATIONINSIGHTS_CONNECTION_STRING=

# Frontend (NEXT_PUBLIC_ prefix)
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APPINSIGHTS_CONNECTION_STRING=
NEXT_PUBLIC_ENTRA_CLIENT_ID=
NEXT_PUBLIC_ENTRA_TENANT_ID=

# Entra ID (backend)
ENTRA_CLIENT_ID=
ENTRA_TENANT_ID=

# Frontend URL (for CORS)
FRONTEND_URL=http://localhost:3000
```

---

### CONTAINER SETUP

`Dockerfile` (API):
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --pre -r requirements.txt
COPY . .
EXPOSE 80
CMD ["uvicorn", "api_server:app", "--host", "0.0.0.0", "--port", "80"]
```

`pyproject.toml`:
```toml
[project]
name = "[CUSTOMIZE: underwriting-assistant]"
version = "[CUSTOMIZE: 0.3.0]"
requires-python = ">=3.10"

[project.scripts]
api-server = "api_server:main"

[tool.black]
line-length = 100

[tool.ruff]
line-length = 100
```

`requirements.txt` key dependencies:
```
fastapi>=0.115
uvicorn[standard]
pydantic>=2.0
asyncpg>=0.29
openai>=1.50
azure-identity
azure-storage-blob
azure-cosmos
azure-ai-projects
azure-ai-agents
azure-monitor-opentelemetry
pgvector
tiktoken
numpy
python-multipart
httpx
aiohttp
```

---

### SCRIPTS

**Directory:** `scripts/`

PowerShell scripts:
- `preprovision.ps1` — pre-provision validation/setup
- `postprovision.ps1` — post-provision config (set secrets in Key Vault, configure app settings)
- `package_function.ps1` — copy agents/ + app/ into functions/ before deploy (azd predeploy hook)
- `postdeploy.ps1` — create CU analyzers, seed PostgreSQL, register Foundry agents, Event Grid backfill, smoke test
- `e2e_agent_matrix_test.ps1` — full E2E test matrix across all 13 domains
- `smoke_claims_endpoints.ps1` — smoke test all 60+ API endpoints
- `bootstrap_new_subscription.ps1` — onboarding script for new Azure subscriptions
- `replay_failed_logicapp_runs.ps1` — replay failed Logic App runs from history

Python scripts:
- `setup_all_analyzers.py` — idempotent creation of 8 Content Understanding analyzers
- `setup_foundry_agents.py` — register Azure AI Foundry agents
- `setup_postgresql_rag.py` — init pgvector tables + seed
- `seed_pg8000.py` / `seed_cosmos_sync.py` — seed sample data
- `index_claims_policies.py` / `index_policies.py` / `index_mortgage_policies.py` — policy vector indexing
- `generate_demo_claims.py` — generate demo claim documents
- `reset_all_claims.py` — reset all claim states for demo
- `generate_agent365_manifests.py` — generate M365 Copilot agent manifests

---

### MICROSOFT 365 COPILOT INTEGRATION

**Directory:** `agent365/manifests/`

Create 13 agent manifests (each with manifest.json + agenticUserTemplateManifest.json + color.png + outline.png):
- auto-claims-agent
- claim-orchestrator
- dental-claims-agent
- human-review-agent
- life-claims-agent
- medical-institutional-agent
- medical-professional-agent
- payment-processing-agent
- pharmacy-claims-agent
- property-claims-agent
- reimbursement-agent
- vision-benefit-agent
- vision-medical-agent

blueprint-map.json maps each agent to its API endpoint and capability description.
index.json enumerates all manifests.
Generated by scripts/generate_agent365_manifests.py.

---

### CONTENT UNDERSTANDING ANALYZERS

8 custom Azure AI Content Understanding analyzers to create via REST API:
1. `prebuilt-documentSearch` — general documents (L&H claims default)
2. `propertyClaimsDocAnalyzer` — property damage reports
3. `autoClaimsDocAnalyzer` — auto claims (PDF)
4. `autoClaimsImageAnalyzer` — vehicle damage photos
5. `autoClaimsVideoAnalyzer` — dashcam/video footage
6. `mortgageDocAnalyzer` — T4, paystub, employment letter
7. `lifeHealthClaimsAnalyzer` — L&H claims documents
8. `underwritingAnalyzer` — APS, medical records

Each analyzer has a JSON schema (lifeHealthClaimsAnalyzer-v2-schema.json pattern) specifying extraction fields.

---

### TESTS

**Directory:** `tests/`
**Framework:** pytest

35+ test files organized by feature:
- test_config.py — Settings validation
- test_auto_claims_phase1_config.py through phase9_migrations.py — Automotive claims lifecycle
- test_mortgage_phase1_config.py through phase11_migrations.py — Mortgage module lifecycle
- test_glossary_phase1_data.py through phase5_ui.py — Glossary feature
- test_phase3_search.py, test_phase4_chat.py — RAG search and chat
- test_policy_file_locations.py — Policy file resolution
- test_postgresql_rag.py — pgvector integration
- test_retrieval_improvements.py — RAG quality
- check_indexes.py — DB index verification

tests/fixtures/ — sample claim documents, policies, expected outputs

---

### SECURITY ARCHITECTURE

1. **Managed Identity** — 5 User-Assigned MIs, one per service (api, frontend, func, voice, deploy-script). No client secrets or service principal passwords in code.
2. **Key Vault** — 4 secrets: postgres-password, appinsights-connection-string, ai-services-key, storage-account-key
3. **RBAC** — 25+ scoped role assignments. Principle of least privilege.
4. **PostgreSQL** — SSL required (sslmode=require). Azure AD authentication for app MI.
5. **Container Registry** — Image pull via MI (no admin credentials).
6. **Voice tokens** — 24-hour expiry, single-use, hashed storage.
7. **CORS** — strict allowlist per Container App.
8. **Frontend auth** — MSAL v3 (@azure/msal-browser) with Entra ID (optional, configurable).

---

### OBSERVABILITY

- Azure Monitor OpenTelemetry configured at API startup
- @microsoft/applicationinsights-web in frontend
- lib/consoleInterceptor.ts — patches console.log/warn/error to forward to App Insights
- agents/agent_observability.py — RunHook/ToolHook middleware for Foundry agent traces
- All claim processing steps logged to auditTrail[] in Cosmos claimDocument
- PostgreSQL query timing via asyncpg

---

### DATA SEEDING

On first startup (postdeploy.ps1 / postprovision.ps1):
1. Run setup_all_analyzers.py — create 8 CU analyzers
2. Run seed_pg8000.py — seed 36 sample policies in claim_policies, 21 reference code rows, 253 rules across 13 domain rules tables
3. Run index_claims_policies.py + index_policies.py + index_mortgage_policies.py — embed and index all policy documents into pgvector
4. Run setup_foundry_agents.py — register Foundry agents (if AGENT_BACKEND=foundry)
5. Run generate_agent365_manifests.py — generate M365 manifests with live API URL

---

### CUSTOMIZATION GUIDE

Replace these values throughout the project:
- `[CUSTOMIZE: INSURANCE-DOMAIN-FSI]` → your project/repo name
- `[CUSTOMIZE: underwriting-assistant]` → your Python package name
- `[CUSTOMIZE: Your Company Name]` → your organization
- `[CUSTOMIZE: SafeHaven Insurance]` → your voice agent persona name/brand
- `[CUSTOMIZE: INSURANCE-DOMAIN-data]` → your blob container name
- `[CUSTOMIZE: 5555550100]` → your SMS sender phone number
- `[CUSTOMIZE: eastus]` → your preferred Azure region
- `[CUSTOMIZE: dev | staging | prod]` → your environment name
- `[CUSTOMIZE: 0.3.0]` → your starting version

To narrow scope, you can omit:
- Voice agent (remove voice/ dir and voice-agent service from azure.yaml)
- Mortgage module (set MORTGAGE_ENABLED=false, remove app/mortgage/)
- Agent365 manifests (remove agent365/ dir)
- Foundry backend (set AGENT_BACKEND=function only)
- Property claims (remove property_api.py and property Logic App)

To expand scope, consider:
- Adding new claim domains (create new SpecialtyAgent + PG table + rules CSV + CU analyzer)
- Adding new personas (add to PersonaType enum + prompts.json + RAG table)
- Multi-tenant support (add tenant_id to all PG tables + Cosmos partitioning)
- Real-time claims dashboard (add WebSocket endpoint + React streaming UI)
```

---

## QUICK-START COMMANDS

```bash
# 1. Clone and set up Python env
python -m venv .venv && .venv\Scripts\activate
pip install --pre -r requirements.txt

# 2. Set up frontend
cd frontend && pnpm install && cd ..

# 3. Copy and fill environment
cp .env.example .env
# Edit .env with your Azure resource endpoints

# 4. Start API (local mode, JSON backend)
STORAGE_BACKEND=local DATABASE_BACKEND=json uvicorn api_server:app --reload --port 8000

# 5. Start frontend
cd frontend && pnpm dev

# 6. Deploy to Azure
azd auth login
azd up
```

---

## KEY DESIGN DECISIONS TO PRESERVE

1. **Event-driven intake**: Never poll storage. Always use Event Grid → Logic App → Function HTTP trigger.
2. **Idempotency**: Blob lock + dedup check in Cosmos before processing. `transaction_id UNIQUE` in all PG tables.
3. **Confidence routing**: 0.50 threshold for human review, 0.75 for auto-approve without rules override.
4. **Decision priority**: DENY > REVIEW > PARTIAL_APPROVAL > APPROVE (rules engine can only escalate, not de-escalate).
5. **Managed Identity everywhere**: No API keys in environment variables in production. Use Managed Identity + Key Vault.
6. **pgvector for RAG**: One vector table per persona, 1536 dimensions, cosine similarity, RAG_TOP_K=5 default.
7. **Strict JSON prompts**: All LLM calls use structured output (strict JSON). Translate to English, US units.
8. **Modular router lazy-loading**: Routers imported with importlib at startup for graceful degradation if a module is missing.
9. **Background processing**: All long-running operations (extract, analyze, process) run in FastAPI BackgroundTasks, immediately returning 202 Accepted.
10. **Dual database writes**: Every claim is written to both Cosmos DB (event/document store) and PostgreSQL (operational, queryable). Cosmos is source-of-truth for event history; PostgreSQL for analytics and rules.

---

## ARCHITECTURE ENHANCEMENT: MCP (Model Context Protocol) Integration v2.0

### VISION: Copilot-Native Insurance Platform

The entire platform is architected to be **MCP-first**, enabling GitHub Copilot and other AI agents to interact with insurance claims processing through standardized protocol endpoints. This eliminates silos between UI agents and backend services.

### MCP RESOURCE & TOOL REGISTRATION

**File:** `api/mcp_server.py` (NEW)

```python
from mcp.server import Server
from mcp.types import Resource, Tool, TextContent
from fastapi import FastAPI

class InsuranceMCPServer:
    def __init__(self, fastapi_app: FastAPI):
        self.app = fastapi_app
        self.mcp_server = Server("insurance-claims-mcp")
        
    def register_resources(self):
        # Claim resources
        self.mcp_server.resource(
            uri_template="claims://{domain}/{claim_id}",
            name="Insurance Claim",
            description="Access and manage insurance claims by domain and ID"
        )
        # Policy resources
        self.mcp_server.resource(
            uri_template="policies://{persona}/{policy_id}",
            name="Insurance Policy",
            description="Retrieve policy documents and coverage details"
        )
        # Glossary resources
        self.mcp_server.resource(
            uri_template="glossary://{persona}/{term}",
            name="Domain Glossary",
            description="Get definitions and abbreviations for insurance terms"
        )
        # ACA Sandbox resources
        self.mcp_server.resource(
            uri_template="sandbox://projection/{claim_id}",
            name="Actuarial Projection",
            description="Run claims severity and financial impact projections"
        )
    
    def register_tools(self):
        # Claims processing tools
        self.mcp_server.tool(
            name="analyze_claim",
            description="Analyze a claim document with ML/LLM and return structured decision",
            inputSchema={
                "type": "object",
                "properties": {
                    "claim_id": {"type": "string"},
                    "domain": {"type": "string", "enum": ["medical_professional", "dental", "auto", "property", "life"]},
                    "include_rag_context": {"type": "boolean", "default": True}
                },
                "required": ["claim_id", "domain"]
            }
        )
        # Projection tools
        self.mcp_server.tool(
            name="run_actuarial_projection",
            description="Run ACA Sandbox projection for claims severity, IBNR, or stress testing",
            inputSchema={...}
        )
        # Policy search tools
        self.mcp_server.tool(
            name="search_policies_rag",
            description="Query policy vector index for coverage details",
            inputSchema={...}
        )
        # Payment tools
        self.mcp_server.tool(
            name="initiate_payment",
            description="Trigger payment processing for approved claims",
            inputSchema={...}
        )
```

**Integration with FastAPI:**

```python
@app.on_event("startup")
async def startup_mcp():
    mcp_server = InsuranceMCPServer(app)
    mcp_server.register_resources()
    mcp_server.register_tools()
    
    # Expose MCP protocol endpoint
    @app.post("/mcp/call")
    async def mcp_call(request: MCPRequest):
        """
        Generic MCP protocol endpoint.
        Receives MCP-formatted requests and routes to appropriate handlers.
        """
        return await mcp_server.handle_request(request)
    
    @app.get("/mcp/discover")
    async def mcp_discover():
        """Discover available MCP resources and tools for Copilot registration"""
        return mcp_server.get_catalog()
```

---

## AGENT-ONLY ENDPOINT PROTECTION WITH DECORATORS

### Motivation
Not all REST endpoints should be callable by human users or external systems. Some endpoints (payment initiation, bulk deletion, advanced projections) should only be callable by authenticated AI agents.

### Implementation: `@agent_only` Decorator

**File:** `api/decorators.py` (NEW)

```python
from functools import wraps
from fastapi import Request, HTTPException, Depends
from typing import Optional
import jwt

ALLOWED_AGENT_HEADERS = {
    "X-Agent-ID",
    "X-MCP-Client",
    "Authorization"  # Bearer token from Copilot
}

class AgentIdentity:
    def __init__(self, agent_id: str, agent_type: str, issuer: str):
        self.agent_id = agent_id
        self.agent_type = agent_type  # "copilot" | "foundry" | "custom"
        self.issuer = issuer

async def verify_agent_identity(request: Request) -> AgentIdentity:
    """
    Extract and verify agent identity from request headers.
    Checks:
    1. X-Agent-ID header or MCP protocol indicator
    2. Authorization Bearer token (JWT from Copilot or internal service)
    3. IP whitelist (if configured)
    """
    agent_id = request.headers.get("X-Agent-ID")
    mcp_client = request.headers.get("X-MCP-Client")
    auth = request.headers.get("Authorization")
    
    if not (agent_id or mcp_client or auth):
        raise HTTPException(status_code=401, detail="Agent identification required")
    
    if auth and auth.startswith("Bearer "):
        token = auth[7:]
        try:
            payload = jwt.decode(token, settings.JWT_PUBLIC_KEY, algorithms=["RS256"])
            return AgentIdentity(
                agent_id=payload.get("sub"),
                agent_type=payload.get("agent_type", "unknown"),
                issuer=payload.get("iss")
            )
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=403, detail="Invalid agent token")
    
    return AgentIdentity(agent_id=agent_id or mcp_client, agent_type="custom", issuer="header")

def agent_only(agent_types: Optional[list] = None):
    """
    Decorator to restrict endpoint to AI agents only.
    
    Usage:
        @router.post("/api/claims/{id}/payment")
        @agent_only(agent_types=["copilot", "foundry"])
        async def initiate_payment(id: str, request: ClaimPaymentRequest):
            ...
    
    Parameters:
        agent_types: List of allowed agent types. If None, any agent is allowed.
                    Examples: ["copilot", "foundry", "custom_orchestrator"]
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, request: Request, **kwargs):
            # Extract agent identity from request context (set by middleware)
            agent = getattr(request.state, "agent_identity", None)
            if not agent:
                raise HTTPException(
                    status_code=401,
                    detail="This endpoint requires agent authentication"
                )
            
            if agent_types and agent.agent_type not in agent_types:
                raise HTTPException(
                    status_code=403,
                    detail=f"Agent type '{agent.agent_type}' not allowed for this operation"
                )
            
            # Log agent interaction for audit trail
            logger.info(
                "agent_access",
                extra={
                    "agent_id": agent.agent_id,
                    "agent_type": agent.agent_type,
                    "endpoint": request.url.path,
                    "method": request.method
                }
            )
            
            return await func(*args, request=request, **kwargs)
        return wrapper
    return decorator

# Middleware to attach agent identity to all requests
@app.middleware("http")
async def agent_identity_middleware(request: Request, call_next):
    try:
        agent = await verify_agent_identity(request)
        request.state.agent_identity = agent
    except HTTPException:
        # Non-agent request, continue without identity
        request.state.agent_identity = None
    return await call_next(request)
```

### Protected Endpoint Examples

```python
# Only accessible by AI agents
@router.post("/api/claims/{id}/payment", tags=["Claims", "Agent-Only"])
@agent_only(agent_types=["copilot", "foundry"])
async def initiate_claim_payment(
    id: str,
    request: ClaimPaymentRequest,
    http_request: Request
):
    """
    [AGENT-ONLY] Initiate payment for an approved claim.
    Only AI agents can trigger payments.
    
    MCP Tool: "initiate_payment"
    """
    agent = http_request.state.agent_identity
    return await payment_service.process_payment(id, request, initiated_by=agent.agent_id)

# Projection analysis (agent-only by design)
@router.post("/api/sandbox/projection", tags=["Analytics", "Agent-Only"])
@agent_only()
async def run_actuarial_projection(
    request: ActuarialProjectionRequest,
    http_request: Request
):
    """
    [AGENT-ONLY] Run claims severity projection using ACA Sandbox.
    Returns financial impact and IBNR estimates.
    
    MCP Tool: "run_actuarial_projection"
    """
    return await sandbox_service.project_claims_impact(request)

# Standard endpoints (accessible to all)
@router.get("/api/claims/{id}", tags=["Claims"])
async def get_claim_detail(id: str):
    """Retrieve claim details. Accessible to UI and agents."""
    return await claim_service.get_claim(id)
```

---

## AZURE COSMOS ANALYTICS SANDBOX INTEGRATION

### Vision: Production Actuarial Intelligence

Inspired by **ActuaryIQ**, the platform integrates Azure Cosmos Analytics Sandbox (ACA Sandbox) to enable real-time actuarial projections, financial impact modeling, and stress testing—all accessible via MCP tools and REST APIs.

### Use Cases
1. **Claims Severity Projection** — Given a new claim, project financial impact across claim history
2. **IBNR Estimation** — Incurred But Not Reported reserves estimation
3. **Stress Testing** — "What if" analysis for policy cohorts
4. **Economic Sensitivity** — Interest rate, inflation impacts on reserve adequacy
5. **Fraud Pattern Detection** — Anomaly detection across claim triangle

### Architecture

**File:** `agents/aca_sandbox_agent.py` (NEW)

```python
from azure.cosmos import CosmosClient
from typing import Dict, List, Any
import pandas as pd
import asyncio

class ACAProjectionAgent:
    """
    Azure Cosmos Analytics (Sandbox) agent for actuarial projections.
    Executes Kusto Query Language (KQL) queries against Cosmos analytical store.
    """
    
    def __init__(self, cosmos_endpoint: str, cosmos_key: str):
        self.client = CosmosClient(cosmos_endpoint, cosmos_key)
        self.database = self.client.get_database_client("claims_analytics")
    
    async def project_claim_severity(
        self,
        claim_id: str,
        claim_type: str,
        amount: float,
        metadata: Dict[str, Any]
    ) -> Dict:
        """
        Project financial impact of a single claim.
        
        Steps:
        1. Retrieve historical claims in same category
        2. Calculate severity distribution (parametric or empirical)
        3. Run Monte Carlo simulation (10,000 runs)
        4. Return percentile estimates (p50, p75, p95, p99)
        5. Compare to initial estimate
        """
        
        # KQL: Historical severity analysis
        kql_query = f"""
        claimDocuments
        | where domain == "{claim_type}"
        | where payment_amount > 0
        | project payment_amount, claim_date = todatetime(metadata.submission_date)
        | make-series avg(payment_amount) default=0 on claim_date from ago(2y) to now() step 7d
        """
        
        historical_data = await self._execute_kql(kql_query)
        
        # Fit severity distribution (Lognormal, Pareto, etc.)
        distribution_params = self._fit_severity_distribution(historical_data)
        
        # Monte Carlo projection
        simulations = self._monte_carlo_severity(
            amount=amount,
            distribution_params=distribution_params,
            num_simulations=10000
        )
        
        return {
            "claim_id": claim_id,
            "base_amount": amount,
            "projected_percentiles": {
                "p50": float(np.percentile(simulations, 50)),
                "p75": float(np.percentile(simulations, 75)),
                "p95": float(np.percentile(simulations, 95)),
                "p99": float(np.percentile(simulations, 99))
            },
            "distribution_type": distribution_params["type"],
            "historical_context": {
                "mean": float(np.mean(historical_data)),
                "std": float(np.std(historical_data)),
                "count": len(historical_data)
            },
            "risk_level": self._categorize_risk(np.percentile(simulations, 95), np.mean(historical_data))
        }
    
    async def estimate_ibnr(
        self,
        claim_type: str,
        lookback_months: int = 24
    ) -> Dict:
        """
        Estimate Incurred But Not Reported (IBNR) reserves using development triangle.
        
        Uses Cosmos analytical store to query claims by incurred month and development month.
        """
        
        kql_query = f"""
        claimDocuments
        | where domain == "{claim_type}"
        | where submission_date >= ago({lookback_months}d)
        | project
            incurred_month = startofmonth(todatetime(metadata.incident_date)),
            development_month = startofmonth(todatetime(metadata.last_update_date)),
            paid_amount = payment_amount,
            reserve_amount = (estimated_loss - payment_amount)
        | summarize
            total_paid = sum(paid_amount),
            total_reserved = sum(reserve_amount)
            by incurred_month, development_month
        | sort by incurred_month asc, development_month asc
        """
        
        triangle_data = await self._execute_kql(kql_query)
        
        # Use Mack method for IBNR estimation
        ibnr_estimate = self._mack_chain_ladder(triangle_data)
        
        return {
            "claim_type": claim_type,
            "lookback_months": lookback_months,
            "estimated_ibnr": ibnr_estimate["total_ibnr"],
            "confidence_interval": {
                "lower": ibnr_estimate["lower_bound"],
                "upper": ibnr_estimate["upper_bound"]
            },
            "by_incurred_month": ibnr_estimate["by_month"]
        }
    
    async def stress_test_cohort(
        self,
        cohort_filters: Dict[str, Any],
        scenarios: List[Dict[str, float]]
    ) -> Dict:
        """
        Stress test a cohort of claims under different economic scenarios.
        
        Scenarios: [
            {"inflation_rate": 0.03, "rate_change": 0.01, "label": "Base Case"},
            {"inflation_rate": 0.05, "rate_change": 0.02, "label": "High Inflation"},
            {"inflation_rate": 0.01, "rate_change": -0.01, "label": "Deflation"}
        ]
        """
        
        cohort_query = f"""
        claimDocuments
        | where domain in ({cohort_filters['domains']})
        | where state in ({cohort_filters['states']})
        | summarize
            claim_count = dcount(claim_id),
            total_exposure = sum(exposure_amount),
            avg_severity = avg(payment_amount)
            by claim_type
        """
        
        cohort_data = await self._execute_kql(cohort_query)
        
        stress_results = {}
        for scenario in scenarios:
            adjusted_severity = cohort_data['avg_severity'] * (1 + scenario['inflation_rate'])
            adjusted_reserves = cohort_data['total_exposure'] * (1 + scenario['rate_change'])
            
            stress_results[scenario['label']] = {
                "projected_severity": adjusted_severity,
                "projected_reserves": adjusted_reserves,
                "reserve_adequacy_ratio": adjusted_reserves / adjusted_severity if adjusted_severity > 0 else 1.0
            }
        
        return {
            "cohort": cohort_filters,
            "base_metrics": cohort_data,
            "scenarios": stress_results
        }
    
    async def _execute_kql(self, query: str) -> List[Dict]:
        """Execute KQL query against Cosmos analytical store."""
        # Implementation: Call Cosmos analytical endpoint
        pass
    
    def _fit_severity_distribution(self, data: List[float]) -> Dict:
        """Fit parametric distribution to historical severity data."""
        # Use scipy.stats to fit Lognormal, Pareto, Gamma, etc.
        pass
    
    def _monte_carlo_severity(self, amount: float, distribution_params: Dict, num_simulations: int) -> np.ndarray:
        """Run Monte Carlo simulation for severity projection."""
        # Draw samples from fitted distribution, adjust by base amount
        pass
    
    def _categorize_risk(self, p95: float, historical_mean: float) -> str:
        """Classify risk level based on tail risk."""
        if p95 / historical_mean > 1.5:
            return "High"
        elif p95 / historical_mean > 1.2:
            return "Medium"
        else:
            return "Low"
    
    def _mack_chain_ladder(self, triangle_data: pd.DataFrame) -> Dict:
        """Mack method for IBNR estimation from development triangle."""
        pass
```

### REST Endpoints for Sandbox Projections

```python
@router.post("/api/sandbox/projection/claim-severity", tags=["Sandbox", "Agent-Only"])
@agent_only()
async def project_claim_severity(request: ClaimSeverityProjectionRequest):
    """
    Project financial impact of a claim using ACA Sandbox.
    
    Returns percentile estimates, risk categorization, and historical context.
    MCP Tool: "run_actuarial_projection"
    """
    result = await aca_agent.project_claim_severity(
        claim_id=request.claim_id,
        claim_type=request.claim_type,
        amount=request.amount,
        metadata=request.metadata
    )
    return {"status": "ok", "projection": result}

@router.get("/api/sandbox/ibnr/{claim_type}", tags=["Sandbox"])
async def estimate_ibnr(claim_type: str, lookback_months: int = 24):
    """
    Estimate IBNR reserves for a claim type using development triangle (Mack method).
    
    Accessible to UI and agents for reporting.
    """
    result = await aca_agent.estimate_ibnr(claim_type, lookback_months)
    return {"status": "ok", "ibnr_estimate": result}

@router.post("/api/sandbox/stress-test", tags=["Sandbox", "Agent-Only"])
@agent_only()
async def stress_test_cohort(request: StressTestRequest):
    """
    [AGENT-ONLY] Run stress test on claims cohort under multiple scenarios.
    
    MCP Tool: "stress_test_claims"
    """
    result = await aca_agent.stress_test_cohort(
        cohort_filters=request.cohort_filters,
        scenarios=request.scenarios
    )
    return {"status": "ok", "stress_test": result}
```

---

## ENHANCED DOCUMENTATION ARCHITECTURE

The platform ships with **3-tier documentation** for maximum clarity and customer success:

### Tier 1: API Reference Documentation
**File:** `docs/API_REFERENCE.md` (AUTO-GENERATED from OpenAPI/FastAPI)

```bash
# Auto-generate from FastAPI OpenAPI spec
python -m fastapi.openapi_utils.generate_docs api_server:app --output docs/API_REFERENCE.md
```

Includes:
- All 60+ endpoints with request/response schemas
- Auth requirements (agent-only indicators)
- Code examples in Python, JavaScript, cURL
- MCP resource/tool mapping

### Tier 2: Architecture Runbooks
**Files in `docs/runbooks/`:**
- `CLAIMS_PROCESSING_FLOW.md` — Step-by-step claim intake to payment
- `RAG_CONFIGURATION.md` — How to configure and test RAG for new persona
- `ADDING_NEW_DOMAIN.md` — How to add a new claim domain
- `MCP_INTEGRATION.md` — How to register new MCP tools
- `ACA_SANDBOX_SETUP.md` — How to configure and test projections
- `SECURITY_HARDENING.md` — Production security checklist
- `MONITORING_ALERTS.md` — Setting up alerts in Azure Monitor
- `DISASTER_RECOVERY.md` — DR procedures and runbooks

### Tier 3: Customer/Demo SOP Playbooks
**Files in `docs/playbooks/`:**
- `DEMO_CLAIMS_WALKTHROUGH.md` — Step-by-step UI walkthrough
- `DEMO_COPILOT_INTEGRATION.md` — Showing Copilot agent in action
- `DEMO_ACA_PROJECTIONS.md` — Live actuarial projection demo
- `KNOWN_LIMITATIONS.md` — Transparency on what's not yet implemented
- `SUPPORT_ESCALATION_GUIDE.md` — How to escalate issues

### Tier 4: Glossary & Terminology
**File:** `docs/GLOSSARY.md` (with search)
- Cross-references to insurance industry standards
- Links to relevant endpoint documentation
- Examples of usage in context

### Documentation Gen Script

**File:** `scripts/generate_documentation.py` (NEW)

```python
#!/usr/bin/env python3
"""
Generate comprehensive documentation from:
1. FastAPI OpenAPI schema → API reference
2. Source code docstrings → Runbooks
3. README templates → Playbooks
"""

import subprocess
import os
from pathlib import Path

def generate_api_docs():
    """Generate API reference from FastAPI OpenAPI"""
    subprocess.run([
        "python", "-m", "openapi", "to", "markdown",
        "api_server:app",
        "--output", "docs/API_REFERENCE.md"
    ])

def generate_runbooks():
    """Copy/process runbooks from templates"""
    templates_dir = Path("docs/templates/runbooks")
    output_dir = Path("docs/runbooks")
    output_dir.mkdir(exist_ok=True)
    
    for template in templates_dir.glob("*.md.template"):
        content = template.read_text()
        # Substitute env vars, endpoint URLs, etc.
        content = content.replace("${API_URL}", os.getenv("API_URL", "http://localhost:8000"))
        (output_dir / template.stem.replace(".template", "")).write_text(content)

def generate_index():
    """Generate docs/INDEX.md with links to all documentation"""
    pass

if __name__ == "__main__":
    generate_api_docs()
    generate_runbooks()
    generate_index()
    print("✅ Documentation generated to docs/")
```

---

## DEMO FEATURES & CUSTOMER VALUE SHOWCASE

See companion file: **`DEMO_FEATURES_SHOWCASE.md`** (generated separately)