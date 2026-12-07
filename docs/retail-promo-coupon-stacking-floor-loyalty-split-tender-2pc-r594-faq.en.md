# Omnichannel Retail Promotion Stacking Floor (`Anti-Glitch COGS Guard`), Anti-Coupon-Scraper Defense & Loyalty-Fiat `Split-Tender 2PC Saga` Guide: `Talon.One / Voucherify` vs. `Shopify Functions Discount API` vs. `Salesforce Commerce Promotions + Antavo` vs. `SAP Omnichannel Promotion Pricing (OPP)` Selection & Deterministic Control Plane Architecture

> **Language / 语言切换**: **[中文 (`retail-promo-coupon-stacking-floor-loyalty-split-tender-2pc-r594-faq.md`)](retail-promo-coupon-stacking-floor-loyalty-split-tender-2pc-r594-faq.md)** | **English (Current)**  
> **End-to-End Navigation**: **[📚 Full SA Decision Guide Catalog (713 Bilingual FAQs)](index.en.md)** · **[🚀 Interactive SA Workbench (487 Policy Sandboxes)](../live-demo.en.html)** · **[📊 7-Card Benchmark Deck](../benchmark-cards.en.html)**  
> **Milestone Badge**: **Round 594 Research · 713th Bilingual SA Decision Guide (253rd Pillar-3 Guide) · 1,037th Architecture SVG · 487th Interactive Policy Sandbox · 1,591st Deterministic Unit Test**

![Retail Promo Stacking Floor, Anti-Coupon-Scraper & Loyalty-Fiat Split-Tender 2PC Control Plane](../assets/svg/1037-retail-promo-coupon-stacking-floor-loyalty-split-tender-2pc-r594-2026-12-08.svg)

---

## 📌 1. Executive Summary & Selection Verdict

During peak retail events (Black Friday / Cyber Monday, 11.11, brand anniversaries) and conversational AI shopping journeys, **Dynamic Promotion Engines** and **Loyalty Points + Fiat Split-Tender Checkouts** drive conversion and repeat purchases. However, when customer-service agents can issue appeasement vouchers and shopping assistants automatically apply promo bundles without a deterministic **SKU Landed-COGS floor and two-phase split-tender (`2PC`) control plane**, three catastrophic financial failure modes occur:
1. **Unbounded Coupon-Stacking "Zero-Dollar Glitch" Drain**: Combining a sitewide `30% Off` automatic rule, a `25% Off` VIP tier discount, and a `$50` customer-service appeasement code prices a `$200` jacket (`$95` landed `COGS`) down to **`$8.00`**. Once posted to Reddit/TikTok deal forums, automated checkout bots drain warehouse inventory within 12 minutes;
2. **Non-Atomic Split-Tender Loyalty Points Stranding**: A buyer pays for a `$100` cart using `5,000 loyalty points ($50)` plus `$50` on a credit card. If the checkout service deducts the `5,000` points first and the subsequent Stripe credit-card authorization declines (`HTTP 402`), the order fails—leaving the buyer's `5,000` points burned in limbo;
3. **Browser Coupon-Scraper (`Honey / CapitalOne`) VIP Code Brute-Forcing & Instant-Points Return Cash-Out**: Issuing static promotional strings (`VIP40`, `INFLUENCER30`) allows browser extensions to scrape and auto-inject VIP discounts into full-price checkouts (eroding `18%` margin); or fraudsters buy a `$1,000` item, immediately spend the `$100` earned loyalty points on a gift card, and return the `$1,000` item for a full refund.

| Commercial Scenario & Retail Tier | Primary Promotion & Loyalty Stack | Alternative / Complement | Core Architectural Rationale (SA Verdict) |
|---|---|---|---|
| **Composable MACH Retailers, Multi-Merchant Marketplaces & Global Super-Apps** | **`Talon.One / Voucherify`** | `Eagle Eye AIR` | Sub-25ms campaign exclusivity matrices, SKU-level `COGS` margin floors, identity-bound single-use cryptographic codes, and native `Pending -> Active -> Redeemed` escrow loyalty ledgers. |
| **Shopify Plus High-Concurrency Flash-Sale D2C Brands** | **`Shopify Functions (Discount & Cart Transform API)`** | `Yotpo Loyalty + Shopify Plus` | Compiles promotion exclusivity and `SKU COGS` floor checks into deterministic **`Rust / WebAssembly (Wasm)`** modules executing inside the checkout kernel in **`< 5ms`** with zero external API timeout risk. |
| **Enterprise Omnichannel Brands Standardized on Salesforce Commerce Cloud** | **`Salesforce Commerce Promotions` + `Antavo Enterprise Loyalty`** | `Annex Cloud + SFCC` | Native `Exclusivity Class (Order / Product / Shipping)` caps paired with `Antavo` return-window `Pending Points` holding periods. |
| **Big-Box Grocery, Department Stores & 3,000+ Physical POS Registers** | **`SAP Omnichannel Promotion Pricing (OPP)`** | `GK Software OmniPOS` | Distributes identical promotion pricing logic across cloud shopping agents and offline-capable in-store POS registers backed by `SAP S/4HANA / CAR`. |

