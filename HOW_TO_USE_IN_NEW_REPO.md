# 📚 How to Use Enhanced Prompt in Your New Repository

**Quick guide for setting up your new GitHub repo with the complete Insurance FSI Platform v2.0 specification.**

---

## 🚀 QUICK START (5 MINUTES)

### Step 1: Create New GitHub Repo
```bash
mkdir insurance-fsi-platform-v2
cd insurance-fsi-platform-v2
git init
```

### Step 2: Copy Files to New Repo
Copy these files from the previous repo to your new repo:

```
NEW REPO/
├── ENHANCED_REPO_PROMPT.md          ← USE THIS AS MAIN PROMPT
├── docs/
│   ├── MCP_AND_AGENT_SECURITY_REFERENCE.md
│   ├── MOBILE_FIRST_UI_GUIDE.md
│   ├── MOBILE_IMPLEMENTATION_CHECKLIST.md
│   └── [other supporting docs]
├── PROJECT_RECREATION_PROMPT.md     ← Master spec reference
├── MASTER_FILE_INDEX.md             ← Navigation hub
├── ENHANCEMENT_SUMMARY.md           ← Implementation roadmap
├── DEMO_FEATURES_SHOWCASE.md        ← Demo scripts
├── EXECUTIVE_BRIEF.md               ← Leadership brief
├── LLD_v3.md                        ← System design details
└── README.md                        ← Your repo README
```

### Step 3: Create README.md in New Repo
```markdown
# Insurance Domain FSI Platform v2.0

Enterprise-grade, multi-persona AI-powered insurance platform for financial services.

## 📖 Documentation

Start here: **[ENHANCED_REPO_PROMPT.md](./ENHANCED_REPO_PROMPT.md)**

### Key Documents
- [Master Specification](./PROJECT_RECREATION_PROMPT.md)
- [MCP & Security Reference](./docs/MCP_AND_AGENT_SECURITY_REFERENCE.md)
- [Mobile-First UI Guide](./docs/MOBILE_FIRST_UI_GUIDE.md)
- [Implementation Roadmap](./ENHANCEMENT_SUMMARY.md)
- [Demo Playbook](./DEMO_FEATURES_SHOWCASE.md)

## 🎯 Implementation Phases

Phase 1: Foundation & Scaffolding (Weeks 1-2)
Phase 2: Core Backend (Weeks 2-4)
Phase 3: Frontend & Mobile (Weeks 4-6)
Phase 4: Advanced Features (Weeks 6-8)
Phase 5: Quality & Demo (Weeks 8-10)
Phase 6: Deployment & Launch (Weeks 10-12)

See [ENHANCED_REPO_PROMPT.md](./ENHANCED_REPO_PROMPT.md) for details.

## 👥 Recommended Squad Structure

5 specialized squads working in parallel:
1. Cloud Architecture & Platform
2. Backend & API Development
3. Frontend & Mobile UI
4. Insurance Domain Expert
5. AI & Integration Expert

## ✅ Success Criteria

- Unit test coverage > 80%
- API response time < 500ms (p95)
- Frontend bundle < 300KB
- Lighthouse audit > 90
- All 5 personas implemented
- All 8 claim types supported
- OSFI B-20 compliance verified
- Mobile-first responsive (320px-1536px)

## 📞 Getting Started

1. Read: [ENHANCED_REPO_PROMPT.md](./ENHANCED_REPO_PROMPT.md) (30 minutes)
2. Copy: All supporting documents
3. Plan: Phase 1 with your team
4. Execute: Foundation & Scaffolding (2 weeks)

Ready? Let's build! 🚀
```

---

## 📋 WHICH DOCUMENT FOR WHICH AUDIENCE?

### For Leadership / Business
1. Read: **EXECUTIVE_BRIEF.md** (5 min)
2. Then: **DEMO_FEATURES_SHOWCASE.md** (15 min)
3. Decision: Approve investment ✅

