# Commercial Agent Model Routing (`SLM vs. Frontier LLM`), `Price-Epoch` Partitioned Semantic Caching & Token FinOps Circuit-Breaker Agent Selection Guide: `Azure AI Foundry Model Router` vs. `AWS Bedrock Intelligent Prompt Routing` vs. `Portkey / LiteLLM + Redis` vs. `Cloudflare AI Gateway`

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing multi-tier model routers (`SLM vs. Frontier LLM`), tenant- and `Price-Epoch`-partitioned vector semantic caches, and deterministic `3-Strike` tool-retry FinOps circuit breakers for high-concurrency retail, OTA travel, and B2B commerce agents
> - **Core Scenario**: A retail storefront routes `100%` of its 2 million daily shopper chat turns (where `80%` are simple `"Where is my order?"` or `"Does this run true to size?"` queries) to a `$15 / 1M-token` frontier reasoning LLM—spending `$1.85` in inference tokens per converted order and wiping out half the net margin on `$25` everyday items; to cut costs, engineering enables a naive **Global Vector Semantic Cache**, which accidentally serves a Fortune-500 buyer's confidential **`40%-off` B2B contract price** to an anonymous retail shopper who asked a semantically identical question (or continues serving yesterday's expired `50%-off` flash-sale price after the promo ended); and when a downstream ERP inventory API returns `HTTP 400`, an autonomous agent enters a 65-turn self-reflection retry loop that burns `1.8M tokens ($42.00)` in a single user session
> - **Round Badge**: **Round 564 · Guide #683 · SVG #1,007 · Sandbox #457 · Test #1,561 · Pillar 5 #64**
> - **Bilingual Edition**: [**English (Current)**](commercial-agent-model-routing-slm-price-epoch-cache-r564-faq.en.md) | [**中文版 (`commercial-agent-model-routing-slm-price-epoch-cache-r564-faq.md`)**](commercial-agent-model-routing-slm-price-epoch-cache-r564-faq.md)

![Commercial Agent Model Routing (SLM vs. LLM), Price-Epoch Cache & FinOps Architecture](../assets/svg/1007-commercial-agent-model-routing-slm-cache-r564-2026-12-07.svg)

---

## 1. 📌 Executive Summary

In transactional commerce, AI inference unit economics must obey a strict FinOps invariant: **Inference Cost per Converted Order must remain `< 3%` of net basket contribution margin**. Solution Architects must enforce three deterministic model-routing and caching guardrails:
1. **4-Tier Complexity & Financial-Risk Routing Funnel (`15% Partitioned Cache -> 80% Fast SLM -> 5% Frontier Reasoning LLM`)**: Never route 100% of commerce traffic to a frontier reasoning model! Deploy a `<8ms` ingress intent-and-risk classifier: (a) serve **`15%` of repetitive policy/sizing FAQs** in `<15ms` from a partitioned semantic cache at `$0` token cost; (b) route **`80%` of routine catalog lookups, attribute comparisons, order tracking, and single-tool extractions** to high-throughput Small Language Models (`Phi-4 / GPT-4o-mini / Claude Haiku / Amazon Nova Micro` at `$0.10–$0.30 / 1M tokens`); and (c) escalate only the **`5%` of complex multi-constraint bundle planning, B2B `CLM` contract redlining, compensating `Sagas`, or high-stakes (`>$500`) mandate verifications** to frontier reasoning models—cutting inference spend per order by `74%` (blocking un-tiered 100% frontier routing with `HTTP 422`);
2. **Partitioned Semantic Cache Keys Bound to `(Tenant_Price_Tier + Locale_Currency + Catalog_Price_Epoch_ID)`**: Never use a flat, unpartitioned vector cache in commerce! The exact same prompt (*"What is the price of SKU-900?"*) has different answers across B2B contract tiers, currencies, and promotional windows. Prefix every vector similarity lookup (`Cosine >= 0.94`) with a mandatory deterministic partition key: **`Cache_Partition_Key = SHA256(Tenant_Price_Tier_ID + Locale_Currency + Catalog_Price_Epoch_ID)`**—guaranteeing that confidential B2B VIP pricing never leaks to public shoppers and that incrementing `Catalog_Price_Epoch_ID` at the end of a flash sale invalidates stale promo answers in `<1ms` (blocking unpartitioned cache hits with `HTTP 403`);
3. **Hard Per-Session Dollar Budgets (`<=$0.25` Anonymous / `<=$1.50` Authenticated) + `3-Strike` MCP Tool-Loop Circuit Breaker**: Protect Provisioned Throughput Units (`PTUs`) and pay-as-you-go budgets from scraper bots and runaway agent loops by: (a) enforcing a real-time per-session token cost accumulator capped at **`$0.25` for unauthenticated storefront visitors** and **`$1.50` for authenticated buyers**; and (b) tripping a deterministic **`3-Strike Tool-Loop Circuit Breaker`** whenever the same `MCP` tool returns `3` consecutive errors (`HTTP 4xx/5xx` or schema validation failures), immediately halting LLM retries and falling back to a deterministic UI form or human handoff (blocking runaway loops with `HTTP 451`).