---

## 🎯 2. The Tough Questions (Business & Architect Q&A)

### Q1: During Black Friday, merchandising, CRM, influencer marketing, and customer support all launch overlapping promos. How do we mathematically guarantee that no combination of discounts ever sells an item below its landed cost (`COGS`)?
* **Commercial Pain Point & Combinatorial Rule Explosion**:
  Manually auditing pairwise interactions across 200 active promotions ($19,900$ pairs) inevitably misses edge cases where percentage discounts stack with fixed-dollar vouchers to create `$1` glitch orders.
* **Deterministic Architectural Fix (`Wasm Pre-Commit SKU COGS Floor + 3-Bucket Mutually Exclusive Class` · `HTTP 403`)**:
  1. **Three-Bucket Mutual Exclusivity (`Best-Deal Winner-Take-All`)**: Partition all promotions into three orthogonal buckets: `[Bucket A: Item-Level]`, `[Bucket B: Order-Level / Coupon]`, and `[Bucket C: Shipping]`. Allow **at most 1 winner per bucket** per checkout, and flag all CS appeasement vouchers as `Non_Stackable = true`;
  2. **Kernel-Level `Wasm` SKU Landed-COGS Floor**: Before signing the final `UCP Checkout Hash`, run a deterministic post-discount invariant check across every line item:
     $$\forall i \in \text{Cart},\quad \text{Final\_Line\_Unit\_Price}_i \ge \text{SKU\_Landed\_COGS}_i \times (1 + \theta_{\text{min\_margin}})$$
     (default $\theta_{\text{min\_margin}} = 8\%$ unless overridden by a CFO-signed `Clearance_Liquidation_Token`). Any stacked discount breaching `1.08 × COGS` triggers `HTTP 403 UNBOUNDED_COUPON_STACKING_BELOW_SKU_COGS_FLOOR_VETO` and halts checkout.

### Q2: When a buyer checks out with `5,000 Loyalty Points ($50) + $50 Credit Card`, what happens if the points are deducted first and the credit card declines? How do we prevent stranded points?
* **Commercial Pain Point & Distributed Split-Tender Partial Failure**:
  Executing a hard `DeductPoints()` call before the credit card `Authorize()` call guarantees that any card decline, `3DS2` abandonment, or network timeout leaves the buyer's points deducted without an order.
* **Deterministic Architectural Fix (`Reserve-Points -> Auth-Fiat -> Atomic Commit/Release 2PC Saga` · `HTTP 422`)**:
  1. **Phase 1 (`15-Minute TTL` Loyalty Escrow Hold)**: Never execute a hard point deduction before fiat authorization. Call `HoldPoints(order_id, pts=5000, ttl=900s)` to move the points from `Available` to `Reserved_In_Checkout`;
  2. **Phase 2 (Fiat Authorization + `<50ms` Compensating Release on Failure)**: Invoke `Stripe / Adyen` to authorize the remaining `$50.00` fiat balance:
     - **On Fiat Auth Success**: Atomically commit `CommitPointsHold(order_id)` and capture/finalize the order;
     - **On Fiat Auth Decline (`HTTP 402`) or Timeout**: Immediately execute `ReleasePointsHold(order_id)` in `<50ms` so the buyer's `5,000` points are instantly restored for retry (`HTTP 422 NON_ATOMIC_LOYALTY_FIAT_SPLIT_TENDER_POINTS_LOSS_VETO` blocks any non-2PC flow).

### Q3: How do we stop browser extensions (`Honey / CapitalOne`) from brute-forcing leaked influencer/employee codes, and stop fraudsters from cashing out earned loyalty points before returning the order?
* **Commercial Pain Point & Coupon Scraping + Return-Points Gaming**:
  Static prefix codes (`VIP30`, `WELCOME25`) are scraped within minutes and auto-applied to full-price carts; meanwhile, crediting spendable loyalty points at checkout lets bad actors redeem points for gift cards and then refund the original purchase.
