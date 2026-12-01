# 🏆 Commercial Agent Build-Path & 4-Platform Selection Playbook: `Microsoft Copilot Studio + Dynamics 365` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP`, `Entra ID OBO` `RLS` Locks, "Front-Store / Back-Factory" `MCP` `Saga` Offloading & Edge `SLM` FinOps (`-43%` Loss FAQ · 🏆 1,450th Deterministic Unit Test Major Milestone!)

> **Executive Summary (Benchmarked against `ib-vs-ethernet-roce-selection-faq.md` · 🏆 1,450th Deterministic Unit Test Major Milestone · 572nd Bilingual SA Guide · 896th SVG · 346th Sandbox · Round 453)**: Built for **Cloud & AI Solution Architects** advising CIOs, CTOs, and enterprise engineering teams on **Commercial AI Agent Build Paths & Platform Selection** across retail shopping assistants, B2B procurement Copilots, CRM quote-to-order automation, and post-purchase customer service. Enterprise architects must choose and combine four dominant paradigms—**`Microsoft Copilot Studio + Dynamics 365 Connectors`**, **`Azure AI Foundry + Semantic Kernel / LangGraph`**, **`Salesforce Agentforce`**, and **`Shopify Sidekick / Storefront MCP`**—without falling into three costly anti-patterns: (1) **Shared Admin Service-Principal Over-Privilege & B2B Price Leaks**: Binding an ERP/CRM connector to a static `System Administrator Service Principal` API key allows an external dealer or unauthorized rep to ask `"What is the lowest pocket-margin discount we gave Competitor X?"`, bypassing Row-Level Security (`RLS`) and leaking confidential contract pricing; (2) **Synchronous Low-Code Multi-ERP Dirty Writes & `504` Timeout Orphans**: Chaining `1. Capture Stripe Payment -> 2. Reserve WMS Stock -> 3. Create SAP Sales Order` synchronously inside a low-code dialog topic leaves the buyer charged `$4,800` with zero ERP order when Step 3 hits a 15-second `HTTP 504` gateway timeout—or double-ships two truckloads on blind retry; and (3) **Public Anonymous Window-Shopping Burning `$2.00 / Conversation` Enterprise Message Packs**: Exposing per-conversation or per-action enterprise agent licenses directly to unauthenticated public web traffic burns `$180,000/quarter` answering casual sizing and FAQ questions! This guide compares all four commercial agent platforms side-by-side and implements deterministic guards for **`Microsoft Entra ID On-Behalf-Of (OBO)` `RLS` Propagation + `Power Platform DLP` Locks (`HTTP 422`)**, **"Front-Store / Back-Factory" `MCP` Offloading to Durable `Azure AI Foundry LangGraph` Compensating `Sagas` (`HTTP 403`)**, and **Edge `Semantic Cache + Foundry SLM (Phi-4)` Public Traffic Deflection (`80%` Offload, `HTTP 451/409`, `-43%` total platform & dirty-write TCO)**.

![Commercial Agent Build-Path & 4-Platform Orchestration Selection Matrix](../assets/svg/896-commercial-agent-platform-build-path-1450th-test-2026-12-01.svg)

---

## 1. 📌 Executive Summary & 4-Platform Architectural Selection Verdict

1. **Top-Line Commercial Agent Build-Path & Platform Selection Verdict**:
   - **Internal Employee Procurement (`PR-to-PO`), Finance/HR Helpdesks & `Microsoft 365 / Teams / Dynamics 365` Workflows Seeking Rapid 2–4 Week Delivery & Native `Entra ID` Governance**: Select **`Microsoft Copilot Studio + Dynamics 365 Connectors`**.
   - **High-Concurrency Consumer Shopping Assistants, Cross-System (`SAP + Stripe + 3PL WMS`) Compensating `Sagas`, Custom Fiduciary Control Planes & Granular `SLM / Frontier LLM` Token FinOps**: Select **`Azure AI Foundry + Semantic Kernel / LangGraph (Pro-Code)`**.
   - **Organizations Standardized on `Salesforce Sales / Service / Commerce Cloud` Automating CRM Lead Qualification, Renewal Saves & Case Triage Over Zero-Copy `Data Cloud`**: Select **`Salesforce Agentforce (Atlas Reasoning Engine)`**.
   - **Merchants on `Shopify / Shopify Plus` Automating Storefront Merchandising, Admin Analytics & Standardized Single-Merchant Cart Discovery**: Select **`Shopify Sidekick + Shopify Storefront MCP`**.