**Architect's 4-Platform Commercial Agent Model Router & AI Gateway Selection Summary**:
- **Enterprises standardized on Azure routing between `Phi-4 SLM` & frontier models with `PTU-to-PAYG` spillover & `APIM` token quotas**: Choose **`Azure AI Foundry Model Router + Azure API Management (APIM)`**;
- **AWS-native retail & commerce workloads routing `<10ms` between `Amazon Nova / Claude Haiku` & `Claude Sonnet`**: Choose **`AWS Bedrock Intelligent Prompt Routing`**;
- **Multi-cloud AI stacks (`OpenAI + Anthropic + Azure + Vertex`) requiring per-user virtual-key dollar caps & metadata-partitioned Redis vector caching**: Choose **`Portkey` or `LiteLLM + Redis Vector Cache`**;
- **Public consumer storefronts needing global 300+ PoP edge bot scrubbing, rate limiting & edge caching**: Choose **`Cloudflare AI Gateway`**.

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: Why did our new AI shopping assistant generate `$40,000` in incremental gross margin last month while racking up a `$68,000` LLM API bill?
- **Root Cause**: Sending `80%` of low-complexity sizing, FAQ, and order-status queries to a `$15/1M-token` frontier model instead of routing them through a partitioned cache and a `$0.15/1M-token` SLM (`Phi-4 / Mini / Haiku`).
- **Deterministic Architectural Redline (`HTTP 422 UNROUTED_100PCT_FRONTIER_LLM_ON_TRIVIAL_COMMERCE_QUERY_BREACH`)**:
  1. **`15 / 80 / 5` Complexity & Risk Routing Funnel**: Block un-tiered architectures that route trivial read-only commerce turns directly to frontier reasoning models (`HTTP 422`).

### Q2: How did an anonymous retail shopper trick our AI assistant into quoting a confidential 40%-off B2B contract price—and why did the bot keep quoting Black Friday prices two days after Cyber Monday ended?
- **Root Cause**: Keying the semantic vector cache purely on prompt embeddings without partitioning by `(Tenant_Price_Tier_ID + Catalog_Price_Epoch_ID)`.
- **Deterministic Architectural Redline (`HTTP 403 UNPARTITIONED_SEMANTIC_CACHE_CROSS_TENANT_OR_STALE_EPOCH_VETO`)**:
  1. **`(Tenant_Tier + Locale + Price_Epoch)` Cache Partition Lock**: Veto any semantic cache lookup or write that omits tenant entitlement tier, currency locale, or the current `Catalog_Price_Epoch_ID` (`HTTP 403`).

### Q3: How did a single 4-minute chat session cost `$42.00` in LLM tokens during a 5-minute ERP maintenance window?
- **Root Cause**: Lacking a hard per-session dollar ceiling (`$0.25 / $1.50`) and allowing the LLM orchestrator to retry a failing `MCP` tool 65 times in a row with growing context history.
- **Deterministic Architectural Redline (`HTTP 451 SESSION_TOKEN_BUDGET_BLOWOUT_OR_INFINITE_MCP_TOOL_RETRY_LOOP`)**:
  1. **Per-Session Dollar Cap & `3-Strike` Tool-Loop Breaker**: Terminate LLM inference immediately when session spend hits `$0.25` (anonymous) / `$1.50` (authenticated) or after `3` consecutive tool call failures (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + FinOps Router Plane + Sequence)

