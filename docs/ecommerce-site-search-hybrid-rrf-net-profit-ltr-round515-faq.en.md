# 🏆 Omnichannel E-Commerce Hybrid Site Search (`BM25 × Vector RRF`), Core Size-Curve Availability (`>=50%`) & Return-Adjusted Net-Profit `LTR` Merchandising Agent Selection: `Constructor.io` vs. `Algolia NeuralSearch` vs. `Coveo` vs. `Azure AI Search + Vertex AI` Architecture Guide (🏆 Round 515 Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing low-latency hybrid e-commerce search engines (`BM25 + Dense Vector RRF`), size-curve-aware merchandising filters, and return-adjusted Net-Profit Learning-to-Rank (`LTR`) pipelines for retail, apparel, and B2B distributors
> - **Core Scenarios**: A shopper searching `"running shoes WITHOUT carbon plate under $140"` receiving `$260` carbon-plated marathon shoes in the top 3 slots because dense vector embeddings ignore logical negation and numeric ceilings; a bestselling jacket ranking `#1` on page 1 when `S / M / L / XL` are completely sold out and only 1 unit of `XXXL` remains (**driving an `84%` PDP bounce rate**); and a gross-GMV `LTR` model boosting a `$200` dress with a `58%` return rate that loses `$11` net profit per order after reverse logistics
> - **Milestone Badge**: **🏆 Round 515 Major Milestone (#634 · SVG #958 · Sandbox #408 · Test #1,512)**
> - **Language / 双语版本**: [**English (Current)**](ecommerce-site-search-hybrid-rrf-net-profit-ltr-round515-faq.en.md) | [**中文 (`ecommerce-site-search-hybrid-rrf-net-profit-ltr-round515-faq.md`)**](ecommerce-site-search-hybrid-rrf-net-profit-ltr-round515-faq.md)

![E-Commerce Hybrid Site Search, Core Size-Curve & Net-Profit LTR Architecture](../assets/svg/958-ecommerce-hybrid-site-search-ltr-round515-2026-12-05.svg)

---

## 1. 📌 Executive Summary

On-site search users represent `15%–25%` of retail traffic but generate **`45%–60%` of total e-commerce revenue**. Replacing lexical search with naive vector embeddings or optimizing `LTR` purely for gross `GMV` introduces three severe conversion and profitability leaks:
1. **Vector Negation Blindness, Budget Ceiling Drift & Exact `MPN/SKU` Misses**: Bi-encoder vector embeddings have high cosine similarity between `"shoes with carbon plate"` and `"shoes without carbon plate"`, and cannot enforce `< $140` numeric constraints. Queries must first pass a `<8ms` **Structured AST Parser** that compiles negations (`MUST_NOT`) and price bounds (`RANGE`) into hard pre-filters before `HNSW` vector retrieval, while pinning exact `SKU / MPN / GTIN` token matches to `BM25` rank #1 (`HTTP 422`);
2. **Broken Size-Curve Hero-Slot Bounce (`Core_Size_Curve_Ratio < 50%`)**: In apparel and footwear, parent-SKU `Total_ATP > 0` is deceptive when only extreme sizes (`XXS / XXXL`) remain. Top-10 Page-1 hero slots must enforce a pre-ranking **Core Size-Curve Availability Gate (`>= 50%` of core sizes `S/M/L/XL` in stock)** or match the logged-in shopper's saved size (`HTTP 403`);
3. **Gross-GMV Ranking Boosting High-Return Money Losers**: Optimizing `LTR` on `P(Click) * P(Buy) * Price` systematically promotes high-ticket "bracketing magnets" with `50%+` return rates. Reranking must optimize **Return-Adjusted Expected Net Contribution Profit (`P(Buy) * [Unit_Gross_Margin - P(Return|SKU) * Reverse_Logistics_Cost]`)** (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Retail & Apparel Clickstream `LTR` Optimizing Profit & Native Size-Curve Burying**: Choose **`Constructor.io`**;
- **Global `<15ms` Instant-as-You-Type Search & Single-Index Lexical + Vector Fusion**: Choose **`Algolia NeuralSearch`**;
- **Complex B2B Industrial Catalogs (`MPN`), Customer-Specific Contract Price Lists & Margin Ranking**: Choose **`Coveo Commerce AI`**;
- **Custom Composable `BM25 + HNSW Vector RRF` & Bespoke Return-Adjusted `LTR` Pipelines**: Choose **`Azure AI Search + Vertex AI Search for Commerce`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: Why does our vector search return `$260` carbon-plated shoes when a shopper explicitly searches `"running shoes WITHOUT carbon plate under $140"`?
- **Root Cause**: Relying on unconstrained dense vector cosine similarity without pre-filtering negations, numeric ranges, or exact `MPN` tokens.
- **Deterministic Architectural Redline (`HTTP 422 VECTOR_NEGATION_INVERSION_OR_EXACT_MPN_DRIFT_BREACH`)**:
  1. **Pre-ANN Structured `AST` Compiler**: Extract negation operators (`without / no / non- / free`) and price ceilings (`under $X`) into mandatory inverted-index `MUST_NOT` and `<= X` filters prior to vector scoring;
  2. **Exact `SKU / MPN / GTIN` Lexical Pinning**: Route alphanumeric part-number queries directly to exact `BM25` lexical match with weight `1.0` (`HTTP 422`).

### Q2: Why did conversion drop `32%` when our top-selling winter jacket still had 40 units in the warehouse?
- **Root Cause**: All 40 remaining units were size `XXXL`, while `S`, `M`, `L`, and `XL` were out of stock.
- **Deterministic Architectural Redline (`HTTP 403 BROKEN_CORE_SIZE_CURVE_HERO_SLOT_RANKING_VETO`)**:
  1. **Real-Time Core Size-Curve Bitmask (`Core_Size_Ratio >= 0.50`)**: Compute the percentage of high-velocity core sizes currently in stock per parent SPU; automatically bury any SPU with `Core_Size_Ratio < 50%` out of Page-1 hero slots unless the user filters specifically for the remaining size (`HTTP 403`).

### Q3: How can a new search ranking model increase gross checkout `GMV` by `+8%` while reducing net operating profit by `$150,000`?
- **Root Cause**: Promoting high-price, poorly fitting SKUs with `55%+` return rates whose reverse-shipping and refurbishment costs exceed gross margin.
- **Deterministic Architectural Redline (`HTTP 451 HIGH_RETURN_RATE_NEGATIVE_NET_PROFIT_LTR_BOOST_BREACH`)**:
  1. **Return-Adjusted Net Contribution Profit `LTR` Objective**: Rank candidates by `Expected_Net_Profit = P(Buy) * (Unit_Margin - Historical_30d_RMA_Rate * Unit_Return_Cost)` and block boosting any SKU with negative expected net contribution (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + Hybrid Search Control Plane + Sequence)

### 3.1 E-Commerce Hybrid Site Search & Merchandising Platform Selection Decision Tree
```mermaid
flowchart TD
    A[E-Commerce Hybrid Site Search & LTR Selection] --> B{Catalog Type, Latency Target & Primary KPI?}
    B -->|Omnichannel Retail, Apparel & Grocery<br/>Needs profit-weighted clickstream LTR & native size-curve burying| C["Constructor.io<br/>(Retail-native clickstream LTR + automatic broken-size demotion)"]
    B -->|High-Speed Global D2C & Mobile Apps<br/>Needs <15ms instant-as-you-type lexical + vector fusion| D["Algolia NeuralSearch<br/>(Sub-15ms edge search network + unified lexical/vector index)"]
    B -->|Enterprise B2B Distributors & Complex Catalogs<br/>Needs exact MPN matching, contract price lists & margin boost| E["Coveo Commerce AI<br/>(10M+ SKU entitlement filtering + margin-aware B2B ranking)"]
    B -->|Custom Cloud-Native Hybrid RAG & Bespoke LTR<br/>Needs custom BM25+HNSW RRF & proprietary RMA features| F["Azure AI Search + Vertex AI Search<br/>(Native BM25×Vector RRF + custom return-adjusted LTR reranker)"]
```

### 3.2 End-to-End `AST` Negation Filter, Core Size-Curve Gate & Net-Profit `LTR` Control Plane
```mermaid
flowchart LR
    subgraph Queries["Shopper Search Queries"]
        Q1["Query: 'Running shoes WITHOUT carbon plate under $140'"]
        Q2["Query: 'Men's Down Parka' (Broad Head Term)"]
    end

    subgraph ControlPlane["Deterministic Hybrid Search & Net-Profit LTR Control Plane"]
        G1["Gate 1: AST Negation/Price Filter & Exact MPN Pin<br/>Enforce carbon_plate=false & <=$140 + pin SKU (HTTP 422)"]
        G2["Gate 2: Core Size-Curve >=50% & ZIP ATP Gate<br/>Bury broken-size SKUs out of Page-1 hero slots (HTTP 403)"]
        G3["Gate 3: Return-Adjusted Net-Profit LTR Reranker<br/>Demote high-RMA negative-profit SKUs (HTTP 451)"]
    end

    subgraph Output["High-Converting, Margin-Positive SERP"]
        L1[Zero Negation Errors + Zero OOS-Size Bounce + Max Net Profit]
    end

    Q1 --> G1 --> G2 --> G3
    Q2 --> G2 --> G3
    G3 -->|HTTP 409/200 Profit-Optimal SERP| L1
```

### 3.3 `AST` Negation Pre-Filtering, Broken-Size Burying & Net-Profit `LTR` Sequence
```mermaid
sequenceDiagram
    autonumber
    participant U as Shopper (Saved Size: M)
    participant G as Search & LTR Control Plane
    participant IDX as Hybrid Index (BM25 + HNSW Vector RRF)
    participant LTR as Net-Profit LTR Reranker (Constructor / Azure)

    U->>G: 1. Search: "running shoes WITHOUT carbon plate under $140"
    G->>IDX: 2. Compile AST hard filter: MUST_NOT(carbon_plate=true) AND price <= 140 (block $260 carbon shoes, prevent HTTP 422)
    IDX->>G: 3. Retrieve Top-100 candidate SPUs via BM25 × Vector RRF
    G->>LTR: 4. Check Size-Curve Bitmask: demote SPUs where S/M/L/XL availability < 50% out of Page 1 (prevent HTTP 403 bounce)
    LTR->>G: 5. Rerank by P(Buy)*(Margin - P(RMA)*$12); suppress 58%-RMA negative-profit SKU (prevent HTTP 451, HTTP 409)
```

---

## 4. 📊 4-Platform E-Commerce Hybrid Site Search & `LTR` Comparison Matrix

| Evaluation Dimension | `Constructor.io` | `Algolia NeuralSearch` | `Coveo Commerce AI` | `Azure AI Search + Vertex AI` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Retail/apparel profit-weighted clickstream `LTR` & size burying | `<15ms` global instant search & single-index lexical+vector | B2B industrial `MPN` search, contract entitlements & margin rank | Custom composable `BM25 + HNSW RRF` & bespoke `LTR` pipelines |
| **Negation `AST` & Exact `MPN` Pinning** | **Best-in-Class** (retail query understanding & auto-faceting) | **Best-in-Class** (ultra-fast prefix/exact lexical rules + vector) | **Best-in-Class** (built for complex B2B technical part numbers) | **Best-in-Class** (SLM query parser + `BM25 × HNSW RRF`) |
| **Core Size-Curve (`>=50%`) Protection** | **Best-in-Class** (native variant availability & size-curve burying) | Strong (via custom replica ranking attributes) | Strong (real-time warehouse & entitlement stock gates) | Custom bitmask filter on variant inventory fields |
| **Return-Adjusted Net-Profit `LTR`** | **Best-in-Class** (optimizes directly for margin & kept revenue) | Supports margin tiers via Business Ranking weights | **Best-in-Class** (native profitability & inventory-clearance boost) | **Best-in-Class** (full control over custom `RMA` penalty features) |
| **Reference Pricing (`official_list_price`)** | Annual enterprise subscription by search volume | Usage-based per 1,000 requests & indexed records | Enterprise platform subscription by QPS | Search Unit (`SU`) hourly compute / per-1k queries |

---

## 5. 🧪 `AST` Filter, Core Size-Curve & Net-Profit `LTR` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_ecommerce_site_search_round515_policy` in `lab/webiq_commerce_demo.py` modeling a `$510,000/quarter` vector negation inversion, broken-size Page-1 bounce, and high-return negative-profit ranking bleed pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$510,000/quarter` negation misfire, broken-size PDP bounce, and high-return SKU ranking bleed pool, enforcing `AST` Pre-Filters + `>=50%` Core Size-Curve Locks + Net-Profit `LTR` cuts net loss to `$290,700`, **saving `$219,300/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks vector search from ignoring `"WITHOUT / under $X"` constraints (`HTTP 422`), vetoes ranking broken-size SKUs (`<50%` core sizes) in Page-1 hero slots (`HTTP 403`), and halts boosting negative-net-profit high-RMA items (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (vector negation inversion or exact `MPN` drift), `HTTP 403` (broken core size-curve `<50%` in Page-1 hero slots), `HTTP 451` (boosting high-return negative net-profit SKUs on gross GMV), and `HTTP 409` (Round 515 Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `EcommerceSiteSearchRound515PolicyInput` and the return-adjusted `LTR` scorer. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0.0%` negation constraint violations and `0.0%` broken-size Top-10 exposures across 100 search traces. |
| **Card 6** | `6/7 · LATENCY` | `AST` filter compilation, size-curve bitmask check, and `LTR` score adjustment execute in `< 0.8ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All multi-variant apparel, footwear, electronics, and B2B e-commerce catalogs; **Not for**: Single-SKU landing pages. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Pre-ANN Structured `AST` Negation/Price Filter & Exact `SKU / MPN / GTIN` `BM25` Pinning**: Prevent dense vector search from inverting `"without"` queries or missing exact part numbers (`HTTP 422`).
- [ ] **Page-1 Hero-Slot Core Size-Curve Gate (`Core_Sizes >= 50%` In Stock)**: Automatically bury broken-size SPUs so shoppers never click a `#1` result only to find `XXXL` left (`HTTP 403`).
- [ ] **Return-Adjusted Net Contribution Profit `LTR` Objective**: Deduct `P(Return|SKU) * Reverse_Logistics_Cost` from ranking scores so high-return items stop cannibalizing profitable SKUs (`HTTP 451`).