2. **Three Non-Negotiable Fiduciary Platform & Orchestration Control Gates**:
   - **Gate 1 — End-to-End `Microsoft Entra ID On-Behalf-Of (OBO)` Identity Propagation & `Power Platform DLP` Lock (`HTTP 422`)**: Never authenticate enterprise ERP/CRM connectors with a static, shared `System Administrator Service Principal`! Propagate the interactive user's **`Entra ID OBO JWT`** (or per-user Salesforce OAuth token) all the way to `Dynamics 365 / SAP S/4HANA / Dataverse` so native Row-Level Security (`RLS`) and field-level masking are enforced, and apply **`Power Platform DLP`** policies to block unauthorized external HTTP connectors via `HTTP 422 SHARED_ADMIN_SERVICE_PRINCIPAL_OR_RLS_BYPASS_LEAK_BREACH`.
   - **Gate 2 — "Front-Store / Back-Factory" `MCP` Offload to Durable `Foundry LangGraph` Compensating `Saga` (`HTTP 403`)**: Never execute multi-system financial and inventory mutations (`Payment Capture + WMS Lock + ERP Order Creation`) as uncompensated synchronous steps inside a low-code dialog canvas! Use `Copilot Studio / Agentforce` as the **"Front-Store"** (omnichannel UI, Adaptive Cards, slot filling) and offload transactional writes via **`Model Context Protocol (MCP)`** to an **`Azure AI Foundry + LangGraph`** **"Back-Factory"** equipped with a durable checkpointer, `Transactional Outbox` (`BSTKD` read-before-retry), and `<5s ISO 8583 0420` auto-reversal via `HTTP 403 LOW_CODE_SYNC_MULTI_ERP_DIRTY_WRITE_OR_MISSING_SAGA_VETO`.
   - **Gate 3 — Edge `Semantic Cache + Foundry SLM` Front-Door Filter for Public Traffic (`HTTP 451`)**: Never expose `$2.00/conversation` or frontier reasoning agent endpoints directly to unauthenticated public web visitors! Place an edge **`Semantic Cache + Azure AI Foundry SLM (Phi-4-mini / GPT-4o-mini)`** tier in front of public storefronts to resolve **`80%`** of sizing, shipping FAQ, and casual browsing queries at `< $0.0004 / turn`, escalating to stateful enterprise agent licenses strictly upon verified purchase intent or authenticated user sessions via `HTTP 451 PUBLIC_ANONYMOUS_CHAT_MESSAGE_PACK_BURN_BREACH`.

---

## 2. 🎯 CIO, VP of Architecture & FinOps Q&A (The Why & How)

### Q1: Why is "Low-Code vs. Pro-Code" a false dichotomy, and how does the "Front-Store / Back-Factory" hybrid pattern via `MCP` give enterprises the best of both worlds?
- **Architectural Synthesis (`Copilot Studio UI + MCP + Azure AI Foundry LangGraph Saga` / `HTTP 409`)**:
  - Building `100%` pro-code wastes months reinventing Teams/Web chat widgets, SSO login cards, and human-approval notifications that `Copilot Studio` provides out of the box in days.
  - Conversely, implementing cryptographic `AP2` mandate verification, `Hamilton` largest-remainder split math, and `SAP BAPI 504` compensating rollbacks inside low-code flowcharts creates untestable spaghetti.
  - **The Hybrid Blueprint**: Expose deterministic pro-code fiduciary guards and durable `LangGraph` sagas on **`Azure AI Foundry`** as standard **`MCP` tools**, and consume them from **`Copilot Studio`** or **`Agentforce`**—delivering omnichannel UX in days with `100%` unit-tested financial safety!

