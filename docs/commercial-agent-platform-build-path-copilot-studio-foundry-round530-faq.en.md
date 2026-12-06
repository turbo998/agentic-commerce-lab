# 🏆 Commercial Agent Build-Path & 4-Platform Selection Guide: `Microsoft Copilot Studio + Dynamics 365` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP` (🏆 Round 530 & 60th Pillar-1 Guide Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing enterprise agent build paths, hybrid low-code/pro-code orchestration, identity propagation, and license FinOps across retail, B2B procurement, and SaaS platforms
> - **Core Scenario**: An implementation team configures a low-code `Copilot Studio` or `Agentforce` connector using a static shared `Service Principal Admin Key` against `Dynamics 365 / SAP / Salesforce`, allowing Distributor A to query Distributor B's confidential net contract pricing in plain chat (bypassing Row-Level Security `RLS`); a stateless low-code workflow chains `"1. Charge Stripe $1,200 -> 2. Call SAP S/4HANA BAPI to create sales order"`, and when SAP returns `HTTP 504 Gateway Timeout`, the lack of a durable compensating `Saga` leaves the customer's card charged with zero ERP order created; and exposing a `$2/conversation` or per-message-pack enterprise agent directly to 500,000 anonymous public window-shoppers and scraper bots exhausts the annual license budget in 72 hours
> - **Milestone Badge**: **🏆 Nightly Research Round 530 & 60th Pillar-1 Guide Dual Major Milestone (#649 · SVG #973 · Sandbox #423 · Test #1,527)**
> - **Bilingual Edition**: [**English (Current)**](commercial-agent-platform-build-path-copilot-studio-foundry-round530-faq.en.md) | [**中文版 (`commercial-agent-platform-build-path-copilot-studio-foundry-round530-faq.md`)**](commercial-agent-platform-build-path-copilot-studio-foundry-round530-faq.md)

![Commercial Agent Build-Path 4-Platform Selection Architecture](../assets/svg/973-commercial-agent-platform-build-path-round530-60th-p1-2026-12-06.svg)

---

## 1. 📌 Executive Summary

Selecting a commercial agent platform is never a binary choice between pure low-code and pure pro-code. Solution Architects must align **user persona (authenticated internal staff vs. anonymous public consumers), transaction complexity (single-system read Q&A vs. cross-ERP/PSP distributed writes), and licensing model (per-message/conversation packs vs. raw token/PTU compute)** through a **"Front-Store / Back-Factory (`Low-Code Experience + Pro-Code Durable Saga`)"** hybrid architecture governed by three deterministic guardrails:
1. **Total Ban on Static Shared Admin Keys + End-to-End `Entra ID On-Behalf-Of (OBO)` Identity Propagation & `Power Platform DLP` Isolation**: Regardless of whether the frontend uses `Copilot Studio`, `Agentforce`, or a custom UI, backend calls to `Dynamics 365`, `SAP S/4HANA`, or `Salesforce` must never use a static shared `Admin Service Principal`! Propagate the caller's real authenticated identity end-to-end via **`OAuth 2.0 On-Behalf-Of (OBO)`** so database Row-Level Security (`RLS`) enforces tenant boundaries natively, paired with `Power Platform DLP` policies blocking unauthorized outbound webhooks (blocking violations with `HTTP 403`);
2. **"Front-Store / Back-Factory" Split: Offload Cross-System Writes (`ATP Lock + Payment + ERP Order`) via `MCP` to `Azure AI Foundry + LangGraph` Durable `Outbox Sagas`**: Use low-code canvases ("Front-Store") for rapid multi-turn slot filling, Teams/Adaptive Card approvals, and single-CRM reads, but never execute distributed multi-system writes inside stateless connectors! Delegate all state-mutating checkout, RMA, and quote-to-order actions over **`Model Context Protocol (MCP)`** to **`Azure AI Foundry (LangGraph / Durable Functions)`** ("Back-Factory"), enforcing the 4-step compensating `Saga`: **`Simulate -> Pre-Auth Hold -> Read-Before-Retry BSTKD -> Capture / <5s 0420 Reversal`** (blocking violations with `HTTP 422`);
3. **Public Consumer Edge `Semantic Cache + 80% Foundry Phi-4 SLM` Deflection Funnel**: Never expose `$2/conversation` or message-pack enterprise agents directly to raw public web traffic! Place an edge semantic cache and **`Azure AI Foundry Phi-4 / GPT-4o-mini SLM`** in front of public storefronts to resolve `80%` of sizing, FAQ, and browsing traffic at `<$0.0003` per turn—escalating only verified high-intent transactional turns (`CHECKOUT`, `RMA_CLAIM`, `QUOTE_APPROVAL`) to paid workflow engines and cutting license burn by **`76%`** (blocking violations with `HTTP 451`).

**Architect's 4-Platform Commercial Agent Selection Summary**:
- **Internal B2B procurement, finance AP/AR workflows & organizations standardized on `M365 Teams + Dynamics 365`**: Choose **`Microsoft Copilot Studio + Dynamics 365 Connectors`**;
- **High-traffic public C2B shopping assistants, complex multi-agent graphs & cross-ERP (`SAP / D365 / Stripe`) durable compensating `Sagas`**: Choose **`Azure AI Foundry + Semantic Kernel / LangGraph`**;
- **Sales pipeline, `CPQ` deal desk & service ticketing natively anchored in `Salesforce Sales/Service Cloud`**: Choose **`Salesforce Agentforce (Atlas Reasoning Engine + Data Cloud Zero-Copy)`**;
- **D2C brand storefronts, merchant back-office operations & standardized cart/checkout tool execution**: Choose **`Shopify Sidekick + Shopify Storefront / Catalog MCP`**.

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: In our B2B dealer portal, Dealer A asked the low-code assistant for "recent chip contract discounts" and the agent printed Rival Dealer B's confidential pricing—how did that happen?
- **Root Cause**: The connector was authenticated with a static shared `Service Account Admin Key` instead of propagating the logged-in user's `Entra ID OBO` token, bypassing CRM/ERP Row-Level Security (`RLS`).
- **Deterministic Architectural Redline (`HTTP 403 STATIC_SHARED_ADMIN_KEY_BYPASSING_ENTRA_OBO_RLS_VETO`)**:
  1. **Mandatory `Entra ID OBO` Token Propagation**: Require every CRM/ERP connector or MCP tool call to carry a cryptographically verified `Entra_OBO_User_Token` matching the session principal (`HTTP 403`).

### Q2: Why did 42 customer orders get charged on Stripe without any sales order appearing in SAP S/4HANA when we built checkout inside a synchronous low-code flow?
- **Root Cause**: When SAP returned an intermittent `HTTP 504 Gateway Timeout` after step 1 (Stripe charge), the stateless low-code flow aborted without checking `BSTKD` idempotency or firing an `ISO 8583 0420` payment reversal.
- **Deterministic Architectural Redline (`HTTP 422 STATELESS_LOWCODE_CONNECTOR_CROSS_ERP_DIRTY_WRITE_BREACH`)**:
  1. **`MCP` Offload to Durable `Foundry LangGraph Outbox Saga`**: Block direct multi-system writes inside stateless flows; require durable checkpointed `LangGraph` Sagas with automatic `<5s 0420` compensating rollback (`HTTP 422`).

### Q3: How do we prevent 500,000 anonymous Black Friday window-shoppers from burning through our `$2/conversation` or `25,000-message` enterprise license packs in 72 hours?
- **Root Cause**: Routing unauthenticated top-of-funnel browsing queries directly into per-message/per-conversation licensed enterprise orchestrators.
- **Deterministic Architectural Redline (`HTTP 451 UNFILTERED_PUBLIC_TRAFFIC_BURNING_PER_MESSAGE_LICENSE_PACK`)**:
  1. **`80% Foundry SLM + Edge Semantic Cache` Pre-Filter**: Route anonymous browsing/FAQ turns to `Foundry Phi-4 SLM` + Redis cache, invoking paid enterprise orchestrators only on authenticated transactional intents (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + Front-Store/Back-Factory Plane + Sequence)

### 3.1 4-Platform Commercial Agent Build-Path Selection Decision Tree
```mermaid
flowchart TD
    A[Commercial Agent Build-Path & Platform Selection] --> B{Target Persona, Core System of Record & Transaction Scope?}
    B -->|Internal Enterprise Staff (M365 Teams) & Dynamics 365 Workflows<br/>Requires rapid 2-week rollout, native Entra OBO & Adaptive Cards| C["Microsoft Copilot Studio + Dynamics 365<br/>(Native Entra ID OBO + 1,400+ Connectors + Teams HITL)"]
    B -->|Public High-Traffic C2B Storefront, Multi-Agent DAGs<br/>or Cross-ERP (SAP/Stripe/WMS) Durable Compensating Sagas| D["Azure AI Foundry + Semantic Kernel / LangGraph<br/>(Durable Outbox Saga + 80% SLM Funnel + Zero Message Tax)"]
    B -->|Sales, CPQ & Service Workflows 100% Inside Salesforce<br/>Requires Zero-Copy Data Cloud context & Atlas Topic routing| E["Salesforce Agentforce (Atlas Engine)<br/>(Native CRM Context + Fronted by SLM Filter for Public Web)"]
    B -->|D2C Brand Storefronts, Cart Building & Merchant Operations<br/>Requires turnkey catalog, cart & checkout MCP primitives| F["Shopify Sidekick & Storefront MCP<br/>(Native Catalog/Cart MCP + Embedded Merchant Copilot)"]
```

### 3.2 End-to-End "Front-Store / Back-Factory" Hybrid Architecture & Control Plane
```mermaid
flowchart LR
    subgraph Traffic["Public Storefront & Enterprise B2B Traffic"]
        T1["500k Public Window-Shopper & Sizing Queries"]
        T2["Authenticated B2B Quote & Cross-ERP Order"]
    end

    subgraph ControlPlane["Deterministic Front-Store / Back-Factory Control Plane"]
        G1["Gate 1: End-to-End Entra ID OBO & DLP Gate<br/>Ban shared admin keys + enforce DB RLS (HTTP 403)"]
        G2["Gate 2: MCP Offload to Foundry LangGraph Saga Gate<br/>Mandate durable 4-step compensating Saga (HTTP 422)"]
        G3["Gate 3: Edge Cache & 80% Phi-4 SLM Funnel Gate<br/>Deflect public browsing from message packs (HTTP 451)"]
    end

    subgraph HybridStack["Hybrid Execution Outcome"]
        H1[Zero RLS Leaks + Zero 504 Orphan Charges + -43% Platform TCO]
    end

    T1 --> G3
    T2 --> G1 --> G2
    G2 & G3 -->|HTTP 409/200 Verified Hybrid Execution| H1
```

### 3.3 "Front-Store" `Copilot Studio / Sidekick` UI + "Back-Factory" `Foundry LangGraph` Cross-`SAP` Saga Sequence
```mermaid
sequenceDiagram
    autonumber
    participant USR as Shopper / B2B Buyer
    participant FRONT as Front-Store: Copilot Studio / Storefront UI (+ SLM Funnel)
    participant BACK as Back-Factory: Azure AI Foundry (LangGraph Saga Engine)
    participant ERP as Stripe PSP & SAP S/4HANA ERP

    USR->>FRONT: 1. Ask sizing & spec questions (80% deflected by Edge Cache + Foundry Phi-4 SLM; anti-HTTP 451)
    USR->>FRONT: 2. Confirm $2,400 order -> Front-Store attaches caller Entra ID OBO JWT (anti-HTTP 403 RLS bypass)
    FRONT->>BACK: 3. Invoke Back-Factory LangGraph checkout tool over MCP (anti-HTTP 422 stateless dirty write)
    BACK->>ERP: 4. Step 1: SAP BAPI_SALESORDER_SIMULATE -> Step 2: Stripe Pre-Auth Hold ($2,400)
    BACK->>ERP: 5. Step 3: Create SAP Order (read BSTKD on 504; fire <5s 0420 reversal if aborted)
    BACK-->>FRONT: 6. Return atomic cross-system order receipt (HTTP 409)
```

---

## 4. 📊 4-Platform Commercial Agent Build-Path Comparison Matrix

| Evaluation Dimension | `Microsoft Copilot Studio + D365` | `Azure AI Foundry + SK / LangGraph` | `Salesforce Agentforce` | `Shopify Sidekick & Storefront MCP` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Commercial Sweet Spot** | Internal employee procurement, finance ops, Teams HITL & D365 | High-scale public C2B, multi-agent DAGs & cross-ERP `Sagas` | Salesforce-native Sales, `CPQ` & Service Cloud orgs | D2C brand storefronts, cart building & merchant ops |
| **Cross-System Write Durability (`Saga`)** | Medium (best when delegating multi-ERP writes to Foundry via `MCP`) | **Best-in-Class** (native LangGraph checkpoints, Outbox & `0420` rollback) | Medium (strong inside Salesforce; needs MuleSoft/Foundry across ERPs) | High within commerce checkout (native cart/inventory locks) |
| **Identity Propagation & `RLS` (`OBO`)** | **Best-in-Class** (native `Entra ID OBO` + `Power Platform DLP`) | **Very Strong** (full custom JWT verification & API Center policies) | **Very Strong** (Salesforce Profiles, Permission Sets & Trust Layer) | Strong (Customer Access Token scoped per storefront buyer) |
| **Public Web Traffic FinOps** | Medium (message packs require fronting by Foundry SLM for public web) | **Highest** (pay only raw token/PTU compute; native `80% SLM` routing) | Lower (`~$2/conversation` or Flex Credits require strict front filtering) | **Highest** (bundled in Shopify plan with standard API rate limits) |
| **Official Reference Pricing (`official_list_price`)** | `$200 / 25,000 Messages` pack or included with M365 Copilot | Raw Azure OpenAI / Foundry token or reserved `PTU` pricing | `~$2 / Conversation` or action-based `Flex Credits` | Bundled in `Shopify / Shopify Plus` subscription |

---

## 5. 🧪 `Entra OBO`, `MCP LangGraph Saga` & `80% SLM` Funnel Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_platform_build_r530_policy` in `lab/webiq_commerce_demo.py` (modeling a `$490,000/quarter` exposure pool across shared-admin-key `RLS` data leaks, stateless `HTTP 504` orphan card charges, and public-traffic message-pack exhaustion; `provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$490,000` quarterly `RLS` leak, `504` dirty-write, and message-pack burn exposure pool, enabling the Front-Store / Back-Factory hybrid stack reduces net cost to `$279,300`, **saving `$210,700/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Vetoes static shared admin keys bypassing `Entra ID OBO` (`HTTP 403`), blocks stateless cross-ERP/payment writes lacking a durable `LangGraph Saga` (`HTTP 422`), and halts unfiltered public chat burning message packs (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 403` (static shared admin key bypassing `Entra OBO` & `RLS`), `HTTP 422` (stateless low-code cross-ERP write without `Foundry LangGraph Outbox Saga`), `HTTP 451` (unfiltered public traffic exhausting per-message/conversation packs), and `HTTP 409` (Round 530 & 60th Pillar-1 guide milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `PlatformBuildR530PolicyInput` contract and hybrid orchestrator gate. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 cross-tenant B2B price probes, injected `SAP 504` timeouts, and 500k public bot spikes, unauthorized `RLS` reads and orphan charges remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | `Entra OBO` JWT validation, semantic cache lookup, and `MCP Saga` handoff execute in P95 `< 0.7ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Omnichannel enterprises combining internal M365/CRM workflows with high-volume public commerce; **Not for**: Static brochure websites. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Ban static shared admin keys on all connectors; enforce end-to-end `Entra ID On-Behalf-Of (OBO)` JWT propagation and `Power Platform DLP`**: Guarantee strict CRM/ERP Row-Level Security (`RLS`) isolation (preventing `HTTP 403`).
- [ ] **Decouple "Front-Store UI" from "Back-Factory Saga": offload all cross-ERP/PSP writes over `MCP` to `Azure AI Foundry LangGraph` durable Sagas**: Eliminate `HTTP 504` orphan card charges (preventing `HTTP 422`).
- [ ] **Front public consumer channels with an Edge Semantic Cache + `Foundry Phi-4 SLM` (`80%` deflection)**: Escalate only high-intent transactional turns to per-message/conversation engines, cutting license burn by `76%` (preventing `HTTP 451`).
