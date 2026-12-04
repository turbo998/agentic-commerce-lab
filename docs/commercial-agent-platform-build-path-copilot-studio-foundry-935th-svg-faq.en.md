# 🏆 Commercial Agent Build-Path & 4-Platform Orchestration Selection: `Microsoft Copilot Studio + Dynamics 365` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP` Architecture Guide (🏆 935th SVG & 385th Sandbox Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** selecting enterprise agent platforms, identity propagation models, and cross-ERP transactional orchestration topologies
> - **Core Scenarios**: Configuring low-code connectors with a shared administrator `Service Principal` key that lets any employee or external user query confidential B2B floor prices across tenants, chaining `"Stripe Capture -> WMS Lock -> SAP Order Create"` inside a stateless low-code flow that suffers an uncompensated half-write on `HTTP 504` timeouts, and exposing a `$2/conversation` enterprise agent directly to 500,000 daily anonymous window-shoppers
> - **Milestone Badge**: **🏆 Historic 935th Vector Architecture Diagram (SVG #935) & 385th Interactive Enterprise Policy Sandbox Dual Major Milestone (Round 492 · #611 · Test #1,489)**
> - **Language / 双语版本**: [**English (Current)**](commercial-agent-platform-build-path-copilot-studio-foundry-935th-svg-faq.en.md) | [**中文 (`commercial-agent-platform-build-path-copilot-studio-foundry-935th-svg-faq.md`)**](commercial-agent-platform-build-path-copilot-studio-foundry-935th-svg-faq.md)

![Commercial Agent Build-Path & 4-Platform Selection Architecture](../assets/svg/935-commercial-agent-platform-build-path-935th-svg-2026-12-04.svg)

---

## 1. 📌 Executive Summary

When enterprise architecture teams standardize their commercial AI stack, forcing every workload into either **100% low-code studio flows** or **100% custom Python microservices** creates three costly failure modes:
1. **Shared `Service Principal` Connectors Bypassing Row-Level Security (`Cross-Tenant B2B Price Leakage`)**: Binding a low-code `Dynamics 365` or `SAP` connector to a single static service account strips caller identity; any user can prompt the agent to reveal another customer's negotiated contract pricing or executive compensation data;
2. **Stateless Low-Code Flows Suffering Uncompensated `HTTP 504` Dirty Writes (`Charged Card, Zero ERP Order`)**: Drag-and-drop conversation flows lack a durable transactional outbox (`Transactional Outbox`) and automated `ISO 8583 0420` reversal state machine. If payment capture succeeds in Step 1 but `SAP S/4HANA` returns `HTTP 504` in Step 3, the customer is charged with no order record created;
3. **Public Anonymous Window-Shopping Burning `$2/Conversation` Enterprise Credits (`FinOps Budget Blowout`)**: Routing 500,000 daily anonymous storefront inquiries (*"What is your return policy?"* or *"Does this run true to size?"*) directly into per-conversation licensed enterprise agents or frontier reasoning models exhausts annual licensing budgets in weeks.

**Architect's "Front-Store / Back-Factory" Selection Verdict at a Glance**:
- **Internal Employee Procurement, M365 Teams Approvals & Rapid Connector Integration**: Choose **`Microsoft Copilot Studio + Dynamics 365 Connectors`** (as the governed "Front-Store" UI and approval hub);
- **High-Concurrency B2C Shopping, Fiduciary Control Planes & Cross-ERP Compensating `Sagas`**: Choose **`Azure AI Foundry + Semantic Kernel / LangGraph`** (as the durable "Back-Factory" state machine and multi-model FinOps router);
- **Single-Vendor Salesforce CRM / Service / Order Cloud Workflows**: Choose **`Salesforce Agentforce`**;
- **Shopify Plus D2C Storefront Cart Mutation & Merchandising Admin**: Choose **`Shopify Sidekick + Storefront MCP`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we guarantee that an agent querying Dynamics 365, Salesforce, or SAP never leaks rows the logged-in user isn't authorized to see?
- **Root Cause**: Authenticating backend connectors with a static application secret instead of propagating the human caller's identity token.
- **Deterministic Architectural Redline (`HTTP 403 STATIC_SERVICE_PRINCIPAL_RLS_BYPASS_OR_DLP_VETO`)**:
  1. **Mandatory End-to-End `Microsoft Entra ID On-Behalf-Of (OBO)` User Token Propagation**: Every CRM/ERP tool call must exchange the caller's session JWT via `OAuth 2.0 On-Behalf-Of (OBO)` so `Dataverse`, `Dynamics 365`, and `SAP S/4HANA` enforce native database Row-Level Security (`RLS`) per `User_OID / Tenant_ID`;
  2. **`Power Platform DLP` Connector Group Isolation**: Segregate financial/ERP connectors into a `Business-Restricted` DLP policy group blocked from mixing with unauthenticated external webhooks (`HTTP 403` on any static admin key or DLP violation).

### Q2: How do we combine the fast UI development of Copilot Studio or Agentforce with zero-dirty-write guarantees across Payment, WMS, and SAP?
- **Root Cause**: Executing multi-system distributed writes directly inside stateless conversational topic nodes.
- **Deterministic Architectural Redline (`HTTP 422 UNCOMPENSATED_LOWCODE_MULTI_SYSTEM_WRITE_SAGA_BREACH`)**:
  1. **"Front-Store / Back-Factory" `MCP` Saga Offloading**: Use `Copilot Studio` / `Agentforce` / `Sidekick` for multi-turn slot filling, adaptive cards, and human approvals, but prohibit direct multi-system financial writes inside low-code flows (`HTTP 422`); delegate all multi-system commits via signed **`Model Context Protocol (MCP)`** calls to a durable **`Azure AI Foundry + LangGraph`** backend;
  2. **4-Step Compensating `Transactional Outbox Saga`**: Execute `SAP Simulate` $\to$ `Payment Pre-Auth Hold` $\to$ `Idempotent BSTKD Read-Before-Retry Order Commit` $\to$ `Capture` (or automatic `<5s ISO 8583 0420` void on failure).

### Q3: How do we serve millions of public e-commerce chat sessions without burning through `$2/conversation` message packs?
- **Root Cause**: Sending 100% of unauthenticated browse traffic to premium per-conversation agents or frontier LLMs.
- **Deterministic Architectural Redline (`HTTP 451 UNROUTED_PUBLIC_TRAFFIC_EXPENSIVE_SESSION_BURN_BREACH`)**:
  1. **Edge Semantic Cache + `Foundry Phi-4 SLM` Pre-Filter (`80% Deflection`)**: Place an edge semantic cache and **`Azure AI Foundry Phi-4 / GPT-4o-mini SLM`** (`<$0.0015/turn`) in front of public chat endpoints to resolve 80% of sizing, FAQ, and catalog discovery queries;
  2. **Intent-Gated Session Escalation**: Escalate to transactional connectors or frontier reasoning models only when verified cart, checkout, or authenticated post-purchase intent is detected (`HTTP 451` if unrouted anonymous traffic hits premium session tiers).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + "Front-Store / Back-Factory" Control Plane + `OBO + MCP Saga` Sequence)