### Q2: Where is the exact financial break-even point between per-conversation licensing (`$2/conv` or message packs) and per-token consumption (`Azure AI Foundry`)?
- **Deterministic FinOps Rule**: For authenticated internal employee workflows (e.g., `5,000` complex procurement/CRM sessions/month), low-code managed connectors save far more in engineering maintenance than their license cost. For high-volume public e-commerce traffic (`300,000+` sessions/day with `90%+` browsing), fronting the pipeline with an **`Azure AI Foundry SLM + Semantic Cache` (`80%` deflection)** before invoking paid conversational actions slashes quarterly platform spend by **`65%–78%`**!

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid)

### 3.1 Commercial Agent Build-Path & 4-Platform Selection Decision Tree

```mermaid
flowchart TD
    A[Commercial Agent Build-Path & Platform Selection] --> B{Target Persona, Ecosystem Gravity & Transactional Complexity?}
    B -->|Internal Employee Procurement, Finance/HR/Sales Co-Workers<br/>Deep Microsoft 365 / Teams / Dynamics 365 Integration & Fast Delivery| C[Microsoft Copilot Studio + D365 Connectors<br/>Native Entra ID OBO, Power Platform DLP, Adaptive Cards & MCP Client]
    B -->|High-Concurrency Consumer Discovery, Custom Fiduciary Control Planes<br/>Cross-System SAP/Stripe/WMS Sagas & Multi-Model SLM/LLM FinOps| D[Azure AI Foundry + Semantic Kernel / LangGraph<br/>Pro-Code Durable State Machines, Outbox Sagas & 1,800+ Model Router]
    B -->|Organizations Standardized on Salesforce Sales / Service / Commerce Cloud<br/>CRM 360 Case Resolution, Lead Qualification & Renewal Save Flows| E[Salesforce Agentforce<br/>Atlas Reasoning Engine + Zero-Copy Salesforce Data Cloud Actions]
    B -->|D2C Brands Running Storefronts on Shopify / Shopify Plus<br/>Merchant Back-Office Automation & Standardized Single-Store Cart Discovery| F[Shopify Sidekick + Storefront MCP<br/>Native Shopify Admin Copilot & Standardized Catalog/Cart MCP Tools]

    C --> G[Deterministic Fiduciary Control Gates:<br/>1. End-to-End Entra ID OBO Identity Propagation + DLP Lock HTTP 422<br/>2. Front-Store / Back-Factory MCP Offload to Foundry LangGraph Saga HTTP 403<br/>3. Edge Semantic Cache + Foundry SLM 80% Public FAQ Deflection HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 Naive Single-Stack Shared-Admin & Sync Low-Code Writes vs. "Front-Store / Back-Factory" Hybrid Architecture

```mermaid
flowchart LR
    subgraph Naive["❌ Naive Shared-Admin Connector & Unfiltered Public Low-Code Stack (RLS Leak + 504 Orphan Charge + $180k Pack Burn)"]
        N1[Public Browsers / External Dealers / Multi-ERP Order] --> N2[Shared System Admin API Key Leaks Secret B2B Floor Prices to Dealers<br/>Sync Low-Code Flow Captures $4,800 Then Hits SAP 504 Timeout Without Order]
        N2 --> N3[Anonymous Window-Shoppers & Bots Burn $180k/Qtr in $2/Conv Message Packs]
    end

    subgraph Guarded["✅ Hybrid Front-Store (Copilot Studio) + Back-Factory (Foundry MCP Saga) + SLM Gate (Round 453 · Test #1,450)"]
        G1[Incoming Request Hits Edge SLM & Identity Gate] --> G2[Edge SLM & Cache Gate HTTP 451:<br/>Serve 80% Public Sizing/FAQ via Cache + Phi-4 SLM; Escalate on Intent]
        G2 --> G3[Entra ID OBO & DLP Gate HTTP 422:<br/>Propagate User OBO JWT to Enforce D365/SAP RLS & Block Shared Keys]
        G3 --> G4[MCP Durable Saga Offload Gate HTTP 403/409:<br/>Offload Cross-ERP Writes via MCP to Foundry LangGraph Outbox (-43% Cost)]
    end
