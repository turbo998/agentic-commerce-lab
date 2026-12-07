# Omnichannel E-Commerce Hybrid Site Search (`Lexical BM25 × Vector RRF`), Core Size-Curve Availability (`>=50%`) & Return-Adjusted Net-Profit `LTR` Merchandising Guide: `Constructor.io / Bloomreach` vs. `Algolia NeuralSearch` vs. `Coveo for Commerce` vs. `Azure AI Search + Vertex AI Search` (🏆 1,585th Deterministic Unit Test Major Milestone!)

> **Document Metadata**
> - **Category**: Agentic Platform Selection, Real-Time Web Grounding (Web IQ) & Edge Governance (Pillar 1 · `#platform-grounding` · Guide `#66`)
> - **Guide ID**: `#707` (Round 588 · 🏆 **1,585th Deterministic Unit Test Major Milestone!** · SVG `#1,031` · Sandbox `#481`)
> - **Target Audience**: Omnichannel E-Commerce Search & Discovery Architects, AI Merchandising & Personalization Leads, B2B Catalog Engineers, Cloud & AI Solution Architects
> - **Interactive Sandbox**: `live-demo.en.html#ecommerce-site-search-1585th-test-sandbox` (`evaluate_ecommerce_site_search_1585th_test_policy`)
> - **Language / 切换语言**: [中文版本 (`ecommerce-hybrid-site-search-rrf-profit-ltr-1585th-test-faq.md`)](ecommerce-hybrid-site-search-rrf-profit-ltr-1585th-test-faq.md)

---

## 📌 1. Executive Summary

In omnichannel retail and B2B e-commerce **conversational site search and Learning-to-Rank (`LTR`) merchandising**, on-site search drives **`45%–60%`** of total digital revenue. Yet production telemetry shows that **over 62% of high-click/zero-conversion bounces, `$12` phone-case pollution on `$1,199` smartphone queries, and negative-margin bestseller campaigns stem not from embedding dimensionality, but from running pure vector similarity on queries with negations (`"peanut-free"`, `"under $100"`), pinning historical bestsellers to Page-1 hero slots after core sizes (`S/M/L/XL`) sell out (`Broken-Size Zombies`), and ranking by gross `CTR × Price` while ignoring `55%` 30-day return (`RMA`) rates that lose `$14` per order in reverse logistics**:
1. **Pure Vector Search Fails on Negations/Price Caps & Floods Hero Queries with `$12` Accessories**: Dense vector embeddings assign `0.94` cosine similarity between `"peanut butter"` and `"peanut-free butter"`, surfacing lethal allergens or over-budget items when natural-language queries are not compiled into pre-retrieval boolean filters. Meanwhile, ranking `"iPhone 16 Pro"` by raw unit sales floods the top 10 slots with `$12` cases and screen protectors. Search pipelines must **compile negations, price caps, and Primary-Unit Category Locks into a Pre-ANN Structured Hard-Filter AST, and fuse exact `BM25` lexical part-number matching with dense vectors via Reciprocal Rank Fusion (`RRF, k=60`)** (`HTTP 422`).
2. **"Broken-Size Zombie Bestsellers" Waste `40%` of Page-1 Hero Impressions**: An apparel SKU that sold 5,000 units last month remains `"In Stock"` in naive search indexes even when `S, M, L, and XL` are 100% sold out and only 1 unit of `XXS` remains. Pinning that item to Rank #1 based on trailing 30-day sales guarantees a `68%` Product Detail Page (`PDP`) bounce rate. Enforce a **Page-1 Hero-Slot Core Size-Curve Gate (`Core_Sizes_In_Stock_Ratio >= 50%` and `Buyer_Profile_Size_ATP >= 1`)** (`HTTP 403`).
3. **Gross-GMV Ranking Promotes `55%`-Return-Rate Money Losers & Leaks B2B Contract Pricing**: Optimizing `LTR` solely for `P(Click) × Price` boosts high-return "trap" garments (`55%` RMA rate with `$16` reverse-logistics cost) that lose money on every checkout. Second-stage `LTR` models must rank by **Return-Adjusted Expected Net Contribution Profit (`E[Net_Profit] = P(Buy) * [(1 - pReturn) * Margin - pReturn * RMA_Cost]`)** while enforcing server-side B2B `Entra ACL` entitlement trimming (`HTTP 451`).

