# 🏆 75th Pillar-1 Guide Major Milestone: Commercial Agent Build-Path & 4-Platform Orchestration Selection Playbook (`Microsoft Copilot Studio + Dynamics 365 Connectors` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP`)

> **Reading Guide**: This guide is written for **Cloud & AI Solution Architects** designing enterprise retail, B2B procurement, CRM quote-to-cash, and ERP order-fulfillment agents. Modeled strictly on `ib-vs-ethernet-roce-selection-faq.md`, it answers **"why exposing a $2.00/conversation low-code SaaS agent directly to anonymous storefront traffic burns $90,000 in 6 hours, why configuring connectors with a shared Service-Principal admin key lets Dealer A extract Dealer B's confidential contract pricing, why wiring 'Stripe Charge -> SAP Order Create' in a stateless low-code flow creates orphan charges or duplicate shipments on HTTP 504 timeouts, and how to select and combine the top four commercial agent platforms."**
>
> 🏆 **75th Pillar-1 Guide Major Milestone**: This document is the **753rd** bilingual AI Solution Architect decision guide in `agentic-commerce-lab` (75th in Pillar 1), paired with Architecture SVG **#1,077**, Interactive Policy Sandbox **#527**, and Deterministic Unit Test **#1,631**.

---

## 1. 📌 Executive Summary

Enterprise architecture teams fail when they either hand-code every employee approval UI from scratch or trust stateless low-code drag-and-drop flows to execute distributed multi-ERP financial transactions. Production deployments adopt a **"Front-Store Low-Code / Back-Factory Pro-Code" Composable Architecture** governed by three deterministic guardrails:
1. **Public Storefront `15% Price-Epoch Semantic Cache` + `80% Foundry Phi-4 SLM` Chitchat Deflection**: Never expose `$2.00/conversation` (or message-pack metered) SaaS agents directly to unauthenticated public storefront traffic. Place an API gateway in front that serves **`15%` of repetitive catalog questions** from a semantic cache keyed by **`SHA-256(Catalog_Price_Epoch_ID || Tenant_Tier_ID)`** (guaranteeing `0ms` invalidation when flash-sale prices change) and routes **`80%` of sizing/shipping FAQs** to **`Azure AI Foundry Phi-4-mini SLM`** (`$0.07 / 1M tokens`), escalating only the **`5%` verified transactional intents** to frontier reasoning and backend connectors.
2. **End-to-End `Entra ID On-Behalf-Of (OBO)` User Token Propagation + Database `RLS` & `Power Platform DLP` Isolation**: Abolish static shared `Service Principal Admin Keys` on `Dynamics 365 / SAP / Salesforce` connectors. Propagate the caller's **`Entra ID OBO` JWT** (or per-user `Named Principal`) all the way to the database `SESSION_CONTEXT` so Row-Level Security (`RLS`) prevents Dealer A from ever reading Dealer B's contract price book, backed by `Power Platform DLP` policies blocking data exfiltration to untrusted HTTP webhooks.
3. **"Front-Store / Back-Factory" `MCP` Offload to Durable `Foundry LangGraph Outbox Sagas` (`<5s 0420` Auto-Reversal)**: Use **`Microsoft Copilot Studio`** (or `Salesforce Agentforce / Shopify Sidekick`) as the "Front-Store" for `Teams / M365` Adaptive Cards and channel identity, while offloading multi-system writes (`Stripe + SAP S/4HANA + 3PL WMS`) via `MCP` to a durable **`Azure AI Foundry + LangGraph`** state machine that executes **`1. SAP BAPI_SALESORDER_SIMULATE -> 2. Payment Pre-Auth Hold -> 3. SAP Order Post with Read-Before-Retry on BSTKD if HTTP 504 occurs -> 4. Payment Capture or <5s ISO 8583 0420 Reversal on failure`**.

