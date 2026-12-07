# 🏆 Historic 700th Bilingual SA Decision Guide Milestone: Commercial Agent Build-Path & 4-Platform Selection Playbook (`Microsoft Copilot Studio + Dynamics 365 Connectors` vs. `Azure AI Foundry + Semantic Kernel / LangGraph` vs. `Salesforce Agentforce` vs. `Shopify Sidekick / Storefront MCP` · 🏆 700th Bilingual Guide & 65th Pillar-1 Guide Dual Major Milestone!)

> **Document Metadata**
> - **Category**: Agentic Platform Selection, Real-Time Web Grounding (Web IQ) & Edge Governance (Pillar 1 · `#platform-grounding` · Guide `#65`)
> - **Guide ID**: `#700` (Round 581 · 🏆 **Historic 700th Bilingual AI Solution Architect Decision Guide & 65th Pillar-1 Guide Dual Major Milestone!** · SVG `#1,024` · Sandbox `#474` · Unit Test `#1,578`)
> - **Target Audience**: Enterprise Chief Architects, AI Platform & Digital Transformation VPs, ERP/CRM/Commerce Engineering Directors, Cloud & AI Solution Architects
> - **Interactive Sandbox**: `live-demo.en.html#commercial-agent-platform-700th-guide-sandbox` (`evaluate_commercial_agent_platform_700th_guide_policy`)
> - **Language / 切换语言**: [中文版本 (`commercial-agent-platform-copilot-studio-foundry-agentforce-shopify-700th-guide-faq.md`)](commercial-agent-platform-copilot-studio-foundry-agentforce-shopify-700th-guide-faq.md)

---

## 📌 1. Executive Summary

When enterprises architect commercial AI agents across consumer shopping, post-purchase support, B2B procurement, and quote-to-cash workflows, the foundational architectural decision is **how to Partition workloads between low-code SaaS agent platforms (`Microsoft Copilot Studio + Dynamics 365`, `Salesforce Agentforce`, `Shopify Sidekick`) and pro-code orchestration runtimes (`Azure AI Foundry + Semantic Kernel / LangGraph`)**. Production postmortems show that **over 66% of cross-tenant data leaks, partial multi-system dirty writes, and runaway cloud/license bills stem not from model quality, but from three architectural anti-patterns**:
1. **Hardcoding a Shared Admin Service Principal in Connectors Breaks Row-Level Security (`RLS`)**: Binding an ERP/CRM connector (`Dynamics 365 / SAP / Salesforce`) to a static global admin service account allows any user—or an attacker using indirect prompt injection—to query wholesale `COGS`, executive expenses, or another sales rep's confidential deal discounts. Production architectures ban static shared admin credentials on user-facing tools, enforcing **end-to-end `Entra ID On-Behalf-Of (OBO)` user token propagation, database-enforced `Row-Level Security (RLS)`, and `Power Platform DLP` connector exfiltration blocks** (`HTTP 451`).
2. **Chaining Synchronous Multi-System Writes Inside Low-Code Topic Flows Causes Uncompensated Dirty Writes**: Low-code canvases excel at conversational UX, Adaptive Cards, and single-system CRM reads/writes. However, chaining `"Charge Stripe -> Lock WMS Stock -> Create SAP Order -> Update CRM"` as synchronous HTTP nodes inside a low-code topic flow leaves orphan charges and locked inventory whenever step 3 times out. Architects enforce a **"Front-Store / Back-Factory" hybrid architecture: `Copilot Studio / Agentforce` serves as the Front-Store UI and identity host, while multi-system transactional writes are offloaded via `MCP (Model Context Protocol)` to a pro-code `Azure AI Foundry + LangGraph / Semantic Kernel` durable `Outbox Saga` service** (`HTTP 422`).
3. **Routing 100% of Anonymous Public Storefront Traffic into `$2/Conversation` SaaS Licenses or Frontier Models Explodes FinOps Budgets**: Exposing a per-conversation licensed CRM agent or frontier reasoning model directly to millions of anonymous e-commerce window-shoppers asking basic sizing/shipping questions drives negative unit economics. Public storefronts must deploy a **3-tier FinOps funnel (`15% Price-Epoch Semantic Cache -> 80% Azure AI Foundry Phi-4 / Mini SLM at <$0.002/chat -> 5% authenticated transactional escalation`)** (`HTTP 403`).

