# API Architecture — Phase 2

## 8-step claims pipeline

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Orch as ClaimOrchestrator
    participant DB
    participant Rules
    Client->>API: POST /api/claims/batch-process
    API->>Orch: process(claim_input)
    Orch->>DB: dedup by external_ref hash
    Orch->>Orch: acquire claim lock
    Orch->>Orch: detect submission type
    Orch->>Orch: pass-through extracted_text
    Orch->>Orch: keyword domain classification
    Orch->>DB: insert claim + claim_document
    alt confidence >= 0.50
        Orch->>Rules: run rules engine
        Rules->>DB: persist RuleExecution rows
        Rules-->>Orch: allow/deny/review
        opt approved
            Orch->>DB: create pending payment
        end
    else confidence < 0.50
        Orch->>DB: enqueue document_needs_attention
    end
    Orch-->>API: OrchestratorResult
    API-->>Client: summary
```

## Rules execution

```mermaid
sequenceDiagram
    participant Route
    participant Runner as RulesRunner
    participant Domain as domain.rules.RulesEngine
    participant DB
    Route->>Runner: run_rules_for_claim(Claim ORM)
    Runner->>DB: load claim line items and active rule rows
    Runner->>Runner: adapt ORM to domain claim shape
    Runner->>Domain: evaluate(claim)
    Domain-->>Runner: RuleExecutionResult
    Runner->>DB: insert RuleExecution audit rows
    Runner->>DB: update claim decision/status/approved_amount
    Runner-->>Route: RulesRunnerResult
```