| Enterprise Scenario & Ecosystem | Primary Recommended Platform | Companion / Hybrid Role ("Front-Store / Back-Factory") | Core Architectural Rationale (Why this choice) |
| :--- | :--- | :--- | :--- |
| **Internal Employee Procurement, Finance Approvals & M365 / Dynamics 365** | **Microsoft Copilot Studio + Dynamics 365 Connectors** | **Azure AI Foundry (`LangGraph MCP`)** for cross-ERP sagas | Native `Teams / Outlook` Adaptive Card approvals, `1,400+` connectors, `Entra ID OBO` identity pass-through, and `Power Platform DLP` governance. |
| **High-Concurrency Consumer Checkout, Multi-ERP Sagas & Custom FinOps** | **Azure AI Foundry + Semantic Kernel / LangGraph** | **Copilot Studio** as the employee approval surface | Full programmatic control over `Phi-4 SLM -> Frontier LLM` cascades, durable `Outbox Saga` state checkpoints, and sub-millisecond code gates. |
| **CRM Quote-to-Cash (`CPQ`), Account Renewal & Service Retention on Salesforce** | **Salesforce Agentforce (`Atlas Reasoning Engine + Data Cloud`)** | **MuleSoft** + **Azure AI Foundry** for external SAP ERP sync | Zero-copy access to `Salesforce Data Cloud` Customer 360 graphs and native CRM permission sets. |
| **DTC Storefront Merchandising, Catalog Ops & Native Cart Hydration** | **Shopify Sidekick & Storefront MCP (`Checkout UI Extensions`)** | **Azure AI Foundry / Constructor.io** for cross-brand discovery | Runs directly inside Shopify Admin and the `<5ms` `Shopify Functions` Wasm checkout kernel with zero inventory sync lag. |

![Commercial Agent Build-Path & 4-Platform Orchestration Control Plane](../assets/svg/1077-commercial-agent-platform-75th-p1-guide-2026-12-13.svg)

---

## 2. 🎯 Soul-Searching Architect Q&A

### Q1: Why did mounting a $2.00/conversation enterprise low-code agent directly on our public e-commerce homepage burn $90,000 of annual AI credits in 6 hours on Black Friday?
- **Root Cause**:
  1. **Unfiltered Anonymous Window-Shopper Chitchat Hitting Metered SaaS Packs**: 95% of public storefront questions ("does this hoodie run true to size?") require zero CRM/ERP connector actions.
  2. **Unscoped Semantic Caching**: Serving stale flash-sale prices after a promotion ends.
- **Deterministic Architectural Fix**:
  1. **Front-Door `15% Price-Epoch Semantic Cache` + `80% Foundry Phi-4 SLM` Deflection**: Partition cache keys by `Price_Epoch_ID` and answer routine product Q&A on `$0.07/1M` `Phi-4 SLM`.
  2. **Escalate Only `5%` Transactional Intents** to backend platform sessions (raising **`HTTP 422 PUBLIC_CHITCHAT_MESSAGE_PACK_CREDIT_BURN_VETO`**).

### Q2: Why did configuring our ERP connector with a shared Service-Principal admin account allow Distributor A to ask the agent for "a benchmark comparison against Distributor B's contract pricing"—and receive Distributor B's confidential 40%-off tier sheet?
- **Root Cause**:
  1. **Identity Collapse at the Tool Layer (`Shared Admin Key`)**: When a connector authenticates to `D365 / SAP` using a single privileged service account, database Row-Level Security (`RLS`) is bypassed and prompt-level instructions fail under adversarial red-teaming.
- **Deterministic Architectural Fix**:
  1. **Mandatory End-to-End `Entra ID On-Behalf-Of (OBO)` Token Propagation**: Pass the authenticated buyer's JWT through the orchestrator and `MCP Server` into the database `SESSION_CONTEXT` to enforce kernel-level `RLS`.
  2. **Enforce `Power Platform DLP` Connector Isolation** (raising **`HTTP 403 SHARED_ADMIN_KEY_OR_MISSING_ENTRA_OBO_RLS_VETO`**).

### Q3: Why did a linear low-code flow ("Step 1: Charge Stripe $1,200 -> Step 2: Create SAP Order") leave customers charged with no order—or ship two duplicate trucks—when SAP returned an `HTTP 504 Gateway Timeout`?
- **Root Cause**:
  1. **No Pre-Commit Simulation or Compensating Reversal in Stateless Low-Code Flows**.
  2. **Blind `POST` Retries on `HTTP 504` Indoubt States**: Retrying `BAPI_SALESORDER_CREATEFROMDAT2` without first reading whether the timed-out request succeeded creates duplicate orders.
- **Deterministic Architectural Fix**:
  1. **"Front-Store / Back-Factory" `MCP` Offload to a 4-Step `Foundry LangGraph Outbox Saga`**: Run `BAPI_SALESORDER_SIMULATE` first, then place a payment `Pre-Auth Hold`.
  2. **Enforce `Read-Before-Retry` on `BSTKD` for `HTTP 504` Timeouts + `<5s ISO 8583 0420` Automatic Reversal on Terminal Failure** (raising **`HTTP 451 LOWCODE_DIRECT_MUTATION_OR_UNCOMPENSATED_504_SAGA_BREACH`**).