| Selection Dimension | `Microsoft Copilot Studio + Dynamics 365` | `Azure AI Foundry + Semantic Kernel / LangGraph` | `Salesforce Agentforce` | `Shopify Sidekick + Storefront MCP` |
|---|---|---|---|---|
| **Architectural Role** | **Employee productivity (`M365 / Teams`) + 1,400+ governed connectors low-code hub** | **High-scale B2C commerce, deterministic fiduciary control plane & pro-code `Saga` core** | **CRM-native autonomous sales/service agent tightly coupled to Salesforce Data Cloud** | **Turnkey DTC merchant ops copilot (`Sidekick`) & standardized `Storefront MCP` server** |
| **Best Commercial Fit** | Internal employee B2B requisitions, T&E approvals, IT/HR helpdesks & D365 sales assist | High-traffic consumer shopping agents, custom 6-Plane guardrails & multi-ERP payment Sagas | Enterprises standardized on Salesforce Sales/Service Cloud & Data Cloud | Shopify Plus DTC brands launching instant on-site shopping assistants & bundle carts |
| **Time-to-Market** | **Fastest for Enterprise (`1–3 weeks`)** (Native Teams/M365 UI & pre-built connectors) | Medium (`4–8 weeks`) (Requires custom state machines & CI pipelines; highest long-term control) | Fast (`2–4 weeks`) (Assuming clean Salesforce Data Cloud object harmonization) | **Fastest for DTC (`Days to 2 weeks`)** (Zero-ops native storefront activation) |
| **Identity & Security Boundary** | ⭐⭐⭐⭐⭐ (Native `Entra ID OBO`, `Power Platform DLP`, Purview audit & tenant isolation) | ⭐⭐⭐⭐⭐ (Private VNet, HSM signing, deterministic Python/Rust gates & offline verification) | ⭐⭐⭐⭐⭐ (Einstein Trust Layer zero-retention masking + native CRM Sharing Rules) | ⭐⭐⭐⭐ (Scoped strictly to public catalog and buyer-specific checkout tokens) |
| **Model Routing & Unit FinOps** | ⭐⭐⭐ (Predictable message-pack licensing for authenticated employees & B2B portals) | **⭐⭐⭐⭐⭐ (Best Unit Economics)** (Supports `PTU`, `80% SLM` deflection, `<$0.01/session`) | ⭐⭐ (Per-conversation / Flex Credit pricing requires edge deflection for public B2C) | ⭐⭐⭐⭐⭐ (`Sidekick` included in plan; `Storefront MCP` free for external agent calls) |

---

## 🎯 2. Solution Architect Deep-Dive Q&A (Q1 / Q2 / Q3)

### Q1: Why do leading enterprises combine `Copilot Studio / Agentforce` with `Azure AI Foundry + LangGraph / Semantic Kernel` in a "Front-Store / Back-Factory" hybrid pattern?
- **Business Pain Point**: Building custom chat widgets, Teams bots, and OAuth connectors from scratch in Python wastes months of engineering time. Conversely, implementing cryptographic `Google AP2` mandate verification, Hamilton cent-level split settlement, or a 4-step `SAP S/4HANA` compensating saga inside a visual low-code flowchart creates an untestable, brittle system that fails under `HTTP 504` timeouts.
- **Architectural Guardrail**:
  1. **Front-Store (Channel UX, Identity & Read Connectors)**: Use `Microsoft Copilot Studio` (for Teams, M365 Copilot, and D365 users) or `Agentforce / Shopify` to handle multi-turn intent slot-filling, host-native Adaptive Cards / `A2UI`, and `Entra ID OBO` authentication.
  2. **Back-Factory (Deterministic Control Plane & Durable Saga via `MCP`)**: Expose financial guardrails, `Web IQ` two-stage grounding, and multi-system `Simulate -> Hold -> Commit -> Capture` sagas as governed **`MCP` tools** hosted on **`Azure AI Foundry + LangGraph / Semantic Kernel`** (**`HTTP 422 UNCOMPENSATED_LOWCODE_MULTI_SYSTEM_WRITE_SAGA_VETO`**).

