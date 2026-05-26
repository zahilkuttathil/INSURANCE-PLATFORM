# 🏢 Insurance Domain FSI Platform v2.0 — Enhanced Implementation Prompt

> **For New Repository Setup**  
> Use this prompt to guide implementation in your new GitHub repository with full architectural vision, supporting documentation, and industry best practices.

---

## 📋 EXECUTIVE OVERVIEW

Build a **production-grade, multi-persona AI-powered Insurance Domain Platform** for the Financial Services Industry (FSI) on Microsoft Azure. The platform automates end-to-end claims intake, triage, adjudication, and payment across 5 workbench personas using:

- ✅ Event-driven document processing
- ✅ Deterministic rules engines  
- ✅ Large language models & RAG
- ✅ Enterprise AI integration (MCP/Copilot)
- ✅ Mobile-first responsive UI (all devices)
- ✅ Actuarial intelligence (ACA Sandbox)
- ✅ Production-grade security & compliance

**Key Enhancement (v2.0):**
- Multi-layer documentation system (API docs, runbooks, SOP playbooks)
- All REST APIs natively exposed as MCP endpoints for Copilot agent integration
- `@agent_only` decorator to restrict endpoints from non-AI callers
- Azure Cosmos Analytics Sandbox for actuarial projections & stress-testing
- First-class MCP resource management for Copilot discovery
- Mobile-first responsive design (320px-1536px, all devices)
- Demo-ready features with customer value showcases

---

## 🎯 PROJECT IDENTITY

```
Project Name:     Insurance Domain FSI Platform
Code Name:        INSURANCE-DOMAIN-FSI
Python Package:   underwriting-assistant
Version:          2.0.0
Organization:     [Your Company]
Azure Region:     eastus (customize)
Environment:      dev | staging | prod
Status:           Enterprise Ready
```

---

## 👥 5 CORE PERSONAS

### 1️⃣ **Life & Health Underwriting**
- Analyze APS (Attending Physician Statements) & application documents
- Surface medical risks, impairments, underwriting requirements
- Output: JSON with customer profile, existing policies, family history, medical findings, requirements

### 2️⃣ **Life & Health Claims** 
- Process & adjudicate **8 claim types:**
  - Medical Professional (CMS-1500/HCFA, ICD-10-CM, CPT/HCPCS)
  - Medical Institutional (UB-04, DRG codes, ICD-10-PCS)
  - Dental (ADA form, CDT codes, tooth numbers)
  - Pharmacy (NCPDP, NDC codes, formulary/prior-auth)
  - Vision Medical (exam frequency rules)
  - Vision Benefit (optical items, allowance checks)
  - Reimbursement (receipt validation, currency matching)
  - Life (death benefit, death certificate, contestability 2yr)

### 3️⃣ **Automotive Claims**
- Multimodal support (PDF, images, video)
- Damage assessment, liability analysis, fraud detection, payout calculation

### 4️⃣ **Property & Casualty Claims**
- Property damage claims, loss type classification
- Field adjuster report processing

### 5️⃣ **Mortgage Underwriting**
- Canadian OSFI B-20 compliance
- GDS ≤ 39%, TDS ≤ 44%, LTV ≤ 80% (conventional) / 95% (insured)
- MQR floor 5.25%
- Process: T4, paystub, employment letter documents

---

## 🏗️ ARCHITECTURE OVERVIEW

### Event-Driven Microservices on Azure Container Apps

```
Document Upload (Azure Blob Storage)
    ↓
Event Grid Trigger (BlobCreated)
    ↓
Logic App (L&H or Property)
    ↓
Azure Function HTTP (POST /process_claim)
    ↓
ClaimOrchestratorAgent (8-Step Pipeline):
    1. Dedup check (Cosmos DB)
    2. Distributed blob lock (Cosmos DB)
    3. Submission type detection (file extension)
    4. Blob download (Azure Storage)
    5. Content extraction (Azure AI)
    6. Domain classification (keyword-based, 9 domains)
    7. Cosmos DB claimDocument creation
    8. Confidence routing:
       - ≥ 0.50 → SpecialtyAgent → RulesEngine → Decision → PostgreSQL → Payment
       - < 0.50 → HumanReviewAgent → document_needs_attention table
    ↓
Decision & Payment Processing
```

