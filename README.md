# Insurance Domain FSI Platform v2.0

Enterprise-grade, multi-persona AI-powered insurance platform for financial services on Microsoft Azure.

## 📖 Documentation

Start here: **[ENHANCED_REPO_PROMPT.md](./ENHANCED_REPO_PROMPT.md)**

### Key Documents
- [Master Specification](./PROJECT_RECREATION_PROMPT.md)
- [How to Use in New Repo](./HOW_TO_USE_IN_NEW_REPO.md)
- [Master File Index](./MASTER_FILE_INDEX.md)
- [Implementation Roadmap](./ENHANCEMENT_SUMMARY.md)
- [Executive Brief](./EXECUTIVE_BRIEF.md)
- [Demo Playbook](./DEMO_FEATURES_SHOWCASE.md)
- [Low-Level Design (LLD v3)](./LLD_v3.md)

### Reference Guides (`docs/`)
- [MCP & Agent Security Reference](./docs/MCP_AND_AGENT_SECURITY_REFERENCE.md)
- [Mobile-First UI Guide](./docs/MOBILE_FIRST_UI_GUIDE.md)
- [Mobile Implementation Checklist](./docs/MOBILE_IMPLEMENTATION_CHECKLIST.md)
- [LLD Codebase Inventory](./docs/LLD_CODEBASE_INVENTORY.md)
- [Application Insights](./docs/APPLICATION_INSIGHTS.md)
- [Agent365 Visibility](./docs/AGENT365_VISIBILITY.md)
- [Voice Agent Strategy](./docs/VOICE_AGENT_STRATEGY.md)
- [Demo Record & Replay](./docs/DEMO_RECORD_AND_REPLAY.md)
- [New Subscription Bootstrap](./docs/NEW_SUBSCRIPTION_BOOTSTRAP.md)

## 🎯 Implementation Phases

| Phase | Weeks | Focus |
|-------|-------|-------|
| Phase 1 | 1-2 | Foundation & Scaffolding |
| Phase 2 | 2-4 | Core Backend |
| Phase 3 | 4-6 | Frontend & Mobile |
| Phase 4 | 6-8 | Advanced Features (ACA Sandbox, Voice, RAG) |
| Phase 5 | 8-10 | Quality & Demo |
| Phase 6 | 10-12 | Deployment & Launch |

See [ENHANCED_REPO_PROMPT.md](./ENHANCED_REPO_PROMPT.md) for full details.

## 👥 Squad Structure

5 specialized squads working in parallel:

1. **Cloud Architecture & Platform** — `infra/`, `.github/workflows/`
2. **Backend & API Development** — `api/`
3. **Frontend & Mobile UI** — `frontend/`
4. **Insurance Domain Expert** — `domain/`
5. **AI & Integration Expert** — `api/mcp/`, `voice-agent/`

## ✅ Success Criteria

- Unit test coverage > 80%
- API response time < 500ms (p95)
- Frontend bundle < 300KB
- Lighthouse audit > 90 (mobile & desktop)
- All 5 personas implemented
- All 8 claim types supported
- OSFI B-20 compliance verified
- Mobile-first responsive (320px-1536px)
- WCAG 2.1 Level AA compliance

## 🚀 Getting Started

1. Read **[ENHANCED_REPO_PROMPT.md](./ENHANCED_REPO_PROMPT.md)** (30 min)
2. Each squad reads their relevant supporting docs (see [HOW_TO_USE_IN_NEW_REPO.md](./HOW_TO_USE_IN_NEW_REPO.md))
3. Run Phase 1 squad scaffolding (in progress on branch `zahiljohn-ms/copy-fsi-prompt-files`)
4. Coordinate via standups; integrate at end of Week 2

## 📁 Repository Layout (target after Phase 1)

```
INSURANCE-DOMAIN-FSI/
├── ENHANCED_REPO_PROMPT.md       Main implementation prompt
├── PROJECT_RECREATION_PROMPT.md  Master spec
├── LLD_v3.md                     Low-Level Design
├── docs/                         Supporting references
├── infra/                        Cloud Squad: IaC (Bicep/Terraform), docker-compose
├── api/                          Backend Squad: FastAPI scaffold
├── frontend/                     Frontend Squad: Next.js 14 + Tailwind
├── domain/                       Domain Squad: claim models, rules engine
├── voice-agent/                  AI Squad: voice agent foundation
└── .github/workflows/            Cloud Squad: CI/CD pipelines
```