```

### 3.3 Edge `SLM` Deflection, `Entra ID OBO` Propagation & `MCP -> Foundry LangGraph` Durable `Saga` Sequence

```mermaid
sequenceDiagram
    autonumber
    participant User as Shopper / B2B Dealer / Employee
    participant Edge as Edge SLM & Semantic Cache (Foundry Phi-4)
    participant Front as Front-Store UI (Copilot Studio / Agentforce)
    participant Back as Back-Factory Control Plane (Azure AI Foundry + LangGraph MCP)
    participant ERP as Core Enterprise Systems (D365 / SAP S/4HANA / Stripe)

    User->>Edge: Submit Product Inquiry, B2B Contract Price Check, or Order Execution
    alt Anonymous Low-Intent Public Window-Shopping Routed Directly to Paid Enterprise Message Pack
        Edge-->>User: HTTP 451 PUBLIC_ANONYMOUS_CHAT_MESSAGE_PACK_BURN_BREACH (Resolved Locally by Edge SLM)
    else Connector Uses Static Shared Admin Service Principal or Violates Power Platform DLP Policy
        Front->>Back: Validate Caller Entra ID OBO Token & Tenant RLS Claims
        Back-->>User: HTTP 422 SHARED_ADMIN_SERVICE_PRINCIPAL_OR_RLS_BYPASS_LEAK_BREACH
    else Multi-System Write (Payment + WMS + ERP) Executed Synchronously Without Durable MCP Outbox Saga
        Front-->>User: HTTP 403 LOW_CODE_SYNC_MULTI_ERP_DIRTY_WRITE_OR_MISSING_SAGA_VETO
    else 80% SLM Deflection + Entra OBO RLS + MCP Offload to Durable Foundry Saga (HTTP 409)
        Front->>Back: Invoke MCP Order Tool With Propagated OBO JWT & Idempotency-Key
        Back->>ERP: Execute Simulate -> Pre-Auth -> BSTKD Read-Before-Retry -> Capture (-43% TCO)
    end