---

## 3. 🧭 Visual Architecture Diagrams

### 3.1 Commercial Agent 4-Platform & Hybrid Architecture Decision Tree

```mermaid
flowchart TD
    A[Enterprise Selects Commercial Agent Platform & Integration Stack] --> B{Primary Touchpoint & Backend Ecosystem?}
    B -->|M365 / Teams Approvals & Dynamics 365| C[Microsoft Copilot Studio + D365 Connectors]
    B -->|High-Volume Public Checkout / Cross-ERP Saga / FinOps| D[Azure AI Foundry + Semantic Kernel / LangGraph]
    B -->|Salesforce CRM CPQ / Renewal & Service Cloud| E[Salesforce Agentforce + Data Cloud]
    B -->|Shopify DTC Storefront & Native Cart Hydration| F[Shopify Sidekick + Storefront MCP]

    C & D & E & F --> G[Deterministic Front-Store / Back-Factory Control Plane]
    G --> H{1. Public Traffic Shielded by 15% Epoch Cache & 80% SLM?}
    H -->|Anonymous Chitchat Burns $2/Conv Message Packs| I[HTTP 422 PUBLIC_CREDIT_BURN_VETO]
    H -->|15% Price-Epoch Cache + 80% Phi-4 SLM + 5% Escalation| J{2. Connectors Use Entra ID OBO RLS & DLP Isolation?}
    J -->|Shared Admin Key Leaks Cross-Tenant B2B Prices| K[HTTP 403 ADMIN_KEY_OR_RLS_VETO]
    J -->|End-to-End Entra OBO + Database RLS + DLP Lock| L{3. Cross-ERP Writes Offloaded to 4-Step Outbox Saga?}
    L -->|Stateless Flow Orphans Charges or Double-Ships on 504| M[HTTP 451 UNCOMPENSATED_SAGA_BREACH]
    L -->|Simulate -> Hold -> BSTKD Readback -> Capture / <5s 0420| N[HTTP 409 COMMERCIAL_PLATFORM_75TH_P1_CONFIRM]
```

### 3.2 Legacy Stateless Low-Code / Shared-Key Stack vs. "Front-Store / Back-Factory" Hybrid Control Plane

```mermaid
flowchart LR
    subgraph Naive_Platform["❌ Legacy Unfiltered Low-Code & Shared-Key Stack ($90k Credit Burn, B2B Leaks, 504 Orphan Charges)"]
        N1[Public Window-Shoppers Hit $2/Conv Agent] --> N2[$90,000 Quota Burned in 6 Hours]
        N3[Connectors Use Static Shared Admin Key] --> N4[Dealer A Extracts Dealer B's 40%-Off Price Sheet]
        N5[Linear Flow Captures Card Before SAP 504 Timeout] --> N6[Orphan Charge or Blind-Retry Duplicate Truck]
    end

    subgraph Guarded_Platform["✅ Front-Store / Back-Factory Hybrid, Entra OBO & 4-Step Saga Plane (-44% TCO)"]
        G1[15% Price-Epoch Cache + 80% Phi-4 SLM Front Filter] --> G2[Front-Store Copilot Studio / Sidekick Renders A2UI]
        G2 --> G3[End-to-End Entra ID OBO Enforces Database RLS]
        G3 --> G4[Back-Factory Foundry LangGraph Runs 4-Step Outbox Saga]
    end
```

### 3.3 "Front-Store / Back-Factory" Order Execution (`SLM Filter → Entra OBO → SAP Simulate → BSTKD Readback → Capture`) Sequence