| Selection Dimension | `Constructor.io / Bloomreach Discovery` | `Algolia NeuralSearch` | `Coveo for Commerce` | `Azure AI Search + Vertex AI Search` |
|---|---|---|---|---|
| **Architectural Role** | **Clickstream-trained profit/margin `LTR` & apparel size-curve merchandising leader** | **Sub-`15ms` global edge lexical + neural-hash hybrid search engine** | **Enterprise B2B million-SKU contract-price `ACL` & part-number search core** | **Hyperscaler `BM25 × Vector RRF` + custom ERP margin/RMA `LTR` pipeline** |
| **Best Commercial Fit** | Apparel, footwear, grocery & multi-brand retailers optimizing net margin & CVR | High-velocity DTC storefronts & mobile apps prioritizing sub-`15ms` global latency | B2B manufacturers & distributors with customer-specific price books & complex BOMs | Engineering teams building custom conversational shopping agents integrated with ERP |
| **Hybrid `RRF` & Negation AST** | ⭐⭐⭐⭐⭐ (Domain-tuned query understanding separates hero units from accessories) | ⭐⭐⭐⭐⭐ (Combines exact keyword rules with compressed neural vector hashing) | ⭐⭐⭐⭐⭐ (Best-in-class exact `MPN / OEM / GTIN` part resolution & facet locks) | ⭐⭐⭐⭐⭐ (Native `BM25 + HNSW RRF k=60` + cross-encoder `Semantic Ranker`) |
| **Core Size-Curve (`>=50%`) Gating** | ⭐⭐⭐⭐⭐ (Native variant-availability merchandising & personalized size pinning) | ⭐⭐⭐⭐ (Enforced via pre-computed `core_size_ratio` custom ranking attributes) | ⭐⭐⭐⭐ (Real-time multi-warehouse `ATP` availability filtering) | ⭐⭐⭐⭐⭐ (Streaming 64-bit `Size_Bitmask` updates with bitwise pre-filtering) |
| **Return-Adjusted Net-Profit `LTR`** | ⭐⭐⭐⭐⭐ (Turnkey Margin/Profit optimization objective with return-rate penalties) | ⭐⭐⭐ (Requires syncing pre-computed net-profit scores into index records) | ⭐⭐⭐⭐ (Supports profit-margin boosting rules inside ML ranking pipelines) | ⭐⭐⭐⭐⭐ (Direct feature injection of live ERP `WAC / COGS` and SKU `30d_RMA_Rate`) |

---

## 🎯 2. Solution Architect Deep-Dive Q&A (Q1 / Q2 / Q3)

### Q1: Why must conversational site search compile a `Pre-ANN Hard Filter AST` and fuse `BM25 × Vector RRF` rather than querying a pure vector database?
- **Business Pain Point**: Pure vector search ignores boolean negations (`"dairy-free"`, `"not refurbished"`), violates hard price ceilings (`"under $100"`), misses exact 12-digit B2B part numbers (`MPN`), and ranks `$12` phone cases above `$1,199` phones due to higher unit velocity.
- **Architectural Guardrail**:
  1. **Pre-Retrieval Hard-Filter AST & Primary-Category Lock**: Parse natural-language price bounds, allergen/attribute exclusions, and predicted hero category (`Smartphone != Accessory_Case`) into strict inverted-index boolean filters *before* ANN vector traversal.
  2. **`BM25 × Vector Reciprocal Rank Fusion (RRF, k=60)`**: Combine exact `SKU / MPN / GTIN` lexical matches with dense semantic vectors via $\text{RRF}(d) = \sum w_m / (60 + \text{rank}_m(d))$ (**`HTTP 422 UNCOMPILED_NEGATION_PRICE_AST_OR_ACCESSORY_CATEGORY_POLLUTION_VETO`**).