### For Architects / Tech Leads
1. Read: **ENHANCED_REPO_PROMPT.md** (30 min) ← START HERE
2. Review: **PROJECT_RECREATION_PROMPT.md** (45 min)
3. Study: **LLD_v3.md** (60 min for deep dive)
4. Plan: Phase 1 & 2 with your squad
5. Reference: Supporting docs as needed

### For Developers (Backend Squad)
1. Skim: **ENHANCED_REPO_PROMPT.md** (10 min focus on backend section)
2. Copy: **docs/MCP_AND_AGENT_SECURITY_REFERENCE.md** (code examples)
3. Reference: **LLD_v3.md** (API specs)
4. Start: Phase 1 backend scaffolding
5. See: MCP code examples to copy-paste

### For Developers (Frontend Squad)
1. Skim: **ENHANCED_REPO_PROMPT.md** (10 min focus on mobile section)
2. Copy: **docs/MOBILE_FIRST_UI_GUIDE.md** (patterns & examples)
3. Reference: **docs/MOBILE_IMPLEMENTATION_CHECKLIST.md** (quick ref)
4. Start: Phase 1 Next.js scaffolding
5. Code: Using responsive patterns

### For Developers (Cloud Squad)
1. Skim: **ENHANCED_REPO_PROMPT.md** (10 min focus on infrastructure)
2. Review: **ENHANCEMENT_SUMMARY.md** (deployment section)
3. Reference: **LLD_v3.md** (architecture diagram)
4. Create: IaC (Terraform/Bicep)
5. Setup: CI/CD pipelines

### For Domain/Insurance Experts
1. Read: **ENHANCED_REPO_PROMPT.md** (section on personas & claim types)
2. Deep dive: **PROJECT_RECREATION_PROMPT.md** (business domain section)
3. Reference: **LLD_v3.md** (rules engine, compliance)
4. Start: Domain models, business rules

### For AI/Integration Developers
1. Read: **ENHANCED_REPO_PROMPT.md** (MCP & security section)
2. Copy: **docs/MCP_AND_AGENT_SECURITY_REFERENCE.md** (code examples)
3. Reference: **PROJECT_RECREATION_PROMPT.md** (MCP section)
4. Start: MCP server implementation, @agent_only decorator

### For QA / Test Engineers
1. Read: **ENHANCEMENT_SUMMARY.md** (testing section)
2. Reference: **docs/MOBILE_FIRST_UI_GUIDE.md** (testing checklist)
3. Reference: **docs/MOBILE_IMPLEMENTATION_CHECKLIST.md** (device testing)
4. Create: Test plans for 6 phases
5. Execute: Test scenarios per phase

### For Sales / Demo Team
1. Read: **DEMO_FEATURES_SHOWCASE.md** (all sections)
2. Reference: **EXECUTIVE_BRIEF.md** (talking points)
3. Prepare: 45-min and 90-min demo scripts
4. Practice: Demo scenarios 1-5
5. Ready: Customer presentations

---

## 🎯 FEEDING PROMPT TO AGENTS/COPILOT

### Option 1: Full Repo Prompt
```
Use these documents to implement the Insurance Domain FSI Platform v2.0:

Master Prompt:
ENHANCED_REPO_PROMPT.md

Supporting Documents:
- docs/MCP_AND_AGENT_SECURITY_REFERENCE.md
- docs/MOBILE_FIRST_UI_GUIDE.md
- LLD_v3.md
- ENHANCEMENT_SUMMARY.md

Focus on [SPECIFIC PHASE/SQUAD].

Build with:
- Enterprise quality
- Security best practices
- Mobile-first responsive
- Comprehensive testing
- Production-ready code
```