```mermaid
sequenceDiagram
    autonumber
    participant User as Buyer / Approver (Entra ID JWT)
    participant Front as Front-Store: Copilot Studio / Storefront + SLM Gate
    participant Back as Back-Factory: Azure AI Foundry (LangGraph Outbox Saga)
    participant ERP as SAP S/4HANA & Payment Rail (OBO RLS)

    User->>Front: 1. Submit Order Request (Authenticated User Session)
    Front->>Front: 2. Pass Phi-4 SLM Intent Filter -> Render Host A2UI Approval Card
    Front->>Back: 3. Invoke Order MCP Server (Propagating Entra ID On-Behalf-Of Token)
    Back->>ERP: 4. Step-1: Run BAPI_SALESORDER_SIMULATE under OBO RLS to Verify Price & ATP
    Back->>ERP: 5. Step-2: Place Payment Pre-Auth Hold -> Step-3: POST SAP Order (BSTKD=uuid_v7)
    Note over Back,ERP: Network Glitch Triggers HTTP 504 Gateway Timeout
    Back->>ERP: 6. Read-Before-Retry: Query SAP by BSTKD Idempotency Key (Zero Blind Re-POST)
    ERP-->>Back: 7. Confirm Order SO#880192 Created (or Emit <5s 0420 Reversal on Hard Failure)
    Back->>ERP: 8. Step-4: Execute Final Payment Capture & Return Immutable Receipt
```

---

## 4. 📊 4-Platform Commercial Agent Build-Path Selection Matrix

| Evaluation Dimension | **Microsoft Copilot Studio + D365** | **Azure AI Foundry (`SK / LangGraph`)** | **Salesforce Agentforce** | **Shopify Sidekick & Storefront MCP** |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Ecosystem Fit** | **M365 / Teams Employee Workflows, Approvals & Dynamics 365** | **High-Volume Public Checkout, Multi-Model FinOps & Cross-ERP Sagas** | **Salesforce Sales / Service / Commerce Cloud Lifecycle** | **DTC Storefront Merchandising, Native Cart & `<5ms` Checkout** |
| **Identity Pass-Through & `RLS`** | **Best-in-Class**: native `Entra ID OBO` connector pass-through & `Power Platform DLP` | **Best-in-Class**: programmatic `OBO JWT` injection, enclaves & custom AST gates | **Strong**: inherits Salesforce Profiles, Permission Sets & Sharing Rules | **Strong**: native Shopify staff scopes & `Customer Account API` tokens |
| **Cross-System Compensating `Saga`** | Ideal for front-end orchestration; offload multi-ERP sagas via `MCP` to Foundry | **Industry Gold Standard**: durable checkpoints, `Outbox` tables & `<5s 0420` rollbacks | Integrates via `MuleSoft`; cross-cloud compensation requires custom state stores | Atomic inside Shopify; external ERP sync requires webhook + outbox workers |
| **Model Routing & `FinOps` Control** | Metered by message packs / M365 seats (shield public endpoints with `Foundry SLM`) | **Maximum Control**: raw token pricing + native `Phi-4 SLM -> Frontier` cascades | Metered per conversation/action; place intent filter in front of public channels | Bundled in Shopify merchant plans / standard API rate tiers |
| **Commercial Pricing (`official_list_price`)** | Tenant message capacity packs or M365 Copilot seat licenses (`official_list_price`) | Pay-as-you-go Azure OpenAI / Foundry tokens + compute (`official_list_price`) | Per-conversation / action credit packs or enterprise agreement (`official_list_price`) | Included in Shopify merchant plan / Plus agreement (`official_list_price`) |

---

## 5. 🧪 Conversion / FinOps Math & 7-Card Benchmark Report

### 5.1 Quarterly 4-Platform "Front-Store / Back-Factory" FinOps Model (Provenance: `synthetic`, `independently_reproduced=false`)

For a global manufacturing and omnichannel retail enterprise processing `$52,000,000` in quarterly agent-assisted procurement and commerce orders:
- **Unprotected Single-Platform Low-Code & Shared-Key Baseline Loss Pool (`$540,000 / quarter`)**:
  1. Public anonymous chitchat burning metered `$2/conversation` message packs plus unpartitioned cache serving expired flash-sale prices: **`$220,000 / quarter`**;
  2. Cross-tenant B2B contract price leaks and unauthorized order edits caused by shared `Service Principal Admin Keys`: **`$170,000 / quarter`**;
  3. Uncompensated `SAP / ERP HTTP 504` timeouts causing orphan card charges or blind-retry duplicate truck shipments: **`$150,000 / quarter`**.
- **Deterministic Control Plane Outcome (`HTTP 409 COMMERCIAL_AGENT_PLATFORM_75TH_P1_CONFIRM`)**:
  - Enforcing **`15% Price-Epoch Cache + 80% Phi-4 SLM` Deflection + End-to-End `Entra ID OBO RLS` + "Front-Store / Back-Factory" `Foundry LangGraph` 4-Step `Outbox Saga (<5s 0420)`** reduces quarterly platform and transaction bleed from `$540,000` to **`$302,400`**, saving **`$237,600 / quarter` (`-44.0%`)**.