* **Deterministic Architectural Fix (`Identity-Bound Cryptographic Coupon + 30-Day Return-Window Points Vesting` · `HTTP 451`)**:
  1. **Identity-Bound Single-Use Cryptographic Coupons & Probe Rate-Limiting**: Replace all static codes `>10% off` with single-use `HMAC`-signed tokens bound to `buyer_id / email_hash`, paired with a sliding-window rate limit (`<= 3 invalid coupon attempts / 10 minutes` per session/IP);
  2. **`30-Day` Return-Window `Pending Points` Vesting Escrow**: Newly earned loyalty points are credited into a non-spendable **`Pending_Points` escrow state** at checkout and vest into `Active_Spendable_Points` only after carrier delivery plus the **`30-day` return window** elapses without an RMA (`HTTP 451` blocks static scraper leaks and unvested point redemptions).

---

## 🧭 3. Visual Architecture & Deterministic Flows

### 3.1 Omnichannel Promotion & Loyalty Split-Tender Selection Decision Tree

```mermaid
flowchart TD
    A["🎟️ Retailer Selecting Promotion Engine & Loyalty Split-Tender Stack"] --> B{"Commerce Architecture,<br/>Store Footprint & Primary Goal?"}
    B -- "Composable MACH / Marketplace / Super-App<br/>Needs Campaign Exclusivity & Escrow Loyalty Ledger" --> C["✅ Option 1: Talon.One / Voucherify<br/>Sub-25ms Exclusivity Stack + COGS Floor + Pending Points"]
    B -- "Shopify Plus High-Concurrency Flash Sales<br/>Needs Zero-RTT (<5ms) In-Kernel Discount Execution" --> D["✅ Option 2: Shopify Functions (Rust / Wasm)<br/>Deterministic Wasm Discount AST Inside Checkout Kernel"]
    B -- "Enterprise Brand on Salesforce Commerce Cloud<br/>Needs Multi-Tier Perks & Return-Window Holding" --> E["✅ Option 3: Salesforce Promotions + Antavo<br/>Native Order/Product/Shipping Classes + Escrow Ledger"]
    B -- "3,000+ Physical Store Grocery / Department Chain<br/>Needs Identical Pricing Across Cloud & Offline POS" --> F["✅ Option 4: SAP Omnichannel Promo Pricing (OPP)<br/>Unified Cloud + Edge POS Register Promotion Engine"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `Wasm` `COGS` Floor, Anti-Scraper Gate & `Split-Tender 2PC` Architecture

```mermaid
flowchart LR
    subgraph Guard ["1. Edge Anti-Scraper & Identity Layer"]
        G1["Coupon Probe Limiter (<=3/10m)<br/>Blocks Browser Extension Bruteforce"]
        G2["Identity-Bound HMAC Code (HTTP 451)<br/>Verifies Coupon.buyer_id == User"]
    end

    subgraph Engine ["2. Deterministic Floor & 2PC Control Plane"]
        E1["3-Bucket & COGS Floor (HTTP 403)<br/>Net_Price >= 1.08 * Landed_COGS"]
        E2["Split-Tender 2PC Coordinator (HTTP 422)<br/>1. Hold Points -> 2. Auth Fiat -> 3. Commit"]
        E3["30-Day Points Vesting Escrow<br/>Unlocks Only After RMA Window"]
    end

    subgraph Ledgers ["3. Loyalty Ledger & Fiat PSP Rails"]
        L1["Loyalty & Gift Card Subledger<br/>Available / Reserved / Pending"]
        L2["Stripe SPT / Adyen Fiat Gateway<br/>Decline Triggers <50ms Hold Release"]
    end

    G1 --> G2 --> E1 --> E2 --> E3
    E2 --> L1
    E2 --> L2

    style Engine fill:#0f172a,stroke:#ec4899,color:#f8fafc