### 3.1 Commercial Agent Build-Path 4-Platform Selection Decision Tree
```mermaid
flowchart TD
    A[Commercial Agent Platform & Build-Path Selection] --> B{User Persona, Transaction Complexity & Ecosystem?}
    B -->|Internal M365 Employees, B2B Requisitions & Teams Approvals<br/>Needs rapid UI cards, 1,400+ connectors & Entra DLP| C["Microsoft Copilot Studio + D365 Connectors<br/>(Governed Front-Store UI + Entra OBO + Approvals)"]
    B -->|High-Volume Public B2C & Cross-ERP Transactional Sagas<br/>Needs durable state machines, fiduciary guards & SLM FinOps| D["Azure AI Foundry + Semantic Kernel / LangGraph<br/>(Pro-Code Back-Factory Engine + Outbox Saga + PTU/PayGo)"]
    B -->|100% Salesforce-Centric CRM & Service Cloud Workflows<br/>Needs native Data Cloud & CRM object actions| E["Salesforce Agentforce<br/>(Atlas Reasoning Engine + Einstein Trust Layer)"]
    B -->|Shopify Plus D2C Storefront & Merchandising Operations<br/>Needs native cart mutation & Shop Pay handoff| F["Shopify Sidekick + Storefront MCP<br/>(Native Shopify Admin Copilot + Storefront MCP APIs)"]
```