### 4 Containerized Services

| Service | Framework | Port | Purpose |
|---------|-----------|------|---------|
| `api` | FastAPI 0.115+ | 80 | Backend API (60+ endpoints) |
| `frontend` | Next.js 14 | 3000 | Multi-persona workbench UI |
| `claims-function` | Azure Functions v2 | 80 | HTTP triggers for Logic App |
| `voice-agent` | FastAPI + WebSocket | 8080 | Real-time voice AI |

---

## 🔧 TECHNOLOGY STACK

### Backend
- **Framework:** FastAPI 0.115+, Python 3.10+, Uvicorn
- **Database:** PostgreSQL (primary claims DB), Azure Cosmos DB (document store)
- **Storage:** Azure Blob Storage (documents), Azure Queue Storage (events)
- **Authentication:** JWT tokens, OAuth 2.0 (agents)
- **Testing:** pytest, pytest-asyncio
- **ORM:** SQLAlchemy async or asyncpg direct

### Frontend
- **Framework:** Next.js 14 with TypeScript
- **Styling:** Tailwind CSS 3.4+ (mobile-first responsive)
- **UI Components:** Custom component library (100% responsive)
- **State:** React hooks + optional Context/Zustand
- **Testing:** Jest, React Testing Library
- **PWA:** Service Worker, offline support
- **Performance:** Image optimization, lazy loading, code splitting

### Cloud Infrastructure
- **Compute:** Azure Container Apps (auto-scaling)
- **Container Registry:** Azure Container Registry (ACR)
- **Database:** Azure Database for PostgreSQL Flexible Server
- **Document Store:** Azure Cosmos DB (NoSQL)
- **Storage:** Azure Blob Storage (documents), Azure Queues (events)
- **Messaging:** Azure Service Bus / Event Hub (optional)
- **Monitoring:** Azure Application Insights, Log Analytics
- **Secrets:** Azure Key Vault
- **Deployment:** GitHub Actions / Azure DevOps

### AI & Integration
- **LLM:** Azure OpenAI GPT-4, GPT-3.5-turbo
- **RAG:** LangChain, FAISS / Pinecone
- **MCP:** Model Context Protocol (standardized agent integration)
- **Voice:** Azure Speech Services (transcription, TTS)
- **Document Understanding:** Azure AI Content Understanding

---

## 📚 SUPPORTING DOCUMENTATION

This enhanced prompt references **11 comprehensive supporting documents** created by enterprise architects, cloud experts, and insurance domain specialists. Reference these during implementation:

### 🎯 START HERE
1. **PROJECT_RECREATION_PROMPT.md** (66 KB) — Master specification with all v2.0 enhancements
2. **MASTER_FILE_INDEX.md** (14 KB) — Navigation hub for all documents

### 📐 ARCHITECTURE & DESIGN
3. **docs/MCP_AND_AGENT_SECURITY_REFERENCE.md** (29 KB)
   - Complete @agent_only decorator implementation (ready to copy-paste)
   - Full MCP server code (300+ lines)
   - JWT validation patterns
   - 15+ runnable code examples
   - 2 complete pytest test cases

4. **LLD_v3.md** (Low-Level Design)
   - Detailed system architecture
   - Database schema (39+ tables)
   - API endpoint specifications (60+ endpoints)
   - Workflow diagrams

### 📱 MOBILE & RESPONSIVE DESIGN
5. **docs/MOBILE_FIRST_UI_GUIDE.md** (22 KB)
   - 10 responsive layout patterns with code
   - Component library (button, input, grid, modal, table)
   - Touch interactions & gestures
   - PWA offline capabilities
   - Accessibility (WCAG 2.1) checklist
   - Complete responsive claim workbench example
   - Testing checklist for all devices

6. **docs/MOBILE_IMPLEMENTATION_CHECKLIST.md** (11 KB)
   - Developer quick reference
   - Copy-paste responsive patterns (10 ready-to-use)
   - npm setup & Tailwind config
   - Common responsive decisions
   - Debug guide for issues
   - Visual checklist (phone/tablet/desktop)
   - Performance targets