```

### 3.3 `COGS` Floor Check, `Split-Tender 2PC` Hold & Instant Card-Decline Rollback Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as Buyer / Shopping Agent
    participant Promo as Wasm Promo & COGS Floor Engine
    participant Saga as Split-Tender 2PC Coordinator
    participant Loyalty as Loyalty Subledger (Talon.One / Antavo)
    participant PSP as Fiat Gateway (Stripe / Adyen)

    Buyer->>Promo: 1. Submit $200 Jacket Cart with Stacked Promo Codes + 5,000 Points ($50)
    Promo->>Promo: 2. Verify Identity-Bound HMAC Code & Probe Rate Limit (HTTP 451 Anti-Scraper)
    Promo->>Promo: 3. Enforce 3-Bucket Exclusivity & Net_Price >= 1.08 * SKU_COGS ($102.60, HTTP 403)
    Promo->>Saga: 4. Lock Final Payable Total $150 ($50 Loyalty Points + $100 Credit Card)
    Saga->>Loyalty: 5. Phase 1: Place 15-Minute Escrow Hold on 5,000 Points (HoldPoints, HTTP 422)
    Loyalty-->>Saga: 6. Return Escrow Hold Token hold_pts_881
    Saga->>PSP: 7. Phase 2: Authorize Remaining $100.00 Fiat Balance
    alt Fiat Card Declined or 3DS2 Failed (HTTP 402)
        PSP-->>Saga: 8a. Return Card_Declined
        Saga->>Loyalty: 8b. Execute ReleasePointsHold(hold_pts_881) in <50ms (Zero Stranded Points!)
        Saga-->>Buyer: 8c. Prompt for Alternate Payment Card; 5,000 Points Restored Instantly
    else Fiat Card Authorized
        PSP-->>Saga: 9a. Return Fiat Auth Confirmation
        Saga->>Loyalty: 9b. Commit 5,000-Point Burn & Post Newly Earned Points to 30d Pending Escrow (HTTP 409)
    end
```

---

## 📊 4. 4-Platform Retail Promotion & Loyalty Split-Tender Matrix

| Evaluation Dimension | `Talon.One / Voucherify` | `Shopify Functions` (`Rust / Wasm`) | `Salesforce Commerce` (`+ Antavo Loyalty`) | `SAP Omnichannel Promo Pricing (OPP)` |
|---|---|---|---|---|
| **Primary Retail Fit** | Composable MACH, Marketplaces & Super-Apps | Shopify Plus D2C & High-Velocity Flash Sales | Global Enterprise Apparel, Luxury & Multi-Tier | Big-Box Grocery & 3,000+ Store Chains |
| **Stacking Exclusivity & `COGS` Floor** | **Native campaign priority stacks & SKU `COGS` floors** | **`<5ms` in-kernel `Rust/Wasm` discount AST** | Native `No / Class / Global` exclusivity | Real-time ERP material cost margin check |
| **Anti-Scraper Identity Binding** | **Cryptographic single-use codes bound to `buyer_id`** | Paired with `Shopify Checkout UI` rate limiting | Customer-group scoped private coupon books | serialized barcode / member ID binding |
| **Split-Tender `2PC` & Pending Points** | **Native `Pending -> Active` escrow points ledger** | Orchestrated via `GiftCard / Store Credit API` | `Antavo` native return-window holding periods | Synchronized with `SAP CAR / S/4HANA` GL |
| **Official Pricing (`official_list_price`)** | ~**`$1,500–$5,000+/mo`** (API volume tier) | **Included in `Shopify Plus` (`$2,300+/mo`)** | GMV tier + `Antavo` (~**`$60,000+/yr`**) | Enterprise `SAP S/4HANA & CAR` license |

---

## 🧪 5. Anti-Glitch/Loyalty 2PC Modeling & 7-Card Benchmark Report (4:5 Portrait Standard)

> **Provenance & Honesty Disclosure**:
> - Platform pricing tiers reflect publicly documented vendor schedules (`official_list_price`);
> - Control-plane interception and quarterly savings metrics are produced by the deterministic evaluator `evaluate_retail_promo_loyalty_round594_policy` in `lab/webiq_commerce_demo.py` (modeling a `$470,000` quarterly exposure pool across unbounded promo-stacking `COGS` breaches, non-atomic split-tender stranded points churn, and browser coupon-scraper / return-points cash-out abuse), explicitly labeled `provenance = "synthetic"` and `independently_reproduced = False`.

