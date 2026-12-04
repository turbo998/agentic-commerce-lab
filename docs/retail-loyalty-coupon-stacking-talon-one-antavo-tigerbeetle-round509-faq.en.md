# Retail Loyalty Points Ledger, Promotional Coupon Stacking Shield & Anti-Arbitrage Agent Selection: `Talon.One` vs. `Antavo / Eagle Eye AIR` vs. `Salesforce Loyalty Management` vs. `SessionM + TigerBeetle` Architecture Guide

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing real-time promotional rule engines, high-concurrency double-entry loyalty point ledgers (`TigerBeetle`), and anti-arbitrage guardrails for omnichannel retailers and D2C brands
> - **Core Scenarios**: Browser coupon-stacking bots combining a `30%` VIP code + `$25` birthday voucher + `20%` sitewide promo + loyalty points to drive a `$100` SKU (`$58` landed COGS) down to `$0.00` or `$12` (**negative-margin glitch bleed**); buying a `$500` coat to earn `$50` in points, immediately spending the `$50` points on a second order, and returning the `$500` coat for a full `$500` cash refund (**points cashout arbitrage**); and returning the `$100` anchor item from a "`$30` off `$150`" bundle while demanding a full `$100` refund
> - **Round Badge**: **Round 509 · #628 · SVG #952 · Sandbox #402 · Test #1,506**
> - **Language / 双语版本**: [**English (Current)**](retail-loyalty-coupon-stacking-talon-one-antavo-tigerbeetle-round509-faq.en.md) | [**中文 (`retail-loyalty-coupon-stacking-talon-one-antavo-tigerbeetle-round509-faq.md`)**](retail-loyalty-coupon-stacking-talon-one-antavo-tigerbeetle-round509-faq.md)

![Retail Loyalty Points Ledger, Coupon Stacking Shield & Anti-Arbitrage Architecture](../assets/svg/952-retail-loyalty-coupon-stacking-tigerbeetle-round509-2026-12-05.svg)

---

## 1. 📌 Executive Summary