### 3.2 "Front-Store / Back-Factory" Hybrid Architecture & Deterministic Control Plane
```mermaid
flowchart LR
    subgraph Ingress["Omnichannel Traffic Ingress"]
        U1["Public Anonymous Shoppers (500k DAU)"]
        U2["Authenticated Buyers & Employees (Teams / App)"]
    end

    subgraph ControlPlane["Deterministic Platform Routing & Governance Plane"]
        G3["Gate 3: Edge Semantic Cache + Foundry Phi-4 SLM<br/>Deflect 80% browse traffic away from $2/conv tier (HTTP 451)"]
        G1["Gate 1: Entra ID OBO & Power Platform DLP Gate<br/>Block static admin keys; enforce caller RLS (HTTP 403)"]
        G2["Gate 2: MCP Offload to Foundry LangGraph Saga<br/>Block stateless low-code multi-system writes (HTTP 422)"]
    end

    subgraph BackFactory["Back-Factory Durable Saga Execution"]
        SAGA["LangGraph Transactional Outbox Saga<br/>(SAP Simulate -> Pre-Auth -> BSTKD Commit / <5s 0420)"]
    end

    U1 --> G3 -->|20% High-Intent Checkout| G1
    U2 --> G1
    G1 --> G2 -->|HTTP 409/200 Signed MCP Call| SAGA
```

### 3.3 `Copilot Studio` Front-Store + `Entra OBO` + `Foundry LangGraph MCP` Saga Sequence
```mermaid
sequenceDiagram
    autonumber
    participant B as B2B Buyer (Teams / Copilot Studio)
    participant G as Platform Governance Gate (OBO & DLP)
    participant LG as Azure AI Foundry + LangGraph (MCP Server)
    participant ERP as SAP S/4HANA & Stripe Issuing

    B->>G: 1. Submit request: "Order 50 ThinkPads at our East-Region contract rate"
    G->>G: 2. Verify connector auth: Confirm Entra ID OBO user JWT (reject static admin SPN)
    G->>LG: 3. Detect multi-system write (Card + SAP) -> Delegate via signed MCP to Foundry LangGraph
    LG->>ERP: 4. Step 1: Execute SAP Simulate with buyer OBO token to verify RLS contract price & ATP
    LG->>ERP: 5. Step 2: Place JIT VCN hold -> Step 3: Commit SAP PO with idempotent BSTKD key
    Note over LG,ERP: On HTTP 504, read BSTKD first; if uncommitted, fire <5s 0420 reversal!
    ERP-->>LG: 6. Return confirmed SAP Order #4500098212
    LG-->>B: 7. Render Teams approval confirmation card with immutable audit receipt (HTTP 409)
```

---

## 4. 📊 4-Platform Commercial Agent Build-Path Comparison Matrix