### Q2: How do we guarantee that a prompt injection can never trick an enterprise ERP/CRM agent into leaking another customer's pricing or wholesale `COGS`?
- **Business Pain Point**: When an agent connects to `Dynamics 365`, `SAP`, or `Salesforce` using a shared backend `Service Principal` and relies on system-prompt instructions (`"Only show data belonging to user_id=X"`) for access control, adversarial prompts bypass the filter in `>40%` of red-team trials.
- **Architectural Guardrail**:
  1. **Mandatory `Entra ID On-Behalf-Of (OBO)` User Token Propagation**: Exchange the caller's authenticated `Entra ID` token for a downstream `OBO` user token on every tool call so the target database (`Dataverse / SAP HANA / Salesforce`) enforces native **Row-Level Security (`RLS`)** at the storage engine layer.
  2. **`Power Platform DLP` Connector Classification**: Lock ERP/CRM connectors inside the `Business` DLP group and block co-orchestration with any external HTTP/email connector (**`HTTP 451 SHARED_SERVICE_PRINCIPAL_ADMIN_BYPASS_OR_MISSING_OBO_RLS_BREACH`**).

### Q3: How do we prevent public B2C storefront traffic from burning through `$2/conversation` licenses or frontier LLM token budgets?
- **Business Pain Point**: Public e-commerce sites see `95%+` non-transactional browsing queries. Routing every anonymous `"Do you ship to Canada?"` query into a per-conversation enterprise agent license or frontier reasoning model destroys gross margin.
- **Architectural Guardrail**:
  1. **`15 / 80 / 5` Tiered FinOps Routing Funnel**: Serve **`15%`** of repetitive catalog/FAQ queries from a `(Tenant + Locale + Price_Epoch)` semantic cache, route **`80%`** of browsing and discovery queries through `Azure AI Foundry` compact SLMs (`Phi-4 / GPT-4o-mini` at `<$0.002/session`), and escalate only **`5%`** of authenticated checkout, RMA, or B2B negotiation intents to frontier models or CRM agents with hard per-session dollar caps (`$0.25` B2C / `$1.50` B2B) (**`HTTP 403 UNFILTERED_PUBLIC_TRAFFIC_LICENSE_OR_TOKEN_FINOPS_BLEED_VETO`**).

---

## 🧭 3. Visual Architecture & Sequence Diagrams

### 3.1 High-DPI Architecture Panorama (SVG #1,024 · 🏆 700th Guide Milestone)

![Historic 700th Guide: Commercial Agent Platform & Build-Path Selection Architecture](../assets/svg/1024-commercial-agent-platform-selection-700th-guide-2026-12-08.svg)

### 3.2 4-Platform Commercial Agent Build-Path Decision Tree (Mermaid)

```mermaid
flowchart TD
    A[Commercial Agent Platform & Build-Path Selection] --> B{Primary User Persona, Core System & Customization Depth?}
    B -->|Internal Employee Procurement / T&E / Sales<br/>Native Teams/M365 UX + D365/SAP governed connectors| C[Microsoft Copilot Studio<br/>+ Dynamics 365 & Power Platform DLP]
    B -->|High-Traffic Public B2C or Multi-ERP Core Transactions<br/>Deterministic AP2/SPT control plane + SLM FinOps| D[Azure AI Foundry<br/>+ Semantic Kernel / LangGraph]
    B -->|Deep Salesforce CRM Enterprise<br/>Native Sales/Service Cloud workflows & Sharing Rules| E[Salesforce Agentforce<br/>+ Data Cloud & Einstein Trust]
    B -->|Shopify Plus DTC Brand<br/>Turnkey storefront stylist, Cart Transform & MCP| F[Shopify Sidekick<br/>+ Storefront MCP & Functions]

    C & D & E & F --> G[Three "Front-Store / Back-Factory" Golden Rules]
    G --> G1[Gate 1: End-to-End Entra ID OBO User Token + Database RLS Isolation HTTP 451]
    G --> G2[Gate 2: Offload Multi-System Writes via MCP to Foundry Outbox Saga HTTP 422]
    G --> G3[Gate 3: 15% Cache + 80% SLM Public Traffic Deflection Funnel HTTP 403]
```

