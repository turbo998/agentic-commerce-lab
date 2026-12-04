# 🏆 Retail Dynamic Repricing, Competitor Price-Match Grounding (`Microsoft Web IQ`) & Brand `MAP` (`Minimum Advertised Price`) Guardrail Agent Selection: `Competera / PROS` vs. `Intelligence Node / Prisync + Web IQ` vs. `Feedvisor` vs. `Shopify Plus` Architecture Guide (🏆 Round 510 Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing real-time algorithmic repricing engines, automated post-purchase price-match verification agents, and Brand `MAP` (`Minimum Advertised Price`) compliance guardrails for omnichannel retailers and D2C brands
> - **Core Scenarios**: Competitor bots listing an out-of-stock SKU at `$99` (or a gray-market 3P seller listing `$1` + `$199` shipping) to bait your repricing agent into slashing 5,000 in-stock units below `Landed COGS` or below Apple/Sony/Dyson's **`Brand MAP` floor** (triggering a 90-day supply suspension); shoppers editing a competitor's price in Chrome DevTools (`F12`) from `$499` to `$299` and uploading the doctored screenshot to claim a `$200` price-match refund; and inflating prices for 48 hours before a sale to display a fake `"Was $150, Now $100"` strikethrough in violation of **`EU Omnibus Directive Art. 6a`**
> - **Milestone Badge**: **🏆 Round 510 Major Milestone (#629 · SVG #953 · Sandbox #403 · Test #1,507)**
> - **Language / 双语版本**: [**English (Current)**](retail-dynamic-pricing-map-guard-webiq-price-match-round510-faq.en.md) | [**中文 (`retail-dynamic-pricing-map-guard-webiq-price-match-round510-faq.md`)**](retail-dynamic-pricing-map-guard-webiq-price-match-round510-faq.md)

![Retail Dynamic Repricing, Web IQ Price-Match Grounding & Brand MAP Guardrail Architecture](../assets/svg/953-retail-dynamic-pricing-map-webiq-round510-2026-12-05.svg)

---

## 1. 📌 Executive Summary

Unconstrained algorithmic repricers and screenshot-based "Price Match Guarantee" bots routinely destroy retail gross margin. To win the `Buy-Box` without triggering **below-cost death spirals**, **brand `MAP` de-authorization**, or **`F12` screenshot fraud**, Solution Architects must enforce three deterministic pricing guardrails:
1. **4-Factor Competitor Offer Qualification & Hard `New_Price >= max(Landed_COGS * 1.12, Brand_MAP_Floor)` Guard**: Never match a competitor price unless the signal passes four deterministic checks: **① Exact `14-digit GTIN` match (`New` condition), ② Whitelisted 1P Authorized Retailer (excluding unauthorized 3P marketplace sellers), ③ Live `In-Stock ATP > 0` (ignoring out-of-stock bait prices), and ④ All-in landed price including standard shipping**; furthermore, clamp every automated price update to `New_Price >= max(Landed_COGS * 1.12, Brand_MAP)` with a max daily drop circuit breaker of `<= 8%/24h` (`HTTP 422`);
2. **Zero-Screenshot-Trust Server-Side `Microsoft Web IQ` Grounding & Net-Paid Delta Calculation**: Vision LLMs cannot reliably distinguish a real screenshot from a locally edited `F12` DOM element. Price-match agents must **never trust buyer-uploaded screenshots**, instead fetching the live `Schema.org/Offer` feed server-side via `Microsoft Web IQ` and computing `Refund_Delta = max(0, Customer_Net_Paid_After_Coupons - Competitor_Delivered_Price)` (`HTTP 403`);
3. **Immutable `EU Omnibus Directive (Art. 6a)` 30-Day Lowest-Price Strikethrough Ledger**: Any promotional strikethrough anchor (`"Was $X, Now $Y"`) must be mechanically capped at the SKU's lowest public selling price during the preceding **30 rolling days** (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Omnichannel Retail Cross-Category Elasticity, Margin Guardrails & 30-Day Omnibus Logs**: Choose **`Competera` or `PROS Smart Price Optimization`**;
- **Global `GTIN-14` Competitor Stock Verification & Server-Side Price-Match Grounding**: Choose **`Intelligence Node / Prisync + Microsoft Web IQ`**;
- **Amazon / Walmart `3P` Marketplace `Buy-Box` AI & Competitor-OOS Price Expansion**: Choose **`Feedvisor`**;
- **D2C Multi-Region Price Matrices & `<5ms Wasm` Checkout Floor Locks**: Choose **`Shopify Plus Price Lists + Checkout Functions`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we stop our repricing agent from following a competitor's out-of-stock clearance price or violating a brand's `MAP` agreement?
- **Root Cause**: Matching scraped display prices without verifying competitor stock availability, seller authorization, or `MAP` floors.
- **Deterministic Architectural Redline (`HTTP 422 MAP_FLOOR_OR_OUT_OF_STOCK_COMPETITOR_BAIT_SPIRAL_BREACH`)**:
  1. **4-Factor Competitor Signal Filter**: Discard any competitor price where `availability != InStock`, `seller_type != Authorized_1P`, `condition != New`, or `GTIN_14` mismatches;
  2. **Hard `max(Landed_COGS * 1.12, Brand_MAP)` Floor & `<= 8%` Daily Velocity Breaker**: Block any price mutation that breaches either the `12%` gross-margin floor or the contractual `Brand_MAP` floor (`HTTP 422`).

### Q2: How do we prevent shoppers from using Chrome `F12` DevTools to edit a competitor's price and claiming a `$200` post-purchase price-match refund?
- **Root Cause**: Accepting client-side image screenshots as proof and refunding against pre-coupon sticker prices.
- **Deterministic Architectural Redline (`HTTP 403 CLIENT_SCREENSHOT_SPOOF_OR_PRE_COUPON_GROSS_PRICE_MATCH_VETO`)**:
  1. **Zero-Screenshot-Trust Server-Side `Microsoft Web IQ` Verification**: Require a liveserver-side `Web IQ` fetch of the whitelisted competitor URL confirming `GTIN-14`, `InStock`, and delivered price;
  2. **Net-Paid Delta Formula**: Calculate `Price_Match_Refund = max(0, Buyer_Net_Paid_After_Promo_And_Points - Competitor_Landed_Price)` (`HTTP 403` on screenshot-only or gross-price claims).

### Q3: How do we prevent merchandising campaigns from violating `EU Omnibus Directive Art. 6a` fake-discount rules?
- **Root Cause**: Allowing marketers to manually type arbitrary `"Compare-at / Was"` strikethrough prices.
- **Deterministic Architectural Redline (`HTTP 451 EU_OMNIBUS_30D_LOWEST_PRICE_FAKE_STRIKETHROUGH_BREACH`)**:
  1. **Immutable 30-Day Rolling Minimum Price Ledger**: Track every SKU's lowest offered price over the trailing 30 days per jurisdiction (`Min_Price_30d`);
  2. **Automatic Strikethrough Cap**: Reject any promotional display where `Strikethrough_Anchor_Price > Min_Price_30d` (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + Repricing Control Plane + Sequence)

### 3.1 Retail Dynamic Repricing & Price-Match Platform Selection Decision Tree
```mermaid
flowchart TD
    A[Retail Dynamic Repricing & Price-Match Selection] --> B{Retail Channel, Catalog Scale & Core Objective?}
    B -->|Enterprise Omnichannel & Multi-Category Retailers<br/>Needs cross-SKU price elasticity, MAP locks & 30d Omnibus ledgers| C["Competera / PROS<br/>(Elasticity ML + hard COGS/MAP guardrails + 30d anchor audit)"]
    B -->|Global GTIN-14 Competitor Stock Monitoring<br/>& Automated Post-Purchase Price-Match Verification| D["Intelligence Node / Prisync + Microsoft Web IQ<br/>(Exact GTIN-14 matching + server-side live stock & price grounding)"]
    B -->|Amazon / Walmart 3P Marketplace Sellers<br/>Needs real-time Buy-Box optimization & OOS price recovery| E["Feedvisor<br/>(Buy-Box reinforcement learning + automatic price lift when rivals OOS)"]
    B -->|D2C Brands Needing Multi-Country Price Lists & Checkout Floors| F["Shopify Plus Price Lists + Functions<br/>(Regional price matrices + <5ms Wasm checkout floor enforcement)"]
```

### 3.2 End-to-End 4-Factor Filter, `MAP` Floor, `Web IQ` Price-Match & `EU Omnibus` Control Plane
```mermaid
flowchart LR
    subgraph Triggers["Competitor Feeds & Price-Match Claims"]
        S1["Reprice Signal: Competitor Drops SKU Price"]
        S2["CS Claim: Buyer Requests $200 Price Match"]
    end

    subgraph ControlPlane["Deterministic Repricing, MAP & Price-Match Control Plane"]
        G1["Gate 1: 4-Factor Filter & max(COGS*1.12, MAP)<br/>Ignore OOS/3P bait + enforce MAP & <=8%/d cap (HTTP 422)"]
        G2["Gate 2: Zero-Screenshot Web IQ & Net-Paid Gate<br/>Reject F12 screenshots + refund vs net paid only (HTTP 403)"]
        G3["Gate 3: EU Omnibus 30-Day Lowest-Price Ledger<br/>Cap strikethrough anchor at 30d rolling min (HTTP 451)"]
    end

    subgraph Store["Protected Margin & Compliant Storefront"]
        L1[Optimal Buy-Box Share + Zero MAP Bans + Zero F12 Fraud]
    end

    S1 --> G1 --> G3
    S2 --> G2
    G2 & G3 -->|HTTP 409/200 Margin-Safe Price Execution| L1
```

### 3.3 Out-of-Stock Bait Rejection & Zero-Screenshot `Web IQ` Price-Match Sequence
```mermaid
sequenceDiagram
    autonumber
    participant B as Scraper / Buyer Claim
    participant G as Repricing & Price-Match Control Plane
    participant WIQ as Microsoft Web IQ Grounding Engine
    participant PIM as Pricing Engine (Competera / Shopify)

    B->>G: 1. Signal: Competitor lists $300 Headphones at $150 (Landed COGS=$160, Brand MAP=$249)
    G->>WIQ: 2. Verify live competitor URL -> availability="OutOfStock" AND $150 < Brand_MAP ($249)
    G-->>B: 3. Reject price drop! (HTTP 422 MAP_FLOOR_OR_OUT_OF_STOCK_COMPETITOR_BAIT_SPIRAL_BREACH)
    Note over B,PIM: Buyer paid $260 net ($300 - $40 coupon) and uploads F12-doctored $220 screenshot claiming $80
    B->>G: 4. Submit $220 screenshot requesting $80 refund
    G->>WIQ: 5. Ignore screenshot! Server-side Web IQ fetch of GTIN-14 -> Live competitor landed price is $255
    G->>PIM: 6. Compute verified delta = Buyer Net Paid ($260) - Competitor Landed ($255) = $5.00 refund only! (HTTP 409)
```

---

## 4. 📊 4-Platform Retail Dynamic Repricing & Price-Match Comparison Matrix

| Evaluation Dimension | `Competera / PROS` | `Intelligence Node / Prisync + Web IQ` | `Feedvisor` | `Shopify Plus Price Lists` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Enterprise cross-category elasticity, `MAP` floors & `Omnibus` compliance | Real-time `GTIN-14` competitor intelligence & server-side price match | Amazon / Walmart `3P` `Buy-Box` AI & OOS margin expansion | D2C regional price matrices & `<5ms Wasm` checkout floors |
| **OOS Bait Filter & `MAP` Floor** | **Best-in-Class** (multi-constraint COGS, MAP & competitor stock rules) | **Best-in-Class** (live 1P stock, shipping & GTIN-14 verification) | **Best-in-Class** (auto-raises price when competing FBA sellers go OOS) | Strong (rule-based price floors & Wasm checkout guards) |
| **Zero-Screenshot Price-Match Verify** | Focused on pre-purchase pricing | **Best-in-Class** (live server-side `Web IQ` `JSON-LD` verification) | Focused on marketplace repricing | Requires external `Web IQ` webhook integration |
| **`EU Omnibus` 30-Day Anchor Ledger** | **Best-in-Class** (native 30-day rolling lowest-price compliance engine) | **Best-in-Class** (historical price-series audit logs) | Follows marketplace strikethrough rules | Custom metafield 30-day low tracking |
| **Reference Pricing (`official_list_price`)** | Enterprise annual tier by managed revenue | Per-SKU monitoring fee + `Web IQ` API calls | Base SaaS fee + % of managed GMV | Included in Shopify Plus (`$2,300+/mo`) |

---

## 5. 🧪 4-Factor Filter, `MAP` Guardrail & `Web IQ` Price-Match Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_retail_dynamic_pricing_round510_policy` in `lab/webiq_commerce_demo.py` modeling a `$480,000/quarter` out-of-stock repricing spiral, `Brand MAP` violation penalty, `F12` screenshot price-match fraud, and `EU Omnibus` fine exposure pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$480,000/quarter` repricing spiral, `MAP` suspension, `F12` screenshot spoof, and `Omnibus` fine exposure pool, enforcing 4-Factor Qualification + `max(COGS*1.12, MAP)` Floors + Server-Side `Web IQ` Grounding cuts net loss to `$273,600`, **saving `$206,400/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks matching out-of-stock bait prices or breaching `Brand MAP` (`HTTP 422`), vetoes client-side `F12` screenshots or pre-coupon gross price-match claims (`HTTP 403`), and halts fake 30-day strikethrough anchors (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (`max(COGS*1.12, Brand_MAP)` floor breach or matching out-of-stock/3P bait), `HTTP 403` (client screenshot spoofing without server-side `Web IQ` verification or refunding above net-paid delta), `HTTP 451` (`EU Omnibus Art. 6a` 30-day lowest-price fake strikethrough anchor), and `HTTP 409` (Round 510 Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `RetailDynamicPricingRound510PolicyInput` and the 4-factor qualification gate. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0.0%` `MAP` floor violations and `100.0%` `F12` screenshot fraud rejection across 100 adversarial pricing traces. |
| **Card 6** | `6/7 · LATENCY` | 4-factor qualification, `MAP` floor check, and 30-day minimum lookup execute in `< 0.7ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All omnichannel retailers, marketplace sellers, and D2C brands running dynamic pricing or price-match guarantees; **Not for**: Regulated fixed-tariff monopolies. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **4-Factor Competitor Offer Qualification (`GTIN-14 + 1P Authorized + In-Stock + Landed Price`) & `max(COGS * 1.12, Brand_MAP)` Floor**: Prevent out-of-stock bait spirals and brand `MAP` bans (`HTTP 422`).
- [ ] **Zero-Screenshot-Trust Server-Side `Microsoft Web IQ` Grounding & Net-Paid Delta Refunds**: Never trust buyer screenshots and compute price-match deltas strictly against post-coupon net paid amounts (`HTTP 403`).
- [ ] **Immutable 30-Day Rolling Lowest-Price Ledger (`EU Omnibus Art. 6a`)**: Cap all promotional strikethrough anchors at the trailing 30-day minimum price (`HTTP 451`).