7. **MOBILE_ENHANCEMENT_SUMMARY.md** (14 KB)
   - Mobile-first overview
   - Device coverage & breakpoints
   - Responsive architecture diagrams
   - Implementation timeline
   - Testing strategy

### 🚀 IMPLEMENTATION ROADMAP
8. **ENHANCEMENT_SUMMARY.md** (9 KB)
   - 6-week implementation phases
   - Immediate actions
   - Success metrics
   - Risk mitigation

9. **ENHANCEMENT_INDEX.md** (13 KB)
   - Quick reference guide
   - Implementation checklist
   - FAQ by role

### 🎬 DEMO & SALES
10. **DEMO_FEATURES_SHOWCASE.md** (24 KB)
    - 45-minute executive demo session
    - 90-minute technical deep dive
    - 5 pre-built demo scenarios
    - Customer testimonials
    - Competitive positioning matrix

11. **EXECUTIVE_BRIEF.md** (5.5 KB)
    - One-page business case
    - 3x claims advantage
    - ROI snapshot
    - Timeline
    - Decision matrix

### 📊 DELIVERY & QUALITY
12. **DELIVERY_REPORT.md** (14 KB)
    - Completion metrics
    - Success criteria checklist
    - Quality assurance plan

---

## 🔐 SECURITY & AGENT INTEGRATION

### @agent_only Decorator
All REST endpoints can be protected with `@agent_only` decorator to restrict access to AI agents only:

```python
from decorators import agent_only

@app.post("/api/claims/{claim_id}/approve")
@agent_only(required_agent_types=[AgentType.COPILOT, AgentType.FOUNDRY])
async def approve_claim(claim_id: str, request: ClaimApprovalRequest):
    """Only Copilot or Foundry agents can approve claims."""
    # Implementation here
    return {"claim_id": claim_id, "status": "approved"}
```

### MCP Integration
All APIs are natively exposed as **Model Context Protocol (MCP) endpoints** for Copilot integration:

```
POST /mcp/call
{
  "resource": "claims",
  "tool": "analyze",
  "arguments": {"claim_id": "CLM-001", "method": "fraud_detection"}
}

POST /mcp/discover
(Returns all available resources, tools, and tool definitions)
```

### JWT Authentication
- **Primary auth:** JWT tokens with expiration
- **Fallback:** X-Agent-ID header for pre-registered agents
- **Verification:** Signature validation + expiration check
- **Agent Identity:** AgentType enum (Copilot, Foundry, Custom, M365)
- **Audit Trail:** All API calls logged with agent identity

---

## 📊 RESPONSIVE DESIGN REQUIREMENTS

### Device Targets
- **Phones:** 320px-480px (iPhone SE, iPhone 12-14, Android)
- **Tablets:** 480px-1024px (iPad, Android tablets)
- **Desktops:** 1024px+ (laptops, monitors, ultra-wide)
- **Orientations:** Portrait, landscape, auto-rotation

### Responsive Breakpoints (Tailwind)
- `sm: 640px` — Tablet portrait
- `md: 768px` — Tablet
- `lg: 1024px` — Tablet landscape, small desktop
- `xl: 1280px` — Desktop
- `2xl: 1536px` — Large desktop

### Layout Modes
| Device | Layout | Navigation |
|--------|--------|-----------|
| Mobile (320-480px) | Single-pane | Bottom tabs (Inbox, Current, Chat, Stats, Settings) |
| Tablet (480-1024px) | 2-pane | Drawer sidebar (hamburger menu) |
| Desktop (1024px+) | 3-pane | Fixed sidebar (250px), content (flex), chat (300px) |

### Touch-Friendly Requirements
- Minimum tap target: 48×48px
- Minimum spacing between interactive elements: 8px
- Gesture support: swipe left/right, swipe up/down, long-press, double-tap
- Bottom navigation for easy thumb reach

### Performance Targets
- Core bundle: < 150KB
- Load time: < 3 seconds on 3G
- Lighthouse audit: > 90 (mobile & desktop)
- FCP: < 1.5s, LCP: < 2.5s, CLS: < 0.1, TTI: < 3.5s