### 3.3 "Front-Store / Back-Factory" Hybrid Execution (`Copilot Studio` + `Foundry LangGraph MCP`) Sequence (Mermaid)

```mermaid
sequenceDiagram
    autonumber
    participant User as Buyer / Procurement Rep (Teams / Web)
    participant Front as Front-Store: Copilot Studio / Edge SLM Router
    participant Back as Back-Factory: Azure AI Foundry + LangGraph (MCP Server)
    participant Gate as Fiduciary Control Plane (AP2 / DLP / RLS)
    participant ERP as Core Systems (Dynamics 365 / SAP / Stripe)

    User->>Front: 1. "Reorder 50 barcode scanners at our East-Region contract tier"
    Front->>Gate: 2. Extract caller Entra ID JWT & perform On-Behalf-Of (OBO) token exchange
    Gate->>Gate: 3. Enforce Power Platform DLP + scope token to East-Region RLS
    Front->>Back: 4. Invoke governed MCP tool on Foundry LangGraph durable Saga service
    Back->>ERP: 5. Call D365/SAP Simulate with user OBO token (DB enforces RLS)
    ERP-->>Back: 6. Return verified contract total $8,500 -> compute SHA-256 checkout_hash
    Back-->>Front: 7. Return signed quote payload -> render native Adaptive Card for approval
    User->>Back: 8. Manager signs via FIDO2 / Entra SOD -> Outbox Saga executes Hold & Commit
```

---

## 📊 4. 4-Platform Commercial Agent Comparison Matrix

| Evaluation Dimension | `Microsoft Copilot Studio + D365` | `Azure AI Foundry + SK / LangGraph` | `Salesforce Agentforce` | `Shopify Sidekick + Storefront MCP` |
|---|---|---|---|---|
| **Control-Plane Customization** | Medium-High (Declarative topics + custom code nodes + external `MCP` extensions) | **Highest (100% Pro-Code)** (Custom cryptographic mandates, state graphs & CI evals) | Medium (Atlas reasoning engine + Salesforce Flow / Apex actions) | E-Commerce Specialized (`Storefront MCP` + `Shopify Functions` Wasm) |
| **Identity & `RLS` Propagation** | **Industry Benchmark** (Native `Entra ID OBO` across D365, Dataverse, M365 & SAP) | **Highest Flexibility** (Custom JWT/OBO middleware & private VNet enclaves) | **Strong CRM Native** (Inherits Salesforce Profiles, Roles & Sharing Rules) | Storefront Scoped (Public catalog + buyer-scoped `CustomerAccessToken`) |
| **Cross-System `Saga` Durability** | Best for single-turn connectors; offload multi-ERP sagas via `MCP` to Foundry | **Industry Benchmark** (`LangGraph Postgres Checkpointer` / `Durable Functions`) | Strong inside Salesforce Cloud; pair with MuleSoft for external ERPs | Native cart-to-checkout atomic mutations |
| **Model Routing & FinOps** | Managed message-pack consumption | **Best Unit Economics** (`15% Cache + 80% Phi-4 SLM + 5% Frontier LLM`, `PTU` support) | Per-conversation or Einstein Flex Credits | Included in Shopify / Shopify Plus merchant subscription |
| **Pricing Model (`official_list_price`)** | Message packs (`$200 / 25k messages`) or M365 Copilot seat license (`official_list_price`) | Pay-as-you-go token pricing or provisioned `PTU` capacity | Per-conversation (`~$2` base list) or Flex Credit tiers | Bundled in Shopify Plus (`$2,300+/mo` list) |