Nothing wipes out quarterly retail gross margin faster than a **viral coupon-stacking glitch** or **return-window points arbitrage**. As consumers deploy AI browser extensions that brute-force promo combinations and exploit partial-return math, Solution Architects must enforce three deterministic financial guardrails:
1. **Mutual-Exclusion Coupon Stacking `DAG` & Per-SKU `Post_Promo_Net_Price >= Landed_COGS * 1.08` Floor**: Never allow unconstrained stacking across sitewide codes, influencer codes, and loyalty vouchers; regardless of which rules fire, the checkout control plane must verify `Net_Line_Price >= Landed_COGS * 1.08` and enforce an atomic `Campaign_Max_Burn_USD` circuit breaker (`HTTP 422`);
2. **Return-Window Points Vesting Escrow (`PENDING -> VESTED`) & `2PC` Double-Spend Immunity**: Crediting spendable points at checkout lets fraudsters buy a `$500` item, immediately redeem the `$50` points on a second order, and return the `$500` item for a full cash refund. Earned points must remain locked in `PENDING_ESCROW` until the `14/30-day` return window expires (or claw back spent points from the cash refund), backed by `2PC` serializable ledger locks to prevent multi-tab double-spending (`HTTP 403`);
3. **Hamilton Line-Item Discount Proration on Partial Returns & `ASC 606 / IFRS 15` Deferred Liability**: An order-level "`$30` off `$150`" discount across a `$100` jacket and `$50` shirt must be prorated onto each line item at checkout (`$80` net refundable for the jacket, `$40` for the shirt using Hamilton's method); meanwhile, issued loyalty points must be booked at Standalone Selling Price (`SSP`) to `GL 2410 Deferred Revenue Liability` (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Composable Headless Promo Exclusivity `DAG`, Margin Floors & Pending Points**: Choose **`Talon.One`**;
- **High-Throughput Omnichannel Grocery/Retail POS (`<50ms`) & Coalition Tiers**: Choose **`Antavo` or `Eagle Eye AIR`**;
- **Enterprise CRM-Native VIP Loyalty, Data Cloud Segmentation & `ASC 606` Sub-Ledgers**: Choose **`Salesforce Loyalty Management`**;
- **Ultra-High-Concurrency (`100k+ TPS`) Flash-Sale Zero-Double-Spend Points Ledger**: Choose **`SessionM + TigerBeetle Double-Entry Ledger`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we guarantee that even if a marketer misconfigures a promo code, a coupon-stacking bot can never buy inventory below cost?
- **Root Cause**: Evaluating discounts purely against retail sticker prices without checking `Landed_COGS` or campaign-wide burn caps.
- **Deterministic Architectural Redline (`HTTP 422 COUPON_STACKING_BELOW_COGS_FLOOR_OR_CAMPAIGN_CAP_BREACH`)**:
  1. **3-Bucket Stacking Exclusivity Matrix**: Partition promotions into `Item_Markdown`, `Cart_Promo_Code (max 1)`, and `Loyalty_Tender`, blocking intra-bucket stacking;
  2. **Hard Per-Line `Net_Price >= Landed_COGS * 1.08` Guard & Atomic Campaign Budget Breaker**: Reject any cart line where stacked discounts push net price below `108%` of landed cost or where cumulative campaign redemptions exceed `Campaign_Max_Budget_USD` (`HTTP 422`).

### Q2: How do we stop the "buy `$500`, spend the `$50` earned points immediately, and return the `$500` order for full cash" exploit?
- **Root Cause**: Vesting loyalty points at payment authorization rather than after return-window expiration.
- **Deterministic Architectural Redline (`HTTP 403 UNVESTED_POINTS_CASH_OUT_OR_CONCURRENT_DOUBLE_SPEND_VETO`)**:
  1. **Return-Window `PENDING -> VESTED` Escrow State Machine**: Hold newly earned points in a non-spendable `PENDING` bucket until `Delivery_Timestamp + Return_Window_Days` elapses;
  2. **Negative-Balance Cash Refund Clawback & `2PC` Redemption Lock**: If a VIP tier permits early point redemption and the earning order is returned, deduct the cash value of unrecovered points directly from the RMA cash refund (`Cash_Refund = Net_Paid - Spent_Points_Value`), while enforcing `2PC` pending transfers to block concurrent multi-tab double-spending (`HTTP 403`).

### Q3: In a "`$30` off `$150`" order (`$100` Item A + `$50` Item B), how do we prevent a partial return of Item A from refunding `$100`?
- **Root Cause**: Storing order-level discounts only on the order header instead of prorating them across line items at checkout.
- **Deterministic Architectural Redline (`HTTP 451 UNPRORATED_PARTIAL_RETURN_COUPON_ARBITRAGE_OR_ASC606_BREACH`)**:
  1. **Checkout-Time Hamilton Line-Item Discount Proration**: Allocate cart-level discounts proportionally across every SKU at checkout and seal `max_refundable_cents` on each line (`$80` for Item A, `$40` for Item B);
  2. **`ASC 606 / IFRS 15` Standalone Selling Price (`SSP`) Deferred Liability**: Defer the breakage-adjusted `SSP` of every issued point into `GL 2410 Contract Liability` until redemption or expiration (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + Promo/Loyalty Control Plane + Sequence)

### 3.1 Retail Loyalty Points & Promotion Engine Selection Decision Tree
```mermaid
flowchart TD
    A[Retail Loyalty Ledger & Promo Engine Selection] --> B{Retail Format, TPS Throughput & Primary Architecture Need?}
    B -->|Composable Headless E-Commerce & D2C Brands<br/>Needs stacking exclusivity DAG, COGS floors & budget circuit breakers| C["Talon.One<br/>(Sub-30ms promo rule DAG + pending points escrow + budget caps)"]
    B -->|Tier-1 Grocery, Convenience & Department Store Chains<br/>Needs <50ms in-lane POS basket adjudication & coalition tiers| D["Antavo / Eagle Eye AIR<br/>(Real-time POS basket rules + experiential omnichannel loyalty)"]
    B -->|Salesforce Commerce / Service / Data Cloud Enterprises<br/>Needs unified VIP clienteling, B2B rebates & ASC 606 reports| E["Salesforce Loyalty Management<br/>(CRM-native member ledger + built-in deferred liability journals)"]
    B -->|100k+ TPS Flash Sales & Stored-Value Wallet Platforms<br/>Needs hardware-grade zero-double-spend double-entry accounting| F["SessionM + TigerBeetle Double-Entry Ledger<br/>(Two-phase pending transfers + strict serializable point conservation)"]
```

### 3.2 End-to-End `COGS * 1.08` Floor, `Pending` Points Escrow & Line Proration Control Plane
```mermaid
flowchart LR
    subgraph Events["Checkout & Partial-Return Events"]
        C1["Checkout: 3 Stacked Codes + Points Redemption"]
        C2["Partial RMA: Return $100 Anchor from '$30 off $150'"]
    end

    subgraph ControlPlane["Deterministic Promo & Loyalty Fiduciary Control Plane"]
        G1["Gate 1: Exclusivity Matrix & COGS*1.08 Floor<br/>Block negative-margin glitches & cap campaign burn (HTTP 422)"]
        G2["Gate 2: Return-Window Pending Points & 2PC Lock<br/>Hold points until RMA expiry + claw back cash (HTTP 403)"]
        G3["Gate 3: Hamilton Line Proration & ASC 606 SSP Gate<br/>Cap line refund at net paid + defer point SSP (HTTP 451)"]
    end

    subgraph Ledger["Cent-Conserved GL & TigerBeetle Sub-Ledger"]
        L1[Zero Glitch Bleed + Zero Points Cashout + ASC 606 Compliant]
    end

    C1 --> G1 --> G2
    C2 --> G2 --> G3
    G2 & G3 -->|HTTP 409/200 Cent-Exact Settlement| L1
```

### 3.3 Anti-Stacking `COGS` Guard, `Pending` Points Escrow & Prorated RMA Sequence
```mermaid
sequenceDiagram
    autonumber
    participant U as Shopper / Coupon Bot
    participant G as Promo & Loyalty Control Plane
    participant PRO as Promo Engine (Talon.One / Eagle Eye)
    participant TB as Double-Entry Points Ledger (TigerBeetle)

    U->>G: 1. Attempt to stack 30% VIP + $25 Birthday + 20% Sitewide on $100 SKU (COGS $58)
    G->>PRO: 2. Check Exclusivity Matrix & Net_Price >= $58 * 1.08 ($62.64) -> Net $31 rejected (HTTP 422)!
    U->>G: 3. Checkout "$30 off $150" bundle ($100 Jacket + $50 Shirt = $120 Net Paid)
    G->>TB: 4. Seal Hamilton line proration (Jacket max refund $80, Shirt $40) + post earned points to PENDING_ESCROW (14d)
    Note over U,TB: Day 5: Shopper returns the $100 Jacket
    U->>G: 5. Request RMA refund for Jacket
    G->>TB: 6. Void Jacket's PENDING points + refund exact prorated net paid $80.00 (prevent $100 arbitrage, HTTP 409)
```

---

## 4. 📊 4-Platform Retail Loyalty & Promotion Engine Comparison Matrix

| Evaluation Dimension | `Talon.One` | `Antavo / Eagle Eye AIR` | `Salesforce Loyalty Management` | `SessionM + TigerBeetle` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Headless promo exclusivity rules, SKU margin floors & budget breakers | High-speed grocery/retail POS (`<50ms`) & omnichannel tiers | CRM-native VIP loyalty, Data Cloud segments & B2B rebates | `100k+ TPS` flash-sale zero-double-spend points & stored value |
| **Stacking Exclusivity & `COGS` Floor** | **Best-in-Class** (native rule priority funnels, COGS floors & burn caps) | **Best-in-Class** (real-time POS basket adjudication & single-use codes) | Strong (tier-based promo eligibility & Einstein rules) | Promo rules via SessionM; strict balance floor in TigerBeetle |
| **`Pending` Points Escrow & Clawback** | **Best-in-Class** (native pending-to-active points lifecycle & RMA rollback) | **Best-in-Class** (POS receipt barcode scan auto-reverses points) | **Best-in-Class** (escrow points buckets & negative balance recovery) | **Best-in-Class** (native two-phase pending transfers with auto-timeout) |
| **Line Proration & `ASC 606` Liability** | **Best-in-Class** (outputs cent-exact Hamilton line-item discount splits) | Strong (POS receipt line-level tax & discount apportionment) | **Best-in-Class** (built-in `ASC 606` deferred revenue & breakage ledger) | **Best-in-Class** (strict double-entry debit/credit account conservation) |
| **Reference Pricing (`official_list_price`)** | Tiered enterprise API / promotional GMV subscription | Annual SaaS license by active members & POS lanes | Salesforce Enterprise license + member packs | Open-source TigerBeetle + cloud cluster cost |

---

## 5. 🧪 `COGS * 1.08` Floor, Points Escrow & Line Proration Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_retail_loyalty_promo_round509_policy` in `lab/webiq_commerce_demo.py` modeling a `$490,000/quarter` coupon-stacking glitch, unvested points cashout, and partial-return bundle arbitrage risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$490,000/quarter` coupon glitch, points cashout, and partial-return arbitrage exposure pool, enforcing `COGS * 1.08` Floors + Return-Window Points Escrow + Hamilton Line Proration cuts net loss to `$274,400`, **saving `$215,600/quarter` (`-44.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks stacking promos below `COGS * 1.08` (`HTTP 422`), vetoes cashing out unvested points before the return window expires (`HTTP 403`), and halts unprorated partial returns (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (coupon stacking below `COGS * 1.08` floor or campaign budget cap breach), `HTTP 403` (unvested points cashout before return window, unrecovered points on RMA, or concurrent double-spend), `HTTP 451` (unprorated partial-return bundle arbitrage or missing `ASC 606` deferred liability), and `HTTP 409` (Round 509 optimal confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `RetailLoyaltyPromoRound509PolicyInput` and the Hamilton line-item proration lock. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0` negative-margin checkouts and `0` cent-rounding drift across 100 concurrent multi-tab redemption and partial-return tests. |
| **Card 6** | `6/7 · LATENCY` | Stacking exclusivity `DAG`, `COGS` floor check, and Hamilton line proration execute in `< 0.7ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All e-commerce, omnichannel retail, and D2C brands running promo codes and loyalty programs; **Not for**: Non-discounted fixed-tariff utility billing. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Mutual-Exclusion Stacking `DAG`, Per-Line `Net_Price >= Landed_COGS * 1.08` Floor & Campaign Budget Breaker**: Prevent viral coupon glitches from draining inventory below cost (`HTTP 422`).
- [ ] **Return-Window `PENDING -> VESTED` Points Escrow, RMA Cash Clawback & `2PC` Locks**: Hold earned points until the return window closes and deduct spent points from RMA cash refunds (`HTTP 403`).
- [ ] **Checkout-Time Hamilton Line-Item Discount Proration & `ASC 606` Deferred Liability**: Seal per-line refundable net paid amounts and book point `SSP` to `GL 2410` (`HTTP 451`).