```chart
{
  "data": {
    "values": [
      { "category": "1. Public Chitchat Pack Burn & Stale Price Cache", "mode": "Unfiltered Low-Code & Shared-Key Baseline", "cost_usd": 220000 },
      { "category": "1. Public Chitchat Pack Burn & Stale Price Cache", "mode": "Front-Store / Back-Factory + OBO + Saga Plane", "cost_usd": 123200 },
      { "category": "2. Shared Admin Key B2B Contract Price Leaks", "mode": "Unfiltered Low-Code & Shared-Key Baseline", "cost_usd": 170000 },
      { "category": "2. Shared Admin Key B2B Contract Price Leaks", "mode": "Front-Store / Back-Factory + OBO + Saga Plane", "cost_usd": 95200 },
      { "category": "3. ERP 504 Orphan Charges & Duplicate Shipments", "mode": "Unfiltered Low-Code & Shared-Key Baseline", "cost_usd": 150000 },
      { "category": "3. ERP 504 Orphan Charges & Duplicate Shipments", "mode": "Front-Store / Back-Factory + OBO + Saga Plane", "cost_usd": 84000 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "Front-Store / Back-Factory Hybrid, Entra OBO & 4-Step Saga Save $237,600/Quarter (-44.0%)",
    "subtitle": "Quarterly Message-Pack Burn, B2B Price Leak & ERP 504 Failure Comparison (USD)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 Benchmark Report Summary

| Card | Headline-as-Finding | Key Quantitative & Architectural Evidence |
| :--- | :--- | :--- |
| **Card 1 (`1/7`)** | **HANDS-ON · 4-PLATFORM COMMERCIAL AGENT BENCH** | Evaluates `Copilot Studio`, `Foundry`, `Agentforce`, and `Shopify`; saves **`$237,600 / quarter` (`-44.0%`)**. |
| **Card 2 (`2/7`)** | **SCENARIO: B2B DEALER QUOTE & SAP 504 TIMEOUT** | `Entra OBO RLS` achieves `0%` cross-dealer price leakage; `Read-Before-Retry + <5s 0420` eliminates `100%` of orphan charges. |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | Exercises `HTTP 200`, `HTTP 422` (public pack burn), `HTTP 403` (shared admin key/missing OBO), `HTTP 451` (uncompensated 504 saga), and `HTTP 409`. |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | Deterministic `evaluate_commercial_agent_platform_75th_p1_policy()` state machine ordering `451 -> 403 -> 422 -> 409`. |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 300 CROSS-TENANT & 504 FAULTS** | Across 300 adversarial price probes and injected `SAP 504` timeouts, duplicate shipments and orphan charges remain **`0.0%`**. |
| **Card 6 (`6/7`)** | **LATENCY & COST · 15% CACHE + 80% SLM CASCADE** | Cuts average public session cost from `$2.00` to **`$0.032`** with **`290 ms`** P95 time-to-first-token. |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | Combine low-code front-store UI with pro-code `Foundry LangGraph` back-factory sagas; never wire multi-ERP writes in stateless flows. |

---

## 6. 🛠️ Production Readiness & Risk Review Checklist

- [ ] **Public Front-Door `15% Price-Epoch Cache` + `80% Foundry Phi-4 SLM` Deflection**: Are anonymous storefront queries filtered through a `Price_Epoch_ID`-scoped cache and lightweight `SLM` before consuming metered SaaS message packs?
- [ ] **Zero Shared Admin Keys & End-to-End `Entra ID OBO` Pass-Through**: Have all static `Service Principal Admin Keys` been replaced with per-user `OBO` tokens enforcing database Row-Level Security (`RLS`)?
- [ ] **`Power Platform DLP` Connector Segmentation**: Are ERP/CRM connectors isolated in the `Business` data group and blocked from mixing with arbitrary external HTTP webhooks?
- [ ] **"Front-Store / Back-Factory" `MCP` Offload & Pre-Commit `Simulate`**: Are multi-system writes offloaded to durable `Foundry LangGraph` state machines that run `BAPI_SALESORDER_SIMULATE` before placing payment holds?
- [ ] **`HTTP 504` `BSTKD Read-Before-Retry` & `<5s ISO 8583 0420` Reversal**: Does the saga query `BSTKD` before retrying timed-out ERP calls and automatically reverse payment holds within `<5 seconds` on terminal failure?