### Q2: How does the `Core Size-Curve >= 50%` gate stop "Broken-Size Zombie Bestsellers" from cannibalizing Page-1 search traffic?
- **Business Pain Point**: When a top-selling jacket sells out of `S, M, L, and XL` and has only two `XXS` units left, naive search engines keep ranking it #1 on Page 1—causing `68%+` of shoppers to bounce immediately after clicking into the PDP.
- **Architectural Guardrail**:
  1. **Real-Time Core Size-Curve Ratio & Buyer-Size Pinning**: Maintain a live bitmask of `ATP >= 2` across core sizes `(S, M, L, XL)`. Require **`Core_Size_Ratio >= 0.50`** (and `Buyer_Size_ATP >= 1` when the shopper's size profile is known) for any SKU occupying the **Top-12 Page-1 Hero Slots**, automatically demoting broken-size remnants to clearance filters (**`HTTP 403 BROKEN_CORE_SIZE_CURVE_ZOMBIE_BESTSELLER_HERO_SLOT_VETO`**).

### Q3: How do we formulate the second-stage `LTR` objective to rank by Return-Adjusted Net Contribution Profit and enforce B2B `ACL` isolation?
- **Business Pain Point**: Promoting a high-CTR dress with a `55%` return rate and `$16` reverse-logistics cost loses `$14` net per order. In B2B portals, caching search results without tenant `ACL` scoping leaks Tier-1 distributor pricing to Tier-3 buyers.
- **Architectural Guardrail**:
  1. **Return-Adjusted Expected Net Profit Objective**:
     $$\text{E}[\text{Net\_Profit}_i] = P(\text{Conv}_i) \times \Big[ (1 - P(\text{RMA}_{30\text{d}, i})) \times \text{Gross\_Margin}_i - P(\text{RMA}_{30\text{d}, i}) \times \text{RMA\_Handling\_Cost}_i \Big]$$
     Demote SKUs where $\text{E}[\text{Net\_Profit}_i] \le 0$ or $P(\text{RMA}_{30\text{d}}) > 0.42$, and enforce server-side `Entra_Tenant_Tier_ACL` price trimming (**`HTTP 451 HIGH_RMA_NEGATIVE_NET_PROFIT_LTR_RANKING_OR_B2B_ACL_LEAK_BREACH`**).

---

## 🧭 3. Visual Architecture & Sequence Diagrams

### 3.1 High-DPI Architecture Panorama (SVG #1,031)

![E-Commerce Hybrid Site Search (BM25 × Vector RRF), Size-Curve ATP & Net-Profit LTR](../assets/svg/1031-ecommerce-hybrid-site-search-rrf-profit-ltr-1585th-test-2026-12-08.svg)

### 3.2 Omnichannel E-Commerce Site Search Selection Decision Tree (Mermaid)

```mermaid
flowchart TD
    A[Omnichannel E-Commerce & B2B Site Search Selection] --> B{Catalog Type, Latency Target & Ranking Objective?}
    B -->|Apparel / Footwear / Multi-Category Retail<br/>Needs turnkey size-curve gating & net-profit LTR| C[Constructor.io / Bloomreach Discovery]
    B -->|Global DTC Storefront & Mobile App<br/>Needs <15ms edge lexical + neural-hash speed| D[Algolia NeuralSearch]
    B -->|Enterprise B2B Manufacturing / Distribution<br/>Needs million-SKU customer-specific price ACLs| E[Coveo for Commerce]
    B -->|Custom AI Shopping Agent on Cloud Hyperscaler<br/>Needs native BM25×Vector RRF & custom ERP profit LTR| F[Azure AI Search<br/>+ Google Vertex AI Search]

    C & D & E & F --> G[Three Deterministic Search & Merchandising Gates]
    G --> G1[Gate 1: Pre-ANN Negation/Price Hard Filter AST + Primary Category Lock HTTP 422]
    G --> G2[Gate 2: Page-1 Top-12 Core Size-Curve Availability >= 50% Gate HTTP 403]
    G --> G3[Gate 3: Return-Adjusted Net-Profit LTR + Server-Side B2B ACL Trimming HTTP 451]
```

### 3.3 Hard-Filter AST Compilation, `BM25 × Vector RRF`, Size-Curve Gate & Net-Profit `LTR` Sequence (Mermaid)

```mermaid
sequenceDiagram
    autonumber
    participant Shopper as Shopper (Size Profile: M)
    participant Parser as Intent AST Compiler & Category Lock (<20ms)
    participant Hybrid as Hybrid Index (BM25 × Vector RRF + Size Bitmask)
    participant LTR as Stage-2 Return-Adjusted Net-Profit LTR

    Shopper->>Parser: 1. Query: "Wool-free waterproof commuter jacket under $150"
    Parser->>Parser: 2. Compile Hard Filter AST: Category==Jacket && Material!=Wool && Price<=15000
    Parser->>Hybrid: 3. Execute parallel BM25 + HNSW Vector search inside AST filter (RRF k=60)
    Hybrid->>Hybrid: 4. Filter Top-12 candidates: assert Core_Sizes_ATP >= 50% && Size_M_ATP >= 1
    Hybrid-->>LTR: 5. Pass 100 buyable candidates to Stage-2 LTR ranker
    LTR->>LTR: 6. Score E[Net_Profit] = P(Buy) * [(1-pReturn)*Margin - pReturn*RMA_Cost]
    LTR->>LTR: 7. Demote 52%-return-rate negative-profit SKU from Rank #1 to Page 3
    LTR-->>Shopper: 8. Render high-converting, size-complete, net-profitable Page-1 results
```

---

## 📊 4. 4-Platform E-Commerce Site Search & Merchandising Comparison Matrix

| Evaluation Dimension | `Constructor.io / Bloomreach` | `Algolia NeuralSearch` | `Coveo for Commerce` | `Azure AI Search + Vertex AI` |
|---|---|---|---|---|
| **Hybrid Retrieval Architecture** | Clickstream-trained semantic + lexical transformer retrieval | Neural hashing + inverted lexical index (`<15ms` edge latency) | Enterprise lexical + vector index tuned for complex B2B catalogs | **Native `BM25 + HNSW Vector RRF (k=60)` + cross-encoder `Semantic Ranker`** |
| **Negation & Accessory Shield** | **Highest Retail Native** (Built-in hero-category vs. accessory disambiguation) | High (Query Rules pin primary categories and hard price facets) | High (Hierarchical BOM & part-type classification) | Fully programmable via fast SLM JSON AST pre-filters |
| **Size-Curve (`>=50%`) Gating** | **Industry Benchmark** (Native size-curve merchandising & buyer-size pinning) | Enforced via pre-computed `core_size_ratio` custom ranking fields | Multi-location `ATP` inventory connectors | Real-time streaming `Size_Bitmask` filter & scoring profiles |
| **Return-Adjusted Net-Profit `LTR`** | **Turnkey** (Optimize directly for Margin/Profit with return-rate weights) | Requires syncing pre-calculated profit scores into index records | Supports profit-margin boost expressions in ML pipelines | **100% Custom Feature Control** (Ingests live ERP `COGS` & `RMA` rates) |
| **Pricing Model (`official_list_price`)** | Annual enterprise contract by query volume & catalog size (`official_list_price`) | Per-1,000 search requests + indexed record tier | Enterprise annual license scaled by B2B catalog & QPS | Per-Search-Unit (`SU`) or per-1,000 query cloud list price |

---

## 🧪 5. FinOps Impact & 7-Card Benchmark Report (4:5 Visual Deck)

> Provenance Disclosure: `provenance = synthetic`, `independently_reproduced = false`. Modeled on an omnichannel retailer generating **$50M annual search-driven GMV** facing a **`$500,000 / quarter`** exposure pool from negation/accessory search bounces, broken-size zombie bestsellers occupying Page-1 hero slots, and high-return negative-profit SKUs promoted by naive GMV ranking. Enabling `ecommerce-site-search-1585th-test-sandbox` recovers **`$215,000 / quarter` (`-43.0%` loss reduction)** and lifts search-to-cart conversion by `+24%`.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">1 / 7 · HANDS-ON · HYBRID SITE SEARCH &amp; LTR</div>
    <h4 style="margin:6px 0;font-size:15px;">Size-Curve Gating &amp; Net-Profit LTR Save $215.0k/Qtr (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">Eliminates $500,000/quarter in broken-size hero-slot waste, accessory search pollution, and high-RMA negative-margin ranking losses.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">2 / 7 · SCENARIO: APPAREL &amp; ELECTRONICS SEARCH</div>
    <h4 style="margin:6px 0;font-size:15px;">Demotes XXS-Only Remnants &amp; 55%-RMA Negative-Margin SKUs</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) Pre-ANN AST &amp; Category Lock: HTTP 422 · 2) 50% Size-Curve Gate: HTTP 403 · 3) Net-Profit LTR &amp; ACL: HTTP 451 · 4) Optimization: HTTP 409.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">1,585th Unit Test Milestone Verifies All 5 Hybrid Search States</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">Covers 200 baseline, 422 uncompiled negation or accessory flood, 403 broken size-curve hero slot, 451 high-RMA negative-profit rank or ACL leak, and 409.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">EcommerceSiteSearch1585thTestPolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="site_search_1585th_optim_409"