### 3.1 4-Platform Commercial Agent Model Router & AI Gateway Selection Decision Tree
```mermaid
flowchart TD
    A[Commercial Agent Model Routing & Token FinOps Selection] --> B{Cloud Infrastructure Standard & Traffic Governance Priority?}
    B -->|Microsoft Azure Enterprise AI Stack<br/>Requires Phi-4 SLM routing, PTU->PAYG spillover & APIM quotas| C["Azure AI Foundry Model Router + APIM<br/>(Native Complexity Router + APIM Token Quotas & Redis Cache)"]
    B -->|AWS-Native E-Commerce & Transactional Workloads<br/>Requires <10ms single-endpoint Nova/Claude prompt routing| D["AWS Bedrock Intelligent Prompt Routing<br/>(Native Prompt Complexity Classifier + Zero Gateway Overhead)"]
    B -->|Multi-Cloud LLM Failover (OpenAI + Anthropic + Azure + GCP)<br/>Requires per-customer dollar caps & metadata-partitioned cache| E["Portkey / LiteLLM + Redis Vector Cache<br/>(Multi-Provider Gateway + Virtual-Key Dollar Caps & Scoped Cache)"]
    B -->|Public High-Traffic Consumer Storefront Facing Scraper Bots<br/>Requires 300+ PoP edge WAF bot blocking & edge rate limiting| F["Cloudflare AI Gateway<br/>(Global Edge Bot Scrubbing + Edge Caching & Rate Limiting)"]
```

### 3.2 End-to-End `15/80/5` Funnel, `Price-Epoch` Cache & `3-Strike` FinOps Control Plane
```mermaid
flowchart LR
    subgraph TrafficIn["High-Volume Storefront Queries, VIP Quotes & Tool Errors"]
        A1["Volume Skew: 80% Routine Sizing/Tracking Queries"]
        A2["Cache Risk: B2B VIP vs. Public Shopper + Post-Promo Price Flip"]
        A3["Loop Risk: ERP HTTP 400 Triggers 65-Turn Retry Storm"]
    end

    subgraph ControlPlane["Deterministic Model Router, Scoped Cache & FinOps Plane"]
        G1["Gate 1: 15% Cache -> 80% Fast SLM -> 5% Frontier LLM Gate<br/>Deflect routine turns to SLM (-74% token cost, HTTP 422)"]
        G2["Gate 2: (Tenant_Tier + Locale + Price_Epoch) Cache Gate<br/>Prevent cross-tier leaks & stale promo prices (HTTP 403)"]
        G3["Gate 3: $0.25/$1.50 Session Cap & 3-Strike Loop Gate<br/>Halt runaway sessions & 3x tool failures (HTTP 451)"]
    end

    subgraph FinOpsYield["Margin-Accretive Commerce AI (<$0.04/Order, -44% Spend)"]
        Y1[0 Unprofitable Token Bleed + 0 B2B Price Leaks + 0 Retry Storms]
    end

    A1 --> G1
    A2 --> G2
    A3 --> G3
    G1 & G2 & G3 -->|HTTP 409/200 Sub-Second, Margin-Safe Agent Response| Y1
```

### 3.3 Partitioned Cache Check, `SLM vs. LLM` Routing & `3-Strike` Tool Breaker Sequence
```mermaid
sequenceDiagram
    autonumber
    participant USR as Shopper Session (Tier: VIP_Gold, Spend_So_Far: $0.08)
    participant GW as AI FinOps Router & Gateway (Foundry / Portkey)
    participant CACHE as Partitioned Vector Cache (Redis: Tier + Price_Epoch)
    participant MDL as Model Pool (Phi-4 SLM vs. Frontier LLM)

    USR->>GW: 1. Send query (verify session spend $0.08 < $1.50 authenticated cap; anti-HTTP 451)
    GW->>CACHE: 2. Lookup key = (Tier=VIP_Gold, Locale=en_US, Epoch=v20261207) × Vector (anti-HTTP 403 cross-tenant leak)
    CACHE-->>GW: 3. Cache miss -> classify prompt complexity = 0.22 (routine sizing/inventory check)
    GW->>MDL: 4. Route to 80% Fast SLM tier ($0.12/1M tokens; block un-routed $15 frontier call HTTP 422)
    Note over GW,MDL: If downstream MCP tool fails 3 consecutive times (3-Strike Breaker)
    GW-->>USR: 5. Trip circuit breaker & return deterministic response (HTTP 409)
```

---

## 4. 📊 4-Platform Commercial Agent Model Router & AI Gateway Comparison Matrix