---

## 🧪 5. FinOps Impact & 7-Card Benchmark Report (4:5 Visual Deck)

> Provenance Disclosure: `provenance = synthetic`, `independently_reproduced = false`. Modeled on an omnichannel enterprise operating internal B2B procurement alongside **3M monthly consumer storefront sessions** facing a **`$550,000 / quarter`** exposure pool from shared-admin privilege escalation risks, uncompensated low-code timeout dirty writes, and unfiltered public traffic burning per-conversation licenses and frontier tokens. Enabling `commercial-agent-platform-700th-guide-sandbox` recovers **`$242,000 / quarter` (`-44.0%` reduction)**.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">1 / 7 · HANDS-ON · 700TH GUIDE MILESTONE</div>
    <h4 style="margin:6px 0;font-size:15px;">Front-Store/Back-Factory &amp; 80% SLM Funnel Save $242.0k/Qtr (-44%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">Cuts quarterly public conversation license bleed, partial multi-system dirty writes, and RLS audit exposure from $550,000 to $308,000.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: HYBRID B2B &amp; B2C AGENT</div>
    <h4 style="margin:6px 0;font-size:15px;">100% Block on Shared Admin Keys &amp; $0.002/Session SLM Deflection</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) Entra OBO &amp; RLS: HTTP 451 · 2) MCP Saga Offload: HTTP 422 · 3) 80% SLM FinOps Funnel: HTTP 403 · 4) Optimization: HTTP 409.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">Historic 700th Guide &amp; Test #1,578 Verify All 5 Platform States</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">Covers 200 baseline, 451 shared admin key or missing OBO RLS, 422 uncompensated low-code multi-system write, 403 unfiltered public traffic bleed, and 409.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">CommercialAgentPlatform700thGuidePolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="platform_700th_optim_409"
savings_usd=242000.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">Precedence: 451 OBO/RLS Security &gt; 403 FinOps &gt; 422 Saga Offload</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">When a tool invocation violates both Entra ID OBO row-level security and multi-system saga rules, the control plane halts with HTTP 451 first.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">Edge Semantic Cache + Foundry Phi-4 SLM TTFT &lt; 160ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">95% of discovery and FAQ traffic resolves in under 160ms via cache and compact SLMs; only the 5% transactional tier invokes durable MCP Sagas.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ Copilot Studio for Employee UX; Foundry+LangGraph for Core Sagas</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ Never bind shared admin keys to user-facing connectors; never expose unthrottled $2/conv licenses to anonymous web traffic.</p>
  </div>
</div>

---

## 🛠️ 6. Production Architecture & Risk Review Checklist

- [ ] **End-to-End `Entra ID On-Behalf-Of (OBO)` & Database `RLS` Gate (`HTTP 451`)**: Are all user-facing ERP/CRM connectors configured to propagate the caller's `OBO` user token (zero static shared admin keys) under strict `Power Platform DLP` exfiltration policies?
- [ ] **"Front-Store / Back-Factory" `MCP` Saga Offload Gate (`HTTP 422`)**: Are multi-system write transactions offloaded from low-code topic flows via `MCP` to a durable `Azure AI Foundry + LangGraph / Semantic Kernel` `Outbox Saga` runtime?
- [ ] **`15% Cache + 80% SLM` Public Traffic FinOps Funnel (`HTTP 403`)**: Does public storefront traffic pass through a `(Tenant + Price_Epoch)` semantic cache and compact SLM tier (`Phi-4 / Mini`) before escalating authenticated transactional intents?
- [ ] **Deterministic CI/CD Regression Suite**: Are all tool schemas, margin floors, and mandate verifiers gated by automated unit tests (such as the 1,578 tests in this repository) prior to production deployment?