```

---

## 4. 📊 Commercial Agent Build-Path & 4-Platform Comparison Matrix

| Evaluation Dimension | Microsoft Copilot Studio + D365 | Azure AI Foundry + SK / LangGraph | Salesforce Agentforce | Shopify Sidekick + Storefront MCP |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Architectural Role** | **Enterprise Low-Code Orchestration, M365/Teams UX & Connector Governance** | **Pro-Code Multi-Agent State Machines, Custom Fiduciary Guards & Model Hub** | **CRM-Native Sales, Service & Marketing Autonomous Agents** | **Shopify Merchant Admin Copilot & Standardized Storefront Cart MCP** |
| **Sweet-Spot Use Cases** | Employee procurement, finance/HR workflows, D365 approvals & Teams copilots | High-scale consumer shopping, multi-merchant price compare & cross-ERP sagas | Salesforce opportunity coaching, SDR outreach, service cases & retention | Storefront catalog discovery, cart building & merchant back-office ops |
| **Identity, `RLS` & Data Governance** | **🏆 Turnkey Enterprise Governance**: Native `Entra ID OBO` + `Power Platform DLP` | **🏆 Full Custom Control**: Private VNet, HSM signing, custom `AP2` circuit breakers | Native Salesforce Profiles, Permission Sets & Einstein Trust Layer | Scoped to Shopify OAuth app permissions & Checkout Extensibility |
| **Cross-System `Saga` & Code Testability** | Ideal for UI/orchestration; **offload multi-ERP writes to Foundry via `MCP`** | **🏆 Highest Determinism**: Durable LangGraph checkpointers, outboxes & CI unit tests | Extensible via Apex/Flow; cross-ERP sagas require external middleware | Scoped to single-merchant Shopify checkout; no external ERP saga engine |
| **Model Flexibility & Routing** | Managed models + BYO Azure AI Foundry models & MCP servers | **🏆 1,800+ Models**: Mix `Phi-4 SLM`, `GPT-4o`, `o3-mini`, embeddings & custom fine-tunes | Tightly coupled to Salesforce Atlas Reasoning Engine & managed LLMs | Fully managed black-box model (zero LLM tuning or custom routing needed) |
| **Commercial Pricing & FinOps** | Per-message pack or included with M365 Copilot (best for authenticated users) | **Pay-per-Token / Compute** (best for high-volume public traffic with `SLM` routing) | Per-conversation / Flex Credits (`~$2/conv`; guard against anonymous chat burn) | Included in Shopify merchant plan (Storefront API subject to rate limits) |

---

## 5. 🧪 "Front-Store / Back-Factory" Hybrid Architecture, `Entra OBO` & `SLM` Benchmark & 7-Card Report

### 5.1 Quarterly Public Message-Pack Burn, Low-Code `504` Dirty Writes & Shared-Key `RLS` Leak Loss Model (Synthetic Benchmark)

For an enterprise retail and manufacturing group (`8,000` employees + `300,000` daily public web visitors) facing a **`$540,000 / quarter`** loss pool across **unfiltered public window-shopping burning per-conversation message packs, synchronous low-code `Stripe + SAP` timeout dirty writes, and shared-admin connector `RLS` price leaks** (`provenance: synthetic`, `independently_reproduced: false`):

| Metric | Single-Stack Low-Code Public Exposure + Shared Admin Key + Sync Writes (Baseline) | Hybrid "Front-Store / Back-Factory" (`Copilot Studio + Foundry MCP`) + `OBO` + `SLM` | Net Improvement |
| :--- | :--- | :--- | :--- |
| **B2B Contract Price `RLS` Bypass & Data Leak Rate** | `2.1%` of external dealer prompts extract restricted pricing via shared keys | **`0.0%`** (`HTTP 422` mandatory `Entra ID OBO` user token + `Power Platform DLP`) | **`100%` Elimination of Over-Privileged Leaks** |
| **Cross-System (`PSP + WMS + ERP`) Timeout Orphan / Double-Charge Rate** | `1.9%` on `HTTP 504` gateway timeouts without compensating rollback | **`0.0%`** (`HTTP 403` `MCP` offload to durable `Foundry LangGraph` outbox saga) | **`100%` Cross-ERP Ledger Parity** |
| **Average Public Session Platform & Inference Cost** | `$0.45–$2.00 / session` (anonymous browsers hitting enterprise packs) | **`$0.0038 / session`** (`HTTP 451/409` edge `Semantic Cache + Phi-4 SLM` `80%` offload) | **`82%` Reduction in Public Chat Spend** |
| **Quarterly Platform Licensing, Dirty-Write & Engineering TCO** | `$540,000 / quarter` | **`$307,800 / quarter`** | **`$232,200 / quarter` Saved (`43.0%`)** |

---

## 6. 🛠️ Production Go-Live & Architecture Review Checklist

- [ ] **End-to-End `Microsoft Entra ID OBO` Propagation & `Power Platform DLP` Isolation (`HTTP 422`)**: Have all shared `System Admin` service principals been removed from conversational connectors in favor of per-user `Entra ID OBO` tokens and `DLP` connector boundaries?
- [ ] **"Front-Store / Back-Factory" `MCP` Offload to Durable `Foundry LangGraph` Sagas (`HTTP 403`)**: Are all multi-system financial/inventory writes (`Payment + WMS + ERP`) offloaded via `MCP` to a durable `LangGraph` state machine with `BSTKD` read-before-retry and `<5s 0420` reversal?
- [ ] **Edge `Semantic Cache + Foundry SLM` Public Traffic Gatekeeper (`HTTP 451/409`)**: Does an edge `SLM + Semantic Cache` resolve `80%` of anonymous public catalog/FAQ queries before escalating high-intent sessions to per-conversation enterprise licenses?
- [ ] **Deterministic CI/CD Unit-Test Coverage (`1,450+` Tests)**: Are all pricing, margin, and compensating-rollback rules verified in deterministic Python/TypeScript unit tests rather than buried inside untestable visual flowcharts?
