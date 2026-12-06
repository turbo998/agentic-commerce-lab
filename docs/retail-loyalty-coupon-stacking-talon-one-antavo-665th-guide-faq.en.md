# 🏆 Retail Loyalty Points Ledger, Promotional Coupon Stacking Shield & Anti-Arbitrage Guide: `Talon.One` vs. `Antavo / Eagle Eye AIR` vs. `Salesforce Loyalty Management` vs. `SessionM + TigerBeetle` (🏆 665th Bilingual SA Decision Guide Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing double-entry loyalty points ledgers, promotional coupon stacking guardrails, return-window points escrow, and line-item discount proration across retail, QSR, and travel loyalty ecosystems
> - **Core Scenario**: A misconfigured promo rule or prompt-injected shopping agent stacks a `"30% Sitewide"` code + `"25% VIP"` code + `"$40 Influencer"` voucher on a `$100` jacket (`Landed COGS = $55`), dropping the checkout price to `$12.50` and letting automated bots drain 50,000 units in 20 minutes; a fraudster buys a `$2,000` luxury item during a 10x points event, immediately redeems `$200` worth of points for a digital gift card, and returns the `$2,000` item for a full `$2,000` cash refund; and on a `"Spend $200, Get $50 Off"` promotion, a shopper buys a `$100` coat plus a `$100` filler item (`$150` total paid), then returns only the `$100` filler item and receives a `$100` refund—keeping the `$100` coat for `$50`
> - **Milestone Badge**: **🏆 665th Bilingual SA Decision Guide Major Milestone (Round 546 · #665 · SVG #989 · Sandbox #439 · Test #1,543 · Pillar 3 #239)**
> - **Bilingual Edition**: [**English (Current)**](retail-loyalty-coupon-stacking-talon-one-antavo-665th-guide-faq.en.md) | [**中文版 (`retail-loyalty-coupon-stacking-talon-one-antavo-665th-guide-faq.md`)**](retail-loyalty-coupon-stacking-talon-one-antavo-665th-guide-faq.md)

![Retail Loyalty Points Ledger, Coupon Stacking Shield & Anti-Arbitrage Architecture](../assets/svg/989-retail-loyalty-coupon-stacking-665th-guide-2026-12-07.svg)

---

## 1. 📌 Executive Summary

Loyalty points and promotional coupons are quasi-currency liabilities governed by **`FASB ASC 606 / IFRS 15`**. Implementing promotions as unguarded percentage loops or mutable SQL `UPDATE` counters invites viral sub-cost stacking exploits, points cash-out fraud, and threshold-filler return arbitrage. Solution Architects must enforce three deterministic loyalty and promotion guardrails:
1. **3-Bucket Exclusivity `DAG` + Per-SKU `Post_Promo_Net_Price >= Landed_COGS * 1.08` Hard Floor & Global Campaign Budget Breaker**: Partition promotions into three mutually exclusive buckets (`Order-Level Cart Promo` vs. `Line-Level SKU Code` vs. `Tender/Partner Voucher` — max 1 per bucket) and enforce a final pre-checkout invariant on every SKU line: **`Post_Promo_Line_Net_Cents >= round(Landed_COGS_Cents * 1.08)`**; pair every campaign with a real-time **Global Redemption Budget Circuit Breaker (`Max_Burn_USD`)** that halts the code across all edge nodes if viral velocity spikes (blocking sub-COGS stacking with `HTTP 422`);
2. **Return-Window `PENDING -> VESTED` Points Escrow (`TigerBeetle 2PC`) + Cash-Refund Points Clawback**: Never credit newly earned loyalty points directly to an `AVAILABLE` balance at checkout! Hold earned points inside a **`PENDING_ESCROW`** sub-ledger until the order is delivered and the **`14–30 day` return window closes**; if a VIP tier permits early redemption and the underlying order is subsequently returned (driving net points negative), automatically deduct the monetary value of the spent points from the buyer's cash refund (**`Net_Cash_Refund = Order_Paid - Redeemed_Points_Value`**, blocking violations with `HTTP 403`);
3. **Checkout-Time `Hamilton` Line-Item Discount Proration Lock + `FASB ASC 606` Deferred Revenue Accounting**: When a basket-level threshold discount (`"Spend $200, Get $50 Off"` across a `$100` coat and `$100` filler = `$150` paid) is applied, permanently prorate the `$50` discount across each order line at checkout using **64-bit integer-cent `Hamilton Largest-Remainder` math** (`Coat_Prorated_Paid = $75.00`, `Filler_Prorated_Paid = $75.00`); cap any subsequent partial return of the filler item strictly at its locked prorated amount (`$75.00`), eliminating threshold-filler arbitrage while booking issued points as an `ASC 606` deferred contract liability (blocking violations with `HTTP 451`).

**Architect's 4-Platform Retail Loyalty & Promotion Engine Selection Summary**:
- **Omnichannel e-commerce & O2O marketplaces needing `<20ms` coupon exclusivity DAGs, SKU `COGS` floors & budget breakers**: Choose **`Talon.One`**;
- **Large grocery, convenience & retail chains (`1,000+ POS lanes`) needing real-time in-lane basket adjudication**: Choose **`Antavo`** or **`Eagle Eye AIR`**;
- **Airlines, hospitality groups, multi-brand coalitions & B2B channel rebate programs**: Choose **`Salesforce Loyalty Management`**;
- **High-TPS QSR chains (`100,000+ TPS`) requiring zero-overdraft ACID double-entry points accounting**: Choose **`SessionM + TigerBeetle (Financial Accounting Database)`**.

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: How do we guarantee that even if a marketer misconfigures a `$50` influencer code as stackable, bots can never buy `$100` products (`$55 COGS`) for `$12`?
- **Root Cause**: Lacking a hard, decoupled SKU-level `Landed_COGS` price floor and campaign budget circuit breaker at the checkout gateway.
- **Deterministic Architectural Redline (`HTTP 422 SUB_COGS_COUPON_STACKING_OR_CAMPAIGN_BUDGET_BREACH`)**:
  1. **Per-Line `Landed_COGS * 1.08` Floor & Campaign Budget Cap**: Reject any cart where `Line_Net_Paid < Landed_COGS * 1.08` or where cumulative campaign burn exceeds `Max_Campaign_Budget_USD` (`HTTP 422`).

### Q2: How do we stop fraudsters from buying high-ticket items during 10x points events, redeeming the points for gift cards immediately, and returning the merchandise for a full cash refund?
- **Root Cause**: Vesting points immediately upon payment instead of holding them in `PENDING_ESCROW` through the return window, and failing to claw back spent points from RMA cash refunds.
- **Deterministic Architectural Redline (`HTTP 403 UNVESTED_POINTS_REDEMPTION_OR_UNCLAWED_RETURN_REFUND_VETO`)**:
  1. **Mandatory `PENDING` Return-Window Escrow & RMA Cash Clawback**: Keep earned points in `PENDING_ESCROW` until `Days_Since_Delivery > Return_Window_Days`, and deduct any negative point balance from RMA cash refunds (`HTTP 403`).

### Q3: Why did our `"Spend $200, Save $50"` promotion trigger a 35% return rate on secondary filler items—letting shoppers keep `$100` items for `$50`?
- **Root Cause**: Refunding the unprorated `$100` list price of the returned filler item instead of locking line-level prorated net-paid ceilings at checkout.
- **Deterministic Architectural Redline (`HTTP 451 UNPRORATED_THRESHOLD_FILLER_RETURN_ARBITRAGE_OR_ASC606_BREACH`)**:
  1. **Checkout-Time `Hamilton` Line Proration Ceiling**: Lock `Line_Refundable_Ceiling_Cents = Line_Gross - Hamilton_Prorated_Discount` at checkout and cap partial RMA refunds at that exact ceiling (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + Loyalty/Promo Plane + Sequence)

### 3.1 4-Platform Retail Loyalty & Promotion Engine Selection Decision Tree
```mermaid
flowchart TD
    A[Retail Loyalty Points & Promotion Engine Selection] --> B{Retail Format, TPS Throughput & Primary Governance Need?}
    B -->|Omnichannel E-Commerce, O2O & Complex Cart Rules<br/>Requires <20ms exclusivity DAG, COGS floor & budget cap| C["Talon.One (Enterprise Promotion Engine)<br/>(3-Bucket Exclusivity + COGS*1.08 Floor + Budget Breaker)"]
    B -->|Grocery, Convenience & 1,000+ Physical Store POS Lanes<br/>Requires sub-50ms in-lane basket adjudication & single-use locks| D["Antavo / Eagle Eye AIR<br/>(Real-Time POS Basket Adjudication + Anti-Replay Vouchers)"]
    B -->|Airlines, Hotels, Coalition Loyalty & B2B Rebates<br/>Requires multi-partner Pending->Vested escrow & ASC 606| E["Salesforce Loyalty Management<br/>(Native Escrow Ledgers + Partner Settlement + ASC 606)"]
    B -->|High-Frequency QSR (100k+ TPS) & Zero-Overdraft Points<br/>Requires hardware-grade 2PC double-entry points accounting| F["SessionM + TigerBeetle (2PC Financial Ledger)<br/>(100k+ TPS ACID Double-Entry + Zero Race-Condition Overdraft)"]
```

### 3.2 End-to-End `COGS*1.08` Floor, `PENDING` Points Escrow & `Hamilton` Line Proration Plane
```mermaid
flowchart LR
    subgraph PromoFlow["Coupon Stacking, Points Redemption & Partial RMA"]
        P1["Coupon Stack: 30% + 25% + $40 Code on $100 SKU ($55 COGS)"]
        P2["Points Exploit: Earn $200 Points -> Gift Card -> Full RMA"]
        P3["Filler RMA: $200-$50 Promo ($100+$100) -> Return 1 Item"]
    end

    subgraph ControlPlane["Deterministic Loyalty & Promo Fiduciary Control Plane"]
        G1["Gate 1: 3-Bucket DAG & COGS*1.08 Floor Gate<br/>Enforce Net >= COGS*1.08 + budget breaker (HTTP 422)"]
        G2["Gate 2: PENDING Return-Window Escrow & Clawback Gate<br/>Hold points until RMA window + deduct on return (HTTP 403)"]
        G3["Gate 3: Hamilton Line Proration & ASC 606 Gate<br/>Lock line refund cap at $75 + defer liability (HTTP 451)"]
    end

    subgraph ProfitSafe["Zero Viral Margin Wipeouts & Zero Return Arbitrage"]
        S1[0 Sub-Cost Orders + 0 Points Cash-Outs + -44% Promo Bleed]
    end

    P1 --> G1
    P2 --> G2
    P3 --> G3
    G1 & G2 & G3 -->|HTTP 409/200 Verified Promo & Ledger Entry| S1
```

### 3.3 `COGS*1.08` Floor Check, `Hamilton` Line Proration & Partial-Return Points Clawback Sequence
```mermaid
sequenceDiagram
    autonumber
    participant BUY as Shopper (Checkout & RMA Portal)
    participant G as Loyalty & Promo Fiduciary Control Plane
    participant PRM as Promo Rule Engine (Talon.One / Eagle Eye)
    participant TB as Double-Entry Points Ledger (TigerBeetle / Salesforce)

    BUY->>G: 1. Checkout: $100 Jacket + $100 Filler Pants with "Spend $200, Get $50 Off"
    G->>PRM: 2. Verify 3-bucket exclusivity & confirm line net $75 >= Landed_COGS ($50) * 1.08 (anti-HTTP 422)
    G->>G: 3. Lock Hamilton prorated refundable ceilings: Jacket = $75.00, Filler Pants = $75.00
    G->>TB: 4. Post 150 earned points to PENDING_ESCROW sub-ledger & record ASC 606 deferred liability
    BUY->>G: 5. Day 6: Return Filler Pants (list price $100)
    G->>TB: 6. Void 75 pending points (or claw back from cash if spent; anti-HTTP 403) & refund exact prorated $75.00 (anti-HTTP 451 -> HTTP 409)
```

---

## 4. 📊 4-Platform Retail Loyalty & Promotion Engine Comparison Matrix

| Evaluation Dimension | `Talon.One` | `Antavo / Eagle Eye AIR` | `Salesforce Loyalty Management` | `SessionM + TigerBeetle` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Retail Sweet Spot** | Omnichannel e-commerce, O2O & granular cart guardrails | Grocery, convenience & `1,000+` store `POS` networks | Airlines, hotels, coalitions & B2B partner rebates | High-velocity QSR (`100k+ TPS`) & financial-grade ledgers |
| **Exclusivity `DAG` & `COGS` Floor** | **Best-in-Class** (native stacking rules, SKU floors & budgets) | **Very Strong** (real-time POS basket adjudication) | Strong tier rules; cart math pairs with Commerce Cloud | High-speed event rules paired with edge cart gates |
| **`PENDING -> VESTED` Points Escrow** | **Very Strong** (native pending balances & RMA rollback hooks) | **Best-in-Class** (built-in return-window points escrow) | **Best-in-Class** (multi-ledger escrow & partner clawbacks) | **Best-in-Class** (native TigerBeetle 2-phase `Pending -> Posted`) |
| **Line Proration & `ASC 606` Liability** | **Best-in-Class** (outputs exact line-item prorated discounts) | **Very Strong** (receipt line-level discount apportionment) | **Best-in-Class** (native `ASC 606` breakage & liability ledgers) | Exact 64-bit integer double-entry conservation |
| **Official Reference Pricing (`official_list_price`)** | Annual API volume & active campaign subscription | Enterprise platform + store/member volume tier | Annual enterprise org & member tier license | SessionM platform license + TigerBeetle cluster compute |

---

## 5. 🧪 `COGS*1.08` Floor, `PENDING` Escrow & Line Proration Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_retail_loyalty_665th_guide_policy` in `lab/webiq_commerce_demo.py` (modeling a `$500,000/quarter` exposure pool across viral sub-`COGS` coupon stacking, instant-points gift-card cash-out fraud, and unprorated threshold-filler returns; `provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$500,000` quarterly coupon-stacking, points cash-out, and filler-return arbitrage pool, enabling the `COGS*1.08` floor + `PENDING` escrow + `Hamilton` proration reduces net cost to `$280,000`, **saving `$220,000/quarter` (`-44.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks stacked discounts pushing net price below `Landed_COGS * 1.08` (`HTTP 422`), vetoes redeeming unvested points or unclawed RMA refunds (`HTTP 403`), and halts unprorated filler refunds (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (sub-`COGS*1.08` coupon stacking or campaign budget breach), `HTTP 403` (unvested points cash-out during return window or missing RMA points clawback), `HTTP 451` (unprorated threshold-filler return refund or missing `ASC 606` deferral), and `HTTP 409` (665th Bilingual SA Guide milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `RetailLoyalty665thGuidePolicyInput` contract and proration engine. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 leaked influencer codes, concurrent gift-card redemptions, and partial bundle returns, sub-cost checkouts and filler arbitrage remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | 3-bucket DAG check, `COGS*1.08` floor assertion, and `Hamilton` proration execute in P95 `< 0.5ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Omnichannel retailers, QSR chains, and marketplace promo engines; **Not for**: Non-promotional regulated utilities. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Enforce a 3-Bucket Exclusivity `DAG`, a per-SKU `Post_Promo_Net_Price >= Landed_COGS * 1.08` floor, and a global campaign budget circuit breaker**: Immunize checkout against viral sub-cost coupon stacking (preventing `HTTP 422`).
- [ ] **Hold newly earned points in `PENDING_ESCROW` until the return window expires and claw back spent points from RMA cash refunds**: Stop buy-redeem-return loyalty cash-out fraud (preventing `HTTP 403`).
- [ ] **Permanently prorate order-level discounts across line items via `Hamilton Largest-Remainder` math at checkout and defer `ASC 606` points liability**: Eliminate threshold-filler return arbitrage (preventing `HTTP 451`).