### Option 2: Squad-Specific Prompt
```
You are the Backend Architecture Squad for the Insurance FSI Platform v2.0.

Read: ENHANCED_REPO_PROMPT.md (sections: Architecture, Backend, API Endpoints)

Reference: docs/MCP_AND_AGENT_SECURITY_REFERENCE.md (copy-paste code)

Execute Phase 1: Foundation & Scaffolding

Deliverables:
- FastAPI project scaffold
- Database schema (39+ tables)
- Auth middleware + @agent_only decorator
- Pydantic models (all claim types)
- Test suite (pytest)

Timeline: 2 weeks

Quality: >80% test coverage, zero hardcoded secrets, production-ready code
```

### Option 3: Individual Component Prompt
```
Implement the MCP Server for the Insurance FSI Platform.

Reference Documents:
- ENHANCED_REPO_PROMPT.md (MCP section)
- docs/MCP_AND_AGENT_SECURITY_REFERENCE.md (code examples)
- PROJECT_RECREATION_PROMPT.md (MCP section)

Deliverables:
- MCP server implementation (Python FastAPI)
- Resource registration (5 resources)
- Tool definitions (5 tools)
- Tool invocation logic
- Error handling
- Tests

Use code examples from MCP_AND_AGENT_SECURITY_REFERENCE.md.
Copy-paste and adapt.
```

---

## 📁 REPO STRUCTURE (After Setup)

```
insurance-fsi-platform-v2/
│
├── 📄 ENHANCED_REPO_PROMPT.md          ← MAIN PROMPT (read first!)
├── 📄 README.md                        ← Repo overview
├── 📄 PROJECT_RECREATION_PROMPT.md     ← Master spec
│
├── docs/
│   ├── MCP_AND_AGENT_SECURITY_REFERENCE.md    (code examples)
│   ├── MOBILE_FIRST_UI_GUIDE.md               (responsive patterns)
│   ├── MOBILE_IMPLEMENTATION_CHECKLIST.md     (quick ref)
│   └── [other supporting docs]
│
├── infra/                              ← Cloud Squad work
│   ├── main.tf
│   ├── variables.tf
│   ├── docker-compose.yml
│   └── CI_CD.md
│
├── api/                                ← Backend Squad work
│   ├── api_server.py
│   ├── requirements.txt
│   ├── main.py
│   ├── models/
│   ├── routes/
│   ├── database/
│   ├── middleware/
│   ├── tests/
│   └── Dockerfile
│
├── frontend/                           ← Frontend Squad work
│   ├── app/
│   ├── components/
│   ├── lib/
│   ├── package.json
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── __tests__/
│   └── Dockerfile
│
├── domain/                             ← Domain Squad work
│   ├── models/
│   ├── validation/
│   ├── rules/
│   ├── agents/
│   ├── business_logic/
│   ├── schema.sql
│   └── test_data/
│
├── functions/                          ← Cloud Squad work
│   ├── claims-processor/
│   ├── function_app.py
│   └── Dockerfile
│
├── voice-agent/                        ← AI Squad work
│   ├── agent.py
│   ├── requirements.txt
│   └── Dockerfile
│
└── .github/workflows/                  ← Cloud Squad work
    ├── build.yml
    ├── deploy-dev.yml
    └── deploy-prod.yml
```

---

## 🔄 WORKFLOW FOR SQUAD IMPLEMENTATION

### Week 1-2 (Phase 1: Foundation)

#### Day 1: Planning
- [ ] Team reads ENHANCED_REPO_PROMPT.md together (1 hour)
- [ ] Deep dive into PROJECT_RECREATION_PROMPT.md (1 hour)
- [ ] Each squad reads their relevant supporting docs (1-2 hours)
- [ ] Planning session: Breakdown Phase 1 tasks (1 hour)

#### Days 2-10: Execution
**Cloud Squad:**
- Create Azure IaC (Terraform/Bicep)
- Set up docker-compose for local dev
- Create CI/CD pipelines

**Backend Squad:**
- FastAPI project scaffold
- Database schema creation
- Auth middleware + @agent_only decorator
- Pydantic models for all claim types