| Evaluation Dimension | `Azure AI Foundry Router + APIM` | `AWS Bedrock Prompt Routing` | `Portkey / LiteLLM + Redis` | `Cloudflare AI Gateway` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Commercial Sweet Spot** | Azure `Phi-4` to frontier routing & `PTU-to-PAYG` governance | AWS-native `<10ms` single-family model routing | Multi-cloud failover, virtual-key dollar caps & custom cache | Edge WAF bot protection & rate-limiting for public chat |
| **`SLM -> Frontier LLM` Complexity Routing** | **Best-in-Class** (native Foundry prompt complexity router) | **Best-in-Class** (native single-endpoint routing across Nova/Claude tiers) | Programmable rule, latency, cost & classifier routing | Edge Worker rule-based routing & fallback |
| **Metadata-Partitioned Semantic Cache** | **Very Strong** (native `APIM` + Azure Managed Redis vector policies) | Requires custom OpenSearch / ElastiCache partition prefixing | **Best-in-Class** (native custom metadata header cache partitioning) | Global edge caching with custom cache-key headers |
| **Session Dollar Caps & `PTU` Spillover** | **Best-in-Class** (`APIM` token rate limits + automatic `PTU -> PAYG` overflow) | Bedrock Guardrails & throughput quotas | **Best-in-Class** (hard USD budget limits per virtual key / session) | **Best-in-Class Edge Shield** (blocks scraper bots before hitting cloud) |
| **Official Reference Pricing (`official_list_price`)** | `$0` router fee; underlying model tokens + `APIM` tier | `$0` router fee; underlying Bedrock model tokens | Free OSS self-hosted; enterprise SaaS by request volume | Bundled with Cloudflare Workers / Enterprise plans |

---

## 5. 🧪 `15/80/5` Funnel, `Price-Epoch` Cache & `3-Strike` Breaker Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_model_router_r564_policy` in `lab/webiq_commerce_demo.py` (modeling a `$500,000/quarter` exposure pool across un-routed `100%` frontier LLM token burn on trivial queries, unpartitioned semantic cache cross-tenant B2B price leaks / stale flash-sale quotes, and infinite `MCP` tool-retry loops; `provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$500,000` quarterly frontier-token waste, cross-tenant/stale cache leak, and tool-retry loop pool, enabling the `15/80/5` SLM funnel + `Price_Epoch` cache keys + `3-Strike` caps reduces net spend to `$280,000`, **saving `$220,000/quarter` (`-44.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks trivial queries routed to `$15/1M` frontier models (`HTTP 422`), vetoes semantic cache lookups missing `Tenant_Tier / Price_Epoch` keys (`HTTP 403`), and halts sessions breaching `$0.25/$1.50` caps or `3x` tool errors (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (un-routed 100% frontier LLM inference on routine FAQs), `HTTP 403` (unpartitioned semantic cache missing `Tenant_Price_Tier` or `Catalog_Price_Epoch_ID`), `HTTP 451` (session exceeding `$0.25/$1.50` dollar cap or `>3` consecutive `MCP` tool retries), and `HTTP 409` (Round 564 savings confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `ModelRouterR564PolicyInput` contract and `SLM / Epoch / 3-Strike` gate. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 midnight promo expirations, concurrent VIP/guest price queries, and downstream ERP 503 outages, cross-tenant price leaks and runaway loops remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | Complexity classification, partitioned cache-key hashing, and budget check execute in P95 `< 1.5ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All customer-facing retail, travel, and B2B commerce agents; **Not for**: Once-a-month offline batch reports. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Enforce a `15% Scoped Cache -> 80% Fast SLM -> 5% Frontier LLM` routing funnel with automatic `PTU-to-PAYG` spillover**: Keep inference cost `<$0.04` per converted order (preventing `HTTP 422`).
- [ ] **Partition all semantic cache keys by `(Tenant_Price_Tier_ID + Locale_Currency + Catalog_Price_Epoch_ID)`**: Eliminate cross-customer B2B price leaks and stale post-promo quotes (preventing `HTTP 403`).
- [ ] **Lock per-session dollar ceilings (`<=$0.25` anonymous / `<=$1.50` authenticated) and trip a `3-Strike` circuit breaker on repeated `MCP` tool errors**: Stop infinite retry loops and bot token drain (preventing `HTTP 451`).