| Evaluation Dimension | `Microsoft Copilot Studio + D365` | `Azure AI Foundry + SK / LangGraph` | `Salesforce Agentforce` | `Shopify Sidekick + Storefront MCP` |
| :--- | :--- | :--- | :--- | :--- |
| **Architectural Role** | Governed low-code front-store UI, M365/Teams UX & 1,400+ connectors | Pro-code multi-model runtime, durable state graphs & fiduciary control plane | Native CRM / Service / Commerce Cloud agent suite | Native Shopify merchant copilot & standardized `Storefront MCP` |
| **Multi-System Compensating `Saga`** | Medium (offload multi-ERP distributed writes via `MCP` to Foundry) | **Best-in-Class** (durable LangGraph checkpoints, Outbox & custom rollbacks) | Medium–Strong (strong inside Salesforce; external ERP sagas need custom apex/middleware) | Single-storefront cart & checkout scope |
| **Identity & `RLS / DLP` Governance** | **Best-in-Class** (native `Entra ID OBO` + `Power Platform DLP` groups) | **Best-in-Class** (VNet isolation, Managed Identity & code-level JWT verification) | **Best-in-Class** (Salesforce Profiles, Permission Sets & Trust Layer) | Scoped to Shopify Storefront & Customer Account OAuth |
| **Public High-Volume FinOps Elasticity** | Metered via Copilot Credits (pair with front-end SLM cache for public web) | **Best-in-Class** (Semantic Cache + `Phi-4 SLM` + frontier model routing) | Metered per conversation (`~$2/conv`) or Flex Credits | Bundled in Shopify Plus subscription |
| **Reference Pricing (`official_list_price`)** | `$200 / 25,000 Copilot Credits/mo` (or included in M365 Copilot) | Azure token PayGo / PTU (`~$0.002–$0.015/turn` blended) | `~$2 / conversation` or Flex Credit packs | Included with Shopify Plus (`$2,300+/mo`) |

---

## 5. 🧪 "Front-Store / Back-Factory" & FinOps Routing Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_commercial_agent_platform_935th_svg_policy` in `lab/webiq_commerce_demo.py` modeling a `$510,000/quarter` shared-SPN privilege leak, uncompensated low-code `504` dirty-write, and public session-credit burn risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$510,000/quarter` privilege-leak, dirty-write, and session-credit burn risk pool, enforcing `Entra ID OBO` + `MCP` `LangGraph Saga` Offloading + `Phi-4 SLM` Tiering cuts net cost to `$290,700`, **saving `$219,300/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Vetoes shared administrator `Service Principal` connectors bypassing `RLS` (`HTTP 403`), blocks uncompensated multi-system writes inside stateless low-code flows (`HTTP 422`), and halts unrouted anonymous public traffic hitting `$2/conv` tiers (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 403` (static `Service Principal` bypassing `Entra ID OBO` `RLS`), `HTTP 422` (multi-system financial/ERP write not offloaded via `MCP` to a durable compensating `Saga`), `HTTP 451` (public anonymous traffic hitting premium session packs without `Semantic Cache + SLM` routing), and `HTTP 409` ("Front-Store / Back-Factory" hybrid confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `CommercialAgentPlatform935thSvgPolicyInput` and the hybrid routing state machine. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `100.0%` cross-tenant `RLS` enforcement and `0%` uncompensated payment holds across 100 simulated `HTTP 504` fault-injection runs. |
| **Card 6** | `6/7 · LATENCY` | Edge semantic cache + `Foundry Phi-4 SLM` resolves 80% of public browse queries in `~240ms` P50. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Enterprises combining internal employee workflows with high-volume external customer transactions; **Not for**: Static brochure websites with zero backend ERP/CRM state. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Ban Shared Admin `Service Principals`; Enforce End-to-End `Entra ID OBO` & `DLP`**: Propagate the logged-in user's identity token to `D365 / SAP / Salesforce` so native Row-Level Security (`RLS`) is never bypassed (`HTTP 403`).
- [ ] **"Front-Store / Back-Factory" `MCP` Offload for Multi-System Writes**: Offload any transaction spanning Payment + Inventory + ERP from low-code UI flows to a durable `Azure AI Foundry + LangGraph` `Transactional Outbox Saga` (`HTTP 422`).
- [ ] **Front Public Storefront Traffic with `Edge Semantic Cache + Foundry Phi-4 SLM`**: Deflect 80% of anonymous FAQ/sizing traffic before invoking per-conversation licensed agents or frontier reasoning models (`HTTP 451`).
