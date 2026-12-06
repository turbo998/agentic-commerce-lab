# 🏆 E-Commerce Hybrid Site Search (`Lexical BM25 × Vector RRF`), Zero-Result Query Rewriting & Return-Adjusted Net-Margin `LTR` Agent Selection Guide: `Constructor.io / Bloomreach` vs. `Algolia NeuralSearch` vs. `Google Vertex AI Search for Commerce` vs. `Azure AI Search + OpenSearch` (🏆 995th Architecture SVG & 445th Interactive Sandbox Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing hybrid e-commerce site search (`Lexical BM25 + Dense Vector RRF`), deterministic `SQL/Filter AST` constraint compilers, broken-size-curve demotion gates, and return-adjusted net-profit Learning-to-Rank (`LTR`) pipelines for retail, apparel, and B2B MRO platforms
> - **Core Scenario**: A shopper searches for an exact MRO bearing part number `"SKF-6205-2RSH"`, `"dairy-free protein powder"`, or `"black cocktail dress under $100"`—a pure dense-vector search engine ignores the negation token and numeric ceiling, ranking whey-milk protein and `$280` gowns at Rank `#1`; a bestselling winter parka has sold out in `S, M, L, XL` (only `1` unit of `XXS` remains), yet historical-sales ranking keeps pinning it in the `#1` hero slot where `94%` of shoppers bounce; and a viral dress with a **`62%` sizing return rate** (losing `-$8.00` net profit per order after round-trip return shipping and steaming) gets boosted to the top of search results because the `LTR` model optimizes for gross `GMV` rather than **Return-Adjusted Net Profit**
> - **Milestone Badge**: **🏆 995th Architecture SVG & 445th Interactive Policy Sandbox Dual Major Milestone (Round 552 · #671 · Test #1,549 · Pillar 1 #61)**
> - **Bilingual Edition**: [**English (Current)**](ecommerce-hybrid-site-search-rrf-ltr-995th-svg-445th-sandbox-faq.en.md) | [**中文版 (`ecommerce-hybrid-site-search-rrf-ltr-995th-svg-445th-sandbox-faq.md`)**](ecommerce-hybrid-site-search-rrf-ltr-995th-svg-445th-sandbox-faq.md)

![E-Commerce Hybrid Site Search (BM25 × Vector RRF) & Net-Profit LTR Architecture](../assets/svg/995-ecommerce-hybrid-search-rrf-ltr-995th-svg-445th-sandbox-2026-12-07.svg)

---

## 1. 📌 Executive Summary

Site search drives **`40%–60%` of total e-commerce GMV**, with searchers converting at `3x+` the rate of casual browsers. Yet replacing lexical search with naive pure-vector retrieval—or training `LTR` rankers purely on clicks and gross `GMV`—causes **part-number misses, negation/price-cap violations, top-row pollution by broken-size (`XXS-only`) products, and aggressive promotion of high-return money-losing SKUs**. Solution Architects must enforce three deterministic hybrid-search and merchandising guardrails:
1. **Hybrid `Lexical BM25 × Dense Vector` Reciprocal Rank Fusion (`RRF, k=60`) + Pre-Retrieval `Hard Filter AST` Compilation**: Never rely on pure dense embeddings alone for product discovery! Combine **`Lexical BM25 / SPLADE`** (for exact `GTIN-14`, `MPN` part numbers, and brand tokens) with **`Dense Vector` retrieval** via **`Reciprocal Rank Fusion (RRF)`**; simultaneously run a `<8ms` query parser that compiles natural-language hard constraints (`"under $100"`, `"dairy-free"`, `"fragrance-free"`) into mandatory storage predicates **`WHERE effective_price <= 100.00 AND NOT CONTAINS(allergens, 'dairy')`** so vector cosine similarity can never override price ceilings or dietary/safety exclusions (blocking violations with `HTTP 422`);
2. **Top-12 Hero-Grid Core Size-Curve Availability Gate (`>= 50%`) + Logged-In Shopper Size-Affinity Pinning**: In apparel and footwear, SPU-level `total_inventory > 0` is a vanity metric! Inspect the real-time **SKU Variant Availability Bitmask** during ranking: demote any apparel/footwear SPU whose core size curve (`S / M / L / XL` or standard shoe sizes) has **`< 50%` in-stock availability** out of the Top-12 hero slots on general queries; and if the shopper has a known size profile (`User_Size == M`), filter out products out of stock in that exact variant (blocking broken-size hero pollution with `HTTP 403`);
3. **Return-Adjusted Net-Margin Learning-to-Rank (`LTR`) Objective + 3P Title Keyword-Stuffing Sanitization**: Replace gross-GMV `LTR` objectives with **Expected Retained Net Profit**: **`Score_LTR = pCTR * pCVR * [ Gross_Margin_USD - pReturn_SKU * (Gross_Margin_USD + Reverse_Logistics_and_Refurb_Cost_USD) ]`**—automatically demoting "return-trap" SKUs whose high return rates erase contribution margin; and strip 3P marketplace seller keyword-stuffing spam (e.g., stuffing 20 rival brand names into a phone-case title) at index time (blocking violations with `HTTP 451`).

**Architect's 4-Engine E-Commerce Hybrid Site Search & Discovery Selection Summary**:
- **Mid-to-large apparel, beauty & retail brands optimizing directly for net profit, size affinity & clickstream KPIs**: Choose **`Constructor.io` or `Bloomreach Discovery`**;
- **Global storefronts requiring `<15ms` instant-search, single-index keyword+vector `NeuralSearch` & visual merchandising rules**: Choose **`Algolia NeuralSearch`**;
- **Mega-catalog marketplaces & MRO distributors (`10M+ SKUs`) leveraging Google's shopping knowledge graph for long-tail queries**: Choose **`Google Cloud Vertex AI Search for Commerce`**;
- **Custom Agentic RAG shopping assistants & B2B catalogs requiring native `BM25 + Vector RRF` & `RLS` contract-price filtering**: Choose **`Azure AI Search` or `Amazon OpenSearch`**.

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: Why did switching to pure vector search cause queries for `"caffeine-free tea"` to return espresso beans, `"dress under $100"` to return `$280` gowns, and exact model `"WH-1000XM5"` to return older `"XM4"` headphones?
- **Root Cause**: Dense vector embeddings cluster antonyms (`caffeinated` vs. `caffeine-free`), ignore numeric inequalities (`<= $100`), and blur single-character alphanumeric SKU codes without `BM25` and hard `AST` filters.
- **Deterministic Architectural Redline (`HTTP 422 PURE_VECTOR_NEGATION_BLINDNESS_OR_PRICE_CEILING_FILTER_BREACH`)**:
  1. **`BM25 × Vector RRF` & Hard `SQL/Filter AST` Predicates**: Reject any search pipeline that fails to enforce hard AST predicates for price ceilings, negations, or exact part numbers (`HTTP 422`).

### Q2: Why did search conversion drop 22% after a flash sale even though our Top-8 search results showed our highest-selling jackets?
- **Root Cause**: All 8 jackets were sold out in core sizes (`S, M, L, XL`) with only `1` unit of `XXS` left, causing `94%` of shoppers to bounce immediately after clicking.
- **Deterministic Architectural Redline (`HTTP 403 BROKEN_SIZE_CURVE_HERO_SLOT_POLLUTION_VETO`)**:
  1. **Top-12 Core Size-Curve `>= 50%` Gate**: Veto any apparel/footwear SPU with `< 50%` core size-curve availability (or OOS in the logged-in buyer's size) from occupying Top-12 hero slots (`HTTP 403`).

### Q3: Why is our `#1` ranked search result generating `$150,000` in monthly GMV but losing `-$12,000` in net profit after returns?
- **Root Cause**: Training the `LTR` reranker on gross checkout clicks without penalizing for the SKU's `62%` return rate and `$14` reverse-logistics processing cost.
- **Deterministic Architectural Redline (`HTTP 451 NEGATIVE_NET_MARGIN_HIGH_RETURN_LTR_OR_KEYWORD_STUFFING_TRAP`)**:
  1. **Return-Adjusted Net-Margin `LTR` & Anti-Stuffing Filter**: Block negative net-profit SKUs (after expected return costs) and keyword-stuffed 3P titles from receiving positive `LTR` boosts (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + Hybrid Search Control Plane + Sequence)

### 3.1 4-Engine E-Commerce Hybrid Site Search Selection Decision Tree
```mermaid
flowchart TD
    A[E-Commerce Hybrid Site Search & Merchandising Selection] --> B{Catalog Scale, Vertical & Primary Optimization Goal?}
    B -->|Apparel, Beauty & Omnichannel Retail Optimizing Profit & LTV<br/>Requires clickstream LTR, size-affinity personalization & margin KPIs| C["Constructor.io / Bloomreach Discovery<br/>(Profit-Driven Clickstream LTR + Native Size-Curve Ranking)"]
    B -->|Global Storefronts Requiring <15ms Instant-Search & Facets<br/>Requires single-index keyword+vector NeuralSearch & visual rules| D["Algolia NeuralSearch<br/>(Sub-15ms Edge Hybrid Search + Merchandising Studio)"]
    B -->|Mega-Catalog Marketplaces & B2B MRO (10M+ Long-Tail SKUs)<br/>Requires Google shopping graph query expansion & zero-result recovery| E["Google Vertex AI Search for Commerce<br/>(Massive Knowledge Graph Expansion + Revenue LTR)"]
    B -->|Custom Agentic Shopping Assistants & B2B RLS Entitlements<br/>Requires native BM25×Vector RRF, semantic ranker & tenant filters| F["Azure AI Search + OpenSearch<br/>(Programmable BM25+Vector RRF + Custom Cross-Encoder)"]
```

### 3.2 End-to-End `BM25 × Vector RRF`, `>=50%` Size-Curve Gate & Return-Adjusted `LTR` Control Plane
```mermaid
flowchart LR
    subgraph SearchQuery["Shopper Natural-Language / SKU Query & Catalog Noise"]
        Q1["Query: 'Dairy-free protein under $50' or 'SKF-6205'"]
        Q2["Inventory State: #1 Bestseller Jacket Has Only 1 XXS Left"]
        Q3["Margin State: Viral Dress Has 62% Return Rate (-$8 Net/Sale)"]
    end

    subgraph ControlPlane["Deterministic Hybrid Search, Size-Curve & Net-Profit LTR Plane"]
        G1["Gate 1: BM25 × Vector RRF & Hard AST Filter Gate<br/>Enforce price <=$50 + NOT dairy + exact MPN (HTTP 422)"]
        G2["Gate 2: Core Size-Curve (>=50%) & Buyer Size Gate<br/>Demote XXS-only broken sizes out of Top-12 (HTTP 403)"]
        G3["Gate 3: Return-Adjusted Net-Margin LTR & Anti-Spam Gate<br/>Penalize high-return SKUs + strip title stuffing (HTTP 451)"]
    end

    subgraph SearchYield["High-Converting, Net-Profit-Positive Search Grid (+28% Net GMV)"]
        Y1[0 Negation/Price Breaches + 0 Broken-Size Bounces + -43% Loss]
    end

    Q1 --> G1
    Q2 --> G2
    Q3 --> G3
    G1 & G2 & G3 -->|HTTP 409/200 High-Margin In-Size Search Results| Y1
```

### 3.3 `<8ms` AST Compilation, `RRF` Retrieval, Variant Size Bitmask & Net-Profit `LTR` Sequence
```mermaid
sequenceDiagram
    autonumber
    participant USR as Shopper Search (User_Size: M, Query: "Waterproof Hiking Boots <=$150")
    participant G as Hybrid Search & Net-Profit LTR Control Plane
    participant IDX as Hybrid Index (BM25 + HNSW Vector + Variant Bitmask)
    participant LTR as Return-Adjusted Net-Margin Reranker

    USR->>G: 1. Submit search query
    G->>G: 2. Compile <8ms hard filter AST: category='hiking_boots' AND waterproof=true AND price<=150 (anti-HTTP 422)
    G->>IDX: 3. Execute AST-filtered BM25 × Vector RRF (k=60) to retrieve Top-200 candidates
    IDX->>G: 4. Check variant bitmask: demote SKUs with Size-M OOS or <50% core size curve out of Top-12 (anti-HTTP 403)
    G->>LTR: 5. Rerank by pCVR * (Margin - pReturn * RMA_Cost) & strip title spam (anti-HTTP 451; return HTTP 409)
```

---

## 4. 📊 4-Engine E-Commerce Hybrid Site Search Comparison Matrix

| Evaluation Dimension | `Constructor.io / Bloomreach` | `Algolia NeuralSearch` | `Vertex AI Search for Commerce` | `Azure AI Search + OpenSearch` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Commercial Sweet Spot** | Apparel/retail net-margin & size-personalized ranking | `<15ms` global instant-search & visual merchandising | `10M+ SKU` long-tail query understanding | Custom Agentic RAG & B2B `RLS` contract catalogs |
| **Hybrid `BM25 × Vector` & Hard Filters** | **Very Strong** (retail-tuned attribute extraction & hybrid recall) | **Best-in-Class** (single-index lexical + hashed vector with fast facets) | **Very Strong** (Google-grade query expansion & facet filters) | **Best-in-Class** (native `RRF` + expressive OData/SQL security filters) |
| **Size-Curve Gate & Variant Awareness** | **Best-in-Class** (native shopper size-affinity & variant availability ranking) | Supported via custom numeric ranking attributes | Supports variant rollup & inventory status weighting | Fully programmable via scoring profiles & custom rerankers |
| **Return-Adjusted Net-Margin `LTR`** | **Best-in-Class** (native profit/margin optimization objectives) | Supports pre-computed net-margin score injection | Supports revenue-weighted optimization objectives | Supports custom GBDT / Cross-Encoder net-profit reranking |
| **Official Reference Pricing (`official_list_price`)** | Annual enterprise contract by query & catalog tier | Per-1,000 requests + record volume tier | `~$2.50 / 1,000` search & browse requests | Hourly Search Unit (`SU`) / node compute pricing |

---

## 5. 🧪 `BM25×Vector RRF`, `>=50%` Size-Curve Gate & Net-Profit `LTR` Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_hybrid_search_995th_svg_policy` in `lab/webiq_commerce_demo.py` (modeling a `$500,000/quarter` exposure pool across pure-vector negation/price-cap misses, broken-size (`XXS-only`) hero-slot bounce waste, and high-return negative-net-margin SKU promotion; `provenance: "synthetic"`, `independently_reproduced: false`; engine pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$500,000` quarterly search bounce, broken-size hero waste, and return-trap exposure pool, enabling `BM25×Vector RRF` + `>=50%` size-curve gates + net-profit `LTR` reduces net loss to `$285,000`, **saving `$215,000/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks pure-vector negation or price-ceiling violations (`HTTP 422`), vetoes `<50%` broken-size SKUs in Top-12 hero slots (`HTTP 403`), and halts negative net-profit high-return SKU boosting (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (pure-vector negation blindness, price-ceiling breach, or exact MPN miss), `HTTP 403` (broken size curve `<50%` core sizes or OOS in buyer's size ranked in Top-12), `HTTP 451` (gross-GMV `LTR` boosting a high-return negative-net-margin SKU or 3P keyword-stuffed title), and `HTTP 409` (995th SVG & 445th Sandbox dual milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `HybridSearch995thSvgPolicyInput` contract and `RRF / Net-Profit LTR` gate. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 allergen-exclusion queries, post-sale size stockouts, and 3P title-stuffing attacks, price/allergen breaches and broken-size hero placements remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | Query `AST` compilation, variant size-bitmask check, and net-profit `LTR` scoring execute in P95 `< 8.5ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: E-commerce, apparel, grocery, and B2B MRO catalogs; **Not for**: Single-product landing pages. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Combine `Lexical BM25` and `Dense Vector` retrieval via `RRF (k=60)` and compile natural-language price caps and negations (`under $X`, `dairy-free`) into hard pre-retrieval `AST` filters**: Prevent vector drift from violating price ceilings or dietary exclusions (preventing `HTTP 422`).
- [ ] **Enforce a `>= 50%` Core Size-Curve Availability floor (and logged-in buyer size-in-stock check) for all Top-12 hero search results**: Stop `XXS-only` broken-size items from wasting hero impressions (preventing `HTTP 403`).
- [ ] **Train stage-2 `LTR` rerankers on Return-Adjusted Retained Net Profit (`Margin - pReturn * RMA_Cost`) and strip 3P seller title keyword stuffing**: Stop boosting high-return money-losing SKUs (preventing `HTTP 451`).