### Accessibility Requirements
- WCAG 2.1 Level AA compliance
- Color contrast ≥ 4.5:1
- Semantic HTML
- ARIA labels on all interactive elements
- Keyboard navigation support
- Screen reader support (VoiceOver, TalkBack)

---

## 🎯 API ENDPOINTS (60+)

### Claims Management (20+ endpoints)
- `GET/POST /api/claims` — List, create claims
- `GET/PUT /api/claims/{claim_id}` — Retrieve, update claim
- `POST /api/claims/{claim_id}/adjudicate` — Process claim decision
- `POST /api/claims/{claim_id}/approve` — Approve with payment
- `POST /api/claims/{claim_id}/deny` — Deny with reason
- `GET /api/claims/{claim_id}/history` — Claim history & audit trail
- `POST /api/claims/batch-process` — Process multiple claims
- `GET /api/claims/search` — Search claims by various criteria

### Policy Management (10+ endpoints)
- `GET/POST /api/policies` — List, create policies
- `GET/PUT /api/policies/{policy_id}` — Retrieve, update
- `GET /api/policies/{policy_id}/coverage` — Coverage details
- `POST /api/policies/{policy_id}/validate` — Coverage validation

### Underwriting (10+ endpoints)
- `POST /api/underwriting/analyze` — Analyze APS documents
- `POST /api/underwriting/evaluate` — Medical risk evaluation
- `GET /api/underwriting/requirements` — Underwriting requirements
- `POST /api/underwriting/decisions` — Underwriting decision

### Payments (5+ endpoints)
- `POST /api/payments` — Create payment
- `GET /api/payments/{payment_id}` — Retrieve payment status
- `POST /api/payments/{payment_id}/confirm` — Confirm payment
- `POST /api/payments/{payment_id}/reverse` — Reverse payment

### MCP Endpoints (5 endpoints)
- `POST /mcp/call` — Invoke MCP tool
- `POST /mcp/discover` — Discover resources & tools
- `GET /mcp/resources/{resource}` — Get resource schema
- `GET /mcp/tools/{resource}` — Get tool definitions

### Health & System (5+ endpoints)
- `GET /health` — Health check
- `GET /api/version` — API version
- `GET /api/metrics` — System metrics
- `GET /api/reference-data` — Medical codes, rule references

---

## 🤖 MCP RESOURCES & TOOLS

### 5 Core Resources
1. **claims** — Claim documents, decisions, payments
2. **policies** — Policy coverages, effective dates, limits
3. **glossary** — Medical codes (ICD-10, CPT, CDT, NDC, DRG, etc.)
4. **sandbox** — Actuarial projections, stress testing, IBNR calculations
5. **applications** — Underwriting applications, mortgage applications

### 5 Core Tools
1. **analyze** — Analyze claims/applications for risks, compliance
2. **payment** — Calculate, schedule, process payments
3. **projection** — ACA Sandbox actuarial projections
4. **search** — Semantic search on policies, precedents, FAQs
5. **list** — List claims/policies with filtering & pagination

### Example MCP Call
```json
{
  "resource": "sandbox",
  "tool": "projection",
  "arguments": {
    "claim_ids": ["CLM-001", "CLM-002", "CLM-003"],
    "method": "severity_monte_carlo",
    "parameters": {
      "simulation_runs": 10000,
      "confidence_level": 0.95
    }
  }
}

Response:
{
  "status": "success",
  "projection": {
    "mean_severity": 5250.75,
    "percentile_95": 8100.50,
    "simulation_runs": 10000
  }
}
```

---

## 📊 ACA SANDBOX ACTUARIAL INTEGRATION

### Actuarial Methods
1. **Severity Projection** — Monte Carlo simulation (10K runs) against historical distribution
2. **IBNR Calculation** — Mack chain ladder method on development triangle
3. **Stress Testing** — Multi-scenario analysis (inflation rate + interest rate adjustments)

### Implementation Details
- Use KQL queries on Azure Cosmos analytical store (no OLTP impact)
- Separate actuarial analysis engine (domain/actuarial/)
- Integration with claims pipeline for real-time projections
- Demo scenarios: "What if we raise inflation by 2%?"

---

## 📋 DATABASE SCHEMA