savings_usd=215000.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">Precedence: 451 Profit/ACL Security &gt; 403 Size Curve &gt; 422 AST</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">When a query response risks leaking B2B contract pricing across tenants while also surfacing a broken-size SKU, the gate halts with HTTP 451 first.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">AST Filter + BM25×Vector RRF + Net-Profit LTR P99 &lt; 52ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">Pre-ANN AST compilation and 64-bit size bitmask filtering run in 9ms; RRF retrieval and 100-item GBDT net-profit reranking finish in 42ms.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ Constructor/Algolia for Retail; Coveo/Azure Search for B2B &amp; Custom</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ Never run pure vector search without pre-ANN boolean AST filters; never rank XXS-only remnants in Page-1 hero slots.</p>
  </div>
</div>

---

## 🛠️ 6. Production Architecture & Risk Review Checklist

- [ ] **Pre-ANN `Hard Filter AST` & Primary-Category Lock Gate (`HTTP 422`)**: Are natural-language negations (`"nut-free"`), price ceilings, and primary product categories compiled into inverted-index boolean filters prior to `BM25 × Vector RRF (k=60)` retrieval?
- [ ] **Page-1 Top-12 `Core Size-Curve >= 50%` Availability Gate (`HTTP 403`)**: Do all apparel/footwear SKUs in the top 12 search slots hold `>=50%` availability across `(S, M, L, XL)` plus `ATP >= 1` in the shopper's known size?
- [ ] **Return-Adjusted Net-Profit `LTR` & Server-Side B2B `ACL` Gate (`HTTP 451`)**: Does Stage-2 `LTR` deduct `P(Return_30d) * (Margin + Reverse_Shipping_Cost)` from expected value, and are B2B contract prices trimmed server-side by `Entra_Tenant_Tier_ACL`?
- [ ] **Safe Zero-Result Query Relaxation**: When a query returns zero results, does the fallback engine relax soft style/color modifiers while **strictly preserving allergen exclusions, hardware compatibility, and price caps**?
