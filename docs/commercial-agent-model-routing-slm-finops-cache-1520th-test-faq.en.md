# 🏆 Commercial Agent Model Routing (`SLM vs. Frontier LLM`), Tenant-Scoped Semantic Caching & Token FinOps Circuit-Breaker Agent Selection: `Azure AI Foundry Model Router` vs. `AWS Bedrock Intelligent Prompt Routing` vs. `Portkey / LiteLLM + Redis` vs. `Cloudflare AI Gateway` Architecture Guide (🏆 1,520th Unit Test & 60th Pillar-5 Guide Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing tiered model-routing funnels (`SLM vs. Frontier LLM`), tenant- and price-epoch-scoped semantic caches, and `Denial-of-Wallet` token budget circuit breakers for high-traffic retail shopping assistants, customer support agents, and B2B procurement copilots
> - **Core Scenarios**: Routing 100% of anonymous `"do you have this shirt in Medium?"` and `"where is my package?"` queries to a `$15/$60 per 1M token` frontier reasoning model—spending `$0.18` in inference cost per visitor when average visitor gross margin contribution is only `$0.12`; a global vector semantic cache matching a `0.96` cosine similarity query and leaking Enterprise Customer A's `40%` negotiated contract discount (or yesterday's expired flash-sale price) to retail shopper B; and an agent getting stuck in a 45-turn retry loop against a `503` ERP endpoint, burning `$19.00` in context tokens in 90 seconds
> - **Milestone Badge**: **🏆 Historic 1,520th Deterministic Unit Test & 60th Pillar-5 (SaaS / FinOps) Guide Dual Major Milestone (Round 523 · #642 · SVG #966 · Sandbox #416)**
> - **Language / 双语版本**: [**English (Current)**](commercial-agent-model-routing-slm-finops-cache-1520th-test-faq.en.md) | [**中文 (`commercial-agent-model-routing-slm-finops-cache-1520th-test-faq.md`)**](commercial-agent-model-routing-slm-finops-cache-1520th-test-faq.md)

![Commercial Agent Model Routing, Scoped Semantic Cache & Token FinOps Architecture](../assets/svg/966-commercial-model-routing-finops-cache-1520th-test-2026-12-05.svg)

---

## 1. 📌 Executive Summary

In high-volume digital commerce, routing every shopper query to a frontier reasoning model destroys unit economics. To keep **Inference Cost per Session below `10%` of expected visitor contribution margin**, Solution Architects must enforce three deterministic AI Gateway and FinOps guardrails:
1. **4-Tier Complexity & Financial-Stakes Routing Funnel (`15% Scoped Cache -> 80% Fast SLM -> 5% Frontier Reasoning LLM`)**: Never invoke a `$15/$60` per-million-token frontier model for catalog filtering, size lookups, or order tracking. Classify intent at the edge in `<5ms`: serve `15%` of repetitive policy FAQs from a scoped semantic cache (`$0` token cost), route **`80%` of routine catalog search, slot extraction, and WISMO triage to a Small Language Model (`Phi-4 / GPT-4o-mini / Claude Haiku / Gemini Flash` at `15–30x` lower cost and `<250ms` TTFT)**, and reserve frontier reasoning models strictly for the **`5%` of high-stakes multi-merchant sagas, B2B `CLM` redlines, and `>$500` dispute arbitrations** (`HTTP 422`);
2. **Partitioned Semantic Cache Keys (`Tenant_Tier + Locale + Catalog_Price_Epoch + Vector`) & Transactional Bypass**: Unscoped vector caches leak private B2B contract prices across tenants and serve stale promotional prices after a sale ends. Every semantic cache lookup must be hard-partitioned by `(Tenant_Or_Pricing_Tier_ID, Currency_Locale, Catalog_Price_Epoch_Version)`, and any turn invoking live inventory, cart mutation, or payment tools must **bypass semantic caching 100%** (`HTTP 403`);
3. **Per-Session Dollar Budget Breaker (`<=$0.25` Anonymous / `<=$1.50` Authenticated), `3-Strike` Tool-Loop Termination & Static Prompt Prefix Pinning**: Enforce a hard per-session token spend cap and abort execution immediately if an agent invokes the same `(tool_name, args_hash)` **3 consecutive times**; simultaneously pin static system instructions and tool schemas (`>1,024 tokens`) at the start of every prompt—never injecting per-second timestamps at token 0—to achieve a `75%–90%` Prompt Prefix KV-Cache discount (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Native `Phi-4 SLM -> Frontier LLM` Complexity Routing & `PTU` Spillover Governance**: Choose **`Azure AI Foundry Model Router + Azure API Management (APIM)`**;
- **Managed Intra-Family Prompt Complexity Routing & Native Prompt Caching**: Choose **`AWS Bedrock Intelligent Prompt Routing`**;
- **Multi-Cloud Fallback, Per-Customer Virtual-Key Dollar Caps & Custom Redis Cache Keys**: Choose **`Portkey` or `LiteLLM + Redis Vector`**;
- **Global CDN Edge Bot Rate-Limiting (`Web Bot Auth`) & Edge Caching**: Choose **`Cloudflare AI Gateway`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: Why did our AI shopping assistant generate a `$180,000` monthly LLM bill (`$14` per converted order) when 85% of questions were simple size and shipping checks?
- **Root Cause**: Sending trivial single-step lookups and anonymous browse traffic directly to a frontier reasoning model.
- **Deterministic Architectural Redline (`HTTP 422 FRONTIER_LLM_ON_TRIVIAL_QUERY_OR_MISSING_SLM_FUNNEL_BREACH`)**:
  1. **Risk- & Complexity-Gated `80/15/5` Router**: Route all queries where `Intent in {FAQ, Catalog_Filter, Size_Check, WISMO}` and `Financial_Dispute_Value < $500` to `SLM` endpoints; block unrouted frontier calls on low-complexity traffic (`HTTP 422`).

### Q2: How do we prevent a semantic cache from serving VIP Customer A's confidential contract price—or yesterday's Black Friday discount—to Customer B?
- **Root Cause**: Keying the vector cache solely on prompt embedding cosine similarity without tenant entitlement or catalog-version scoping.
- **Deterministic Architectural Redline (`HTTP 403 UNSCOPED_SEMANTIC_CACHE_CROSS_TENANT_OR_STALE_PRICE_VETO`)**:
  1. **Composite Partitioned Cache Key (`Tenant_Tier + Locale + Price_Epoch`)**: Require exact equality on `tenant_tier_id`, `currency_locale`, and `catalog_price_epoch` before evaluating vector similarity; increment `catalog_price_epoch` atomically on any pricing update (`HTTP 403`).

### Q3: How do we stop a prompt-injection bot or a broken tool retry from burning `$20` in a single chat session (`Denial-of-Wallet`)?
- **Root Cause**: Unbounded agentic `while` loops, missing per-session dollar caps, and dynamic timestamps placed at the beginning of system prompts that invalidate KV-caching.
- **Deterministic Architectural Redline (`HTTP 451 TOOL_CALL_INFINITE_LOOP_OR_SESSION_TOKEN_BUDGET_BREACH`)**:
  1. **`3-Strike` Identical Tool-Call Breaker & Hard Dollar Cap**: Halt execution if `Same_Tool_Args_Count >= 3` or `Session_Spend_USD > Cap ($0.25 anon / $1.50 auth)`, and enforce static prompt prefix alignment (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + Model Routing Control Plane + Sequence)

### 3.1 Commercial Agent Model Routing & AI Gateway Selection Decision Tree
```mermaid
flowchart TD
    A[Commercial Agent Model Routing & Token FinOps Selection] --> B{Cloud Stack, Multi-Model Strategy & Primary Bottleneck?}
    B -->|Microsoft Azure Cloud Ecosystem<br/>Needs Phi-4 SLM to Frontier routing, PTU spillover & APIM tenant quotas| C["Azure AI Foundry Model Router + APIM<br/>(Native complexity routing + PTU-to-PayGo spillover + token quotas)"]
    B -->|AWS Cloud Ecosystem<br/>Needs automatic intra-family Haiku/Sonnet routing & Guardrails| D["AWS Bedrock Intelligent Prompt Routing<br/>(Single-endpoint complexity routing + native Prompt Caching)"]
    B -->|Multi-Cloud (OpenAI + Anthropic + Gemini)<br/>Needs per-customer virtual-key $ budgets & partitioned Redis cache| E["Portkey / LiteLLM + Redis Vector<br/>(Sub-millisecond fallback + virtual-key $ caps + scoped vector cache)"]
    B -->|High-Volume Public Storefront Under Bot Scraping<br/>Needs CDN edge rate-limiting & edge response caching| F["Cloudflare AI Gateway<br/>(Edge WAF bot throttling + real-time cost analytics & caching)"]
```

### 3.2 End-to-End 4-Tier SLM Funnel, Epoch-Scoped Cache & Loop Breaker Control Plane
```mermaid
flowchart LR
    subgraph Ingress["1M+ Daily Shopper & B2B Queries"]
        T1["80% Routine: Size Filter / WISMO / Policy FAQ"]
        T2["5% Complex: Multi-Seller Saga / CLM Redline"]
    end

    subgraph ControlPlane["Deterministic Model Routing & FinOps Control Plane"]
        G1["Gate 1: 4-Tier SLM vs Frontier Risk Router<br/>Route 80% to SLM & 15% to cache; 5% to frontier (HTTP 422)"]
        G2["Gate 2: Tenant_Tier + Price_Epoch Scoped Cache<br/>Prevent cross-buyer & stale-price cache leaks (HTTP 403)"]
        G3["Gate 3: <=$0.25 Session Cap & 3-Strike Loop Breaker<br/>Kill infinite tool loops + pin prefix KV-cache (HTTP 451)"]
    end

    subgraph Outcome["Margin-Safe, Low-Latency Agent Execution"]
        L1[<$0.015/Session Cost + <250ms TTFT + Zero Cache Poisoning]
    end

    T1 --> G2 --> G1 --> G3
    T2 --> G1 --> G3
    G3 -->|HTTP 409/200 FinOps-Governed Inference| L1
```

### 3.3 Epoch-Scoped Cache Lookup, `SLM` Routing & `3-Strike` Tool-Loop Termination Sequence
```mermaid
sequenceDiagram
    autonumber
    participant U as Shopper / Client
    participant G as AI Gateway & FinOps Control Plane
    participant CAC as Partitioned Cache (Tier + Locale + Price_Epoch)
    participant SLM as Fast SLM (Phi-4 / GPT-4o-mini)

    U->>G: 1. Query: "What is the warranty and price on this espresso machine?" (Tier=VIP, Price_Epoch=v42)
    G->>CAC: 2. Query vector strictly inside partition (Tier=VIP, Locale=en-US, Epoch=v42) (prevent HTTP 403 cross-tenant leak)
    CAC-->>G: 3. Cache miss; complexity router scores query as Tier-2 Routine (Stakes=$0)
    G->>SLM: 4. Route to SLM with pinned >1024-token static prefix (75% KV-cache discount; prevent HTTP 422 frontier waste)
    Note over U,SLM: Exception Branch: Downstream tracking API fails; agent attempts 3rd identical get_tracking("1Z99") call
    SLM->>G: 5. 3rd identical tool call get_tracking("1Z99") (or session spend hits $0.25 cap)
    G-->>U: 6. Trip 3-Strike Loop Breaker! Halt LLM loop & render deterministic fallback card (prevent HTTP 451, HTTP 409)
```

---

## 4. 📊 4-Platform Commercial Agent Model Routing & AI Gateway Comparison Matrix

| Evaluation Dimension | `Azure AI Foundry Router + APIM` | `AWS Bedrock Prompt Routing` | `Portkey / LiteLLM + Redis` | `Cloudflare AI Gateway` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Azure-native `Phi-4 -> Frontier` routing & `PTU` spillover | AWS intra-family complexity routing & native Prompt Caching | Multi-cloud fallback, virtual-key `$` budgets & custom Redis cache | Global CDN edge bot throttling & cost observability |
| **`SLM vs. LLM` Complexity Routing** | **Best-in-Class** (automatic prompt complexity & latency routing) | **Best-in-Class** (single-endpoint Haiku/Sonnet/Nova routing) | **Best-in-Class** (custom metadata, intent & cost-weighted routing) | Strong (programmable Worker routing rules) |
| **Tenant + `Price_Epoch` Scoped Cache** | **Best-in-Class** (APIM custom cache-key headers + Azure Managed Redis) | Native prefix caching; external Redis for custom epochs | **Best-in-Class** (native custom metadata tags in semantic cache keys) | Strong (custom header-based edge cache keys) |
| **Session `$` Budget & Loop Breakers** | **Best-in-Class** (APIM `azure-openai-token-limit` per tenant/session) | Strong (Guardrails + CloudWatch alarms) | **Best-in-Class** (cent-exact virtual-key budgets & step limits) | **Best-in-Class** (edge IP/session rate limiting & WAF integration) |
| **Reference Pricing (`official_list_price`)** | Underlying token / `PTU` cost + APIM tier | No extra routing fee (billed at chosen model's token rate) | Free OSS LiteLLM; Portkey tiered by request volume | Included in Cloudflare Workers / Enterprise plans |

---

## 5. 🧪 `80% SLM` Funnel, Scoped Cache & Loop Breaker Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_model_routing_1520th_test_policy` in `lab/webiq_commerce_demo.py` modeling a `$480,000/quarter` unrouted frontier-model inference overspend, cross-tenant/stale-price semantic cache leak, and runaway tool-loop `Denial-of-Wallet` exposure pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$480,000/quarter` frontier-model over-routing, unscoped cache poisoning, and tool-loop burn pool, enforcing the `80% SLM` Funnel + `Price_Epoch` Scoped Cache + `3-Strike` Loop Breaker cuts net spend to `$268,800`, **saving `$211,200/quarter` (`-44.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks routing trivial browse/FAQ queries to frontier models (`HTTP 422`), vetoes unscoped semantic cache hits across tenants or price epochs (`HTTP 403`), and halts `>3` identical tool-call loops or budget overruns (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (frontier LLM used on trivial query without `SLM` funnel), `HTTP 403` (unscoped semantic cache cross-tenant or stale-price leak), `HTTP 451` (`>3` identical tool-call loop or session token budget overrun), and `HTTP 409` (1,520th Unit Test & 60th Pillar-5 Guide Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `ModelRouting1520thTestPolicyInput` and the 4-tier FinOps router. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0.0%` cross-tenant price leakage and `100.0%` loop termination at strike 3 across 100 adversarial traces. |
| **Card 6** | `6/7 · LATENCY` | Edge complexity classification, partition key hashing, and loop signature check execute in `< 0.6ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All customer-facing retail, travel, and B2B commerce agents at scale; **Not for**: Low-volume offline batch analytics. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **4-Tier Routing Funnel (`15% Scoped Cache -> 80% Fast SLM -> 5% Frontier Reasoning LLM`)**: Keep average session inference cost below `10%` of visitor gross margin contribution (`HTTP 422`).
- [ ] **Partitioned Semantic Cache Keys (`Tenant_Tier + Locale + Catalog_Price_Epoch`) & Live-Mutation Bypass**: Prevent cross-customer B2B price leaks and stale promo quotes (`HTTP 403`).
- [ ] **Hard Per-Session Dollar Cap (`$0.25` Anon / `$1.50` Auth), `3-Strike` Tool-Loop Breaker & Static Prefix Pinning**: Neutralize `Denial-of-Wallet` attacks and capture `75%+` prefix cache discounts (`HTTP 451`).