### Core Tables (39+ total)
- **claims** — Claim header, status, decision
- **claim_line_items** — Medical codes, procedures, amounts
- **claim_documents** — Uploaded documents (blob references)
- **policies** — Coverage details, effective dates, limits
- **customers** — Customer master data
- **rules** — Business rules (medical, compliance, payment)
- **rule_executions** — Rule execution audit trail
- **payments** — Payment history, method, status
- **underwriting_applications** — L&H underwriting records
- **mortgage_applications** — Mortgage underwriting records
- **reference_codes** — ICD-10, CPT, CDT, NDC, DRG, revenue codes
- **document_needs_attention** — Claims needing human review

### Key Relationships
- Claim → Policy (coverage validation)
- Claim → RuleExecution (decision audit)
- Claim → Payment (settlement)
- Policy → Customer (customer context)
- ClaimDocument → Claim (document association)

---

## 🚀 IMPLEMENTATION PHASES (6 Weeks)

### Phase 1: Foundation & Scaffolding (Weeks 1-2)
- [ ] Azure infrastructure setup (IaC: Terraform/Bicep)
- [ ] FastAPI project scaffold, database schema
- [ ] Next.js 14 project, Tailwind config, responsive components
- [ ] Business rules definition, domain models
- [ ] MCP server scaffold
- **Deliverable:** Working development environment, all repos runnable locally

### Phase 2: Core Backend (Weeks 2-4)
- [ ] FastAPI endpoints (60+), authentication, CORS
- [ ] Claims processing pipeline (8-step orchestration)
- [ ] Rules engine implementation
- [ ] @agent_only decorator, JWT validation
- [ ] Database provisioning, seed data
- **Deliverable:** Functional API with 60+ endpoints, fully tested

### Phase 3: Frontend & Mobile (Weeks 4-6)
- [ ] Multi-persona workbenches (5 persona UIs)
- [ ] Mobile-first responsive design (all devices)
- [ ] Bottom navigation, gesture support
- [ ] Copilot integration, chat UI
- [ ] Container images, Azure Container Apps setup
- **Deliverable:** Fully functional responsive UI (phones/tablets/desktops)

### Phase 4: Advanced Features (Weeks 6-8)
- [ ] ACA Sandbox integration (actuarial projections)
- [ ] Voice agent (WebSocket, real-time transcription)
- [ ] RAG system (policy document indexing)
- [ ] Performance optimization, caching
- [ ] Load testing, scaling configuration
- **Deliverable:** Enterprise features production-ready

### Phase 5: Quality & Demo (Weeks 8-10)
- [ ] Unit tests (>80% coverage), integration tests
- [ ] Demo datasets, test scenarios
- [ ] Demo theater, customer-facing features
- [ ] Security audit, compliance review
- [ ] Copilot agent testing, MCP contract validation
- **Deliverable:** Production-ready code, tested & secure

### Phase 6: Deployment & Launch (Weeks 10-12)
- [ ] Production environment setup, secrets management
- [ ] Documentation finalization, runbooks, deployment guides
- [ ] Customer onboarding materials, user training
- [ ] Performance optimization, Lighthouse audit
- [ ] Full demo playbook execution
- **Deliverable:** Production deployment, customer-ready demo

---

## 👥 SQUAD STRUCTURE (Recommended)

Hire 5 specialized experts working in parallel:

1. **Cloud Architecture & Platform Squad**
   - Azure infrastructure, deployment, DevOps, CI/CD
   - Key documents: DEPLOYMENT_SUMMARY.md, ENHANCEMENT_SUMMARY.md

2. **Backend & API Development Squad**
   - FastAPI, database, security, MCP endpoints
   - Key documents: MCP_AND_AGENT_SECURITY_REFERENCE.md, LLD_v3.md

3. **Frontend & Mobile UI Squad**
   - Next.js 14, responsive design, mobile-first, PWA
   - Key documents: MOBILE_FIRST_UI_GUIDE.md, MOBILE_IMPLEMENTATION_CHECKLIST.md

4. **Insurance Domain Expert Squad**
   - Business logic, claims processing, rules engine, compliance
   - Key documents: PROJECT_RECREATION_PROMPT.md, LLD_v3.md

