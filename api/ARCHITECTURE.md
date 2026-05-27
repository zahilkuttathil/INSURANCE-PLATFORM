# API Architecture — Phase 3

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

## Blob upload and presign flows

```mermaid
sequenceDiagram
    participant Browser
    participant API
    participant Storage as BlobClient
    participant DB

    Browser->>API: POST /api/claims/{id}/documents (multipart file)
    API->>Storage: upload(claims, claims/{id}/documents/{uuid}-file)
    Storage-->>API: BlobMetadata(url, size, content_type)
    API->>API: sha256(file bytes)
    API->>DB: INSERT claim_documents(blob_path, content_type, sha256, size_bytes)
    API-->>Browser: document id + read SAS

    Browser->>API: POST /api/claims/{id}/documents/presign (JWT)
    API->>Storage: generate_sas(..., permissions="cw")
    Storage-->>API: write SAS URL
    API-->>Browser: upload_url
    Browser->>Storage: PUT file with SAS

    Browser->>API: GET /api/claims/{id}/documents/{doc}/download
    API->>DB: load claim_document
    API->>Storage: generate_sas(..., permissions="r")
    API-->>Browser: download_url or 302 redirect
```

## Events and webhooks

```mermaid
sequenceDiagram
    participant Route
    participant Publisher
    participant Bus as Azure Service Bus (optional)
    participant Hook as Tenant Webhook
    Route->>Publisher: publish_event(ClaimApproved/PaymentSettled)
    opt Service Bus configured
        Publisher->>Bus: send message
    end
    Publisher->>Hook: POST JSON + HMAC-SHA256 signature
```