**Frontend Squad:**
- Next.js 14 project
- Tailwind CSS responsive setup
- Layout components (Header, Sidebar, BottomNav, MainLayout)
- Core responsive components (Button, Input, Card, etc.)

**Domain Squad:**
- Pydantic models for all 8 claim types
- Medical code validators
- Rules engine skeleton
- Test datasets

**AI Squad:**
- MCP server scaffold
- @agent_only decorator (copy from docs)
- Copilot integration foundation

#### Days 11-14: Integration & Delivery
- [ ] Code reviews (all squads)
- [ ] Integration testing
- [ ] Documentation review
- [ ] Phase 1 sign-off

### Week 2: Preparation for Phase 2
- [ ] Phase 1 code merged to main
- [ ] Phase 2 tasks ready
- [ ] Squad priorities updated
- [ ] Standing up Phase 2

---

## 📊 TRACKING PROGRESS

### Use This Template for Phase Tracking

**Phase 1: Foundation & Scaffolding**
- [ ] Cloud: Azure IaC, docker-compose, CI/CD
- [ ] Backend: FastAPI scaffold, database, auth, models
- [ ] Frontend: Next.js project, responsive setup, layouts
- [ ] Domain: Models, validators, rules engine, test data
- [ ] AI: MCP scaffold, decorators, foundation

**Completion Criteria:**
- [ ] All repos runnable locally
- [ ] All 5 squads have working scaffolding
- [ ] No blocker issues
- [ ] Ready for Phase 2

---

## 🆘 TROUBLESHOOTING

### "Where do I start?"
→ Read **ENHANCED_REPO_PROMPT.md** first (this document!)

### "I'm building backend, what docs do I need?"
→ **ENHANCED_REPO_PROMPT.md** (backend section) + **docs/MCP_AND_AGENT_SECURITY_REFERENCE.md** (code examples) + **LLD_v3.md** (API specs)

### "I need responsive design patterns"
→ **docs/MOBILE_FIRST_UI_GUIDE.md** (patterns) + **docs/MOBILE_IMPLEMENTATION_CHECKLIST.md** (copy-paste code)

### "I need to understand the full architecture"
→ **PROJECT_RECREATION_PROMPT.md** (full spec) → **LLD_v3.md** (detailed design) → **ENHANCED_REPO_PROMPT.md** (overview)

### "I need to prepare a demo"
→ **DEMO_FEATURES_SHOWCASE.md** (complete scripts + scenarios)

### "How do I implement MCP?"
→ **docs/MCP_AND_AGENT_SECURITY_REFERENCE.md** (ready-to-use code) → Copy & adapt

---

## ✅ CHECKLIST: Ready to Start?

- [ ] New GitHub repo created
- [ ] All 12 documents copied to new repo
- [ ] README.md created with links to docs
- [ ] Team has read ENHANCED_REPO_PROMPT.md
- [ ] 5 squads assigned with their leads
- [ ] Phase 1 tasks broken down
- [ ] Development environment ready (Docker, Python, Node.js)
- [ ] First standup scheduled
- [ ] Let's go! 🚀

---

## 📞 QUICK REFERENCE

| Question | Document | Section |
|----------|----------|---------|
| What's the full spec? | PROJECT_RECREATION_PROMPT.md | All |
| What's the overview? | ENHANCED_REPO_PROMPT.md | All |
| How do I implement MCP? | docs/MCP_AND_AGENT_SECURITY_REFERENCE.md | All |
| How do I make it responsive? | docs/MOBILE_FIRST_UI_GUIDE.md | All |
| What's the roadmap? | ENHANCEMENT_SUMMARY.md | Phases |
| How do I demo this? | DEMO_FEATURES_SHOWCASE.md | All |
| What are the system details? | LLD_v3.md | All |
| How do I navigate everything? | MASTER_FILE_INDEX.md | All |

---

**You're ready! Copy these files to your new repo, share with your team, and let's build an enterprise insurance platform! 🚀**