5. **AI & Integration Expert Squad**
   - MCP endpoints, Copilot integration, RAG, voice agents
   - Key documents: MCP_AND_AGENT_SECURITY_REFERENCE.md, DEMO_FEATURES_SHOWCASE.md

---

## ✅ SUCCESS CRITERIA

### Code Quality
- ✅ Unit test coverage > 80%
- ✅ Integration test coverage > 70%
- ✅ Zero critical security vulnerabilities
- ✅ Code review approval required
- ✅ Linting/formatting standards enforced

### Performance
- ✅ API response time < 500ms (p95)
- ✅ Frontend bundle < 300KB
- ✅ Load time < 3s on 3G
- ✅ Lighthouse audit > 90 (mobile & desktop)

### Features
- ✅ All 5 personas implemented & tested
- ✅ All 8 claim types supported
- ✅ OSFI B-20 compliance verified
- ✅ ACA Sandbox projections working
- ✅ MCP endpoints functional
- ✅ Copilot integration working

### UX & Accessibility
- ✅ Mobile-first responsive (320px-1536px)
- ✅ WCAG 2.1 Level AA compliance
- ✅ PWA offline support
- ✅ Gesture support working
- ✅ Customer satisfaction > 4.5/5

---

## 📞 HOW TO USE THIS PROMPT

### For New Repository Setup

1. **Copy this entire prompt** into your new GitHub repo (as `ENHANCED_REPO_PROMPT.md`)

2. **Reference the supporting documents:**
   - All 11 documents are in the previous repo
   - Copy them to your new repo's `/docs` folder
   - Or reference them by URL in your repo README

3. **For each squad/team member:**
   - Share this prompt + relevant supporting documents
   - Example for Backend Squad: Share this prompt + MCP_AND_AGENT_SECURITY_REFERENCE.md + LLD_v3.md

4. **Feed to AI agents/Copilot:**
   ```
   "Use this enhanced repo prompt + supporting documents to guide implementation:
   - PROJECT_RECREATION_PROMPT.md (master spec)
   - docs/MCP_AND_AGENT_SECURITY_REFERENCE.md (code examples)
   - docs/MOBILE_FIRST_UI_GUIDE.md (responsive patterns)
   - ENHANCEMENT_SUMMARY.md (roadmap)
   - [other relevant docs]
   
   Build Phase 1: Foundation & Scaffolding with these deliverables:
   [List specific deliverables from section above]"
   ```

---

## 📚 REFERENCE MAP

| What You Need | See Document | Sections |
|--------------|--------------|----------|
| Full architectural spec | PROJECT_RECREATION_PROMPT.md | All sections |
| MCP implementation code | docs/MCP_AND_AGENT_SECURITY_REFERENCE.md | @agent_only decorator, MCP server |
| Responsive design patterns | docs/MOBILE_FIRST_UI_GUIDE.md | All 10 patterns |
| Developer quick ref | docs/MOBILE_IMPLEMENTATION_CHECKLIST.md | Copy-paste code |
| Implementation roadmap | ENHANCEMENT_SUMMARY.md | 6 phases, timeline |
| Demo scripts | DEMO_FEATURES_SHOWCASE.md | 45-min, 90-min, 5 scenarios |
| System design details | LLD_v3.md | Architecture, schema, endpoints |
| File index | MASTER_FILE_INDEX.md | All documents organized |

---

## 🎉 YOU NOW HAVE

✅ **Complete architectural specification** (this prompt + 11 supporting docs)  
✅ **Production-ready code patterns** (MCP, decorators, responsive components)  
✅ **Comprehensive implementation roadmap** (6 weeks, 5 squads, all phases)  
✅ **Customer demo playbook** (45-min + 90-min presentations)  
✅ **Security & compliance patterns** (JWT, OSFI B-20, WCAG 2.1)  
✅ **Mobile-first responsive design** (all devices, all breakpoints)  
✅ **Testing & deployment guidance** (CI/CD, QA checklists)  

**Everything you need to implement an enterprise insurance platform. Ready to go! 🚀**

---

**Version:** 2.0 Enterprise Ready  
**Last Updated:** [Today]  
**Status:** Production-Ready ✅  
**Next Step:** Copy to new repo → Hire squads → Execute Phase 1