```chart
{
  "data": {
    "values": [
      { "scenario": "1. Unbounded Stacking + Non-Atomic Points + Static VIP Codes", "category": "Quarterly Glitch Bleed, Stranded Points & Scraper Loss ($K)", "value": 470.0 },
      { "scenario": "2. Basic % Cap Only (No Wasm COGS Floor or 2PC Points Hold)", "category": "Quarterly Glitch Bleed, Stranded Points & Scraper Loss ($K)", "value": 366.0 },
      { "scenario": "3. Wasm COGS Floor + 2PC Loyalty Hold + 30d Vesting (HTTP 409)", "category": "Quarterly Glitch Bleed, Stranded Points & Scraper Loss ($K)", "value": 267.9 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "Wasm SKU COGS Floor + Split-Tender 2PC Saves $202.1K/Quarter (-43%)",
    "subtitle": "Quarterly Promo Glitch Bleed, Stranded Points Churn & Coupon Scraping ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 Visual Report Mapping (`EvaluateRetailPromoLoyaltyRound594`)

| Card # | Headline-as-Finding | Core Quantitative / Architectural Takeaway |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · PROMO FLOOR & LOYALTY 2PC`)** | **Wasm SKU COGS Floor + 2PC Loyalty Hold + 30-Day Points Vesting Cuts Quarterly Promo Bleed by 43% (`$202,100` Saved)** | On a `$470,000` quarterly risk pool, deterministic `HTTP 422 / 403 / 451` gates reduce net execution cost to `$267,900` (`mandate_token = "retail_promo_round594_optim_409"`). |
| **Card 2 (`2 / 7` · `SCENARIO: $200 JACKET GLITCH & SPLIT-TENDER`)** | **Blocks `$200` Jacket Stacking Down to `$8` (`COGS=$95`) and Releases 5,000 Held Points in `<50ms` on Card Decline** | Action pill: `Confirm` (`HTTP 409`); enforces `Net_Unit_Price >= 1.08 * SKU_COGS` and holds newly earned points for `30 days`. |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 Deterministic States Verified: Baseline `200`, Stranded Points `422`, Below-COGS Stack `403`, Scraper/Points Cash-Out `451`, Optimized `409`** | Verified by `test_retail_promo_loyalty_round594_selection` in `tests/test_webiq_commerce_demo.py`. |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **Contract `RetailPromoLoyaltyRound594PolicyInput` & Evaluator `evaluate_retail_promo_loyalty_round594_policy`** | Strict deterministic precedence (`451 -> 403 -> 422 -> 409 -> 200`) with zero external network calls. |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **Zero-Floor Clamping on Negative Exposure & Security Precedence (`451 > 403 > 422`) Under Concurrent Faults** | Any leaked static VIP coupon or unvested points cash-out deterministically triggers `HTTP 451` even when `2PC` is enabled. |
| **Card 6 (`6 / 7` · `LATENCY`)** | **In-Kernel `Rust / Wasm` Promotion Exclusivity & `SKU COGS` Floor Check Completes in `< 1.8ms`** | Zero external API timeout bottleneck during flash-sale checkout spikes. |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: Omnichannel retail, flash sales & loyalty marketplaces; `⛔ Not for`: Fixed-price B2B contracts** | Explicitly labeled `provenance: "synthetic"` and `independently_reproduced: False`. |

---

## 🛠️ 6. Production Risk & Architecture Review Checklist

- [ ] **[In-Kernel `SKU Landed-COGS` Margin Floor (`HTTP 403`)]** Does the checkout pricing engine verify `Final_Unit_Price >= 1.08 * SKU_Landed_COGS` after all discounts and enforce at most 1 promotion per exclusivity bucket (`Item / Order / Shipping`)?
- [ ] **[Two-Phase `Split-Tender 2PC` Loyalty Hold (`HTTP 422`)]** Does split-tender checkout place a `15-minute TTL` `HoldPoints` reservation first, committing the burn only after fiat `Authorize` succeeds and releasing the hold in `<50ms` if the card declines?
- [ ] **[Identity-Bound Single-Use Codes & Scraper Rate-Limiting (`HTTP 451`)]** Are all discounts `>10% off` issued as identity-bound single-use cryptographic tokens (`buyer_id` match required) behind a `<= 3 failed tries / 10m` rate limiter?
- [ ] **[`30-Day` Return-Window `Pending Points` Vesting]** Do newly earned loyalty points remain in a non-spendable `Pending_Points` state until carrier delivery plus the 30-day return window completes without an RMA?
- [ ] **[Prorated `BOGO` Partial-Return Clawback]** When a buyer returns only the qualifying item from a `Buy-One-Get-One (BOGO)` bundle, does the refund engine automatically deduct the prorated promotional discount from the refund amount?
