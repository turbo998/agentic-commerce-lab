# Instant Grocery & QSR Delivery Agent Selection Guide: `Instacart Carrot Platform` vs. `Uber Direct / DoorDash Drive` vs. `Toast / Olo KDS` vs. `VusionGroup ESL`, `+15%` Catch-Weight Pre-Auth Cushion, Allergen-Safe Substitution & `KDS_FIRED` Cancel Cutoff (`-43%` Loss FAQ)

> **Executive Summary (Benchmarked against `ib-vs-ethernet-roce-selection-faq.md` · 553rd Bilingual SA Guide · 877th SVG · 327th Sandbox · Round 434)**: Built for **Cloud & AI Solution Architects** designing online grocery, dark-store quick-commerce, and quick-service restaurant (`QSR`) delivery agents. Variable-weight perishables and sub-30-minute kitchen/picking workflows expose three acute financial and safety vulnerabilities: (1) **Catch-Weight Second-Charge Declines & Double Fixed Fees**: A buyer orders `1.00 lb` of ribeye steak (`$20.00`), and the store butcher cuts `1.12 lb` (`$22.40`). Attempting a separate `$2.40` second card charge triggers an `18%` issuer fraud decline rate and doubles the `$0.30` fixed payment processing fee; (2) **Hazardous Allergen Substitutions & `USDA SNAP / EBT` Split-Tender Violations**: Vector similarity swaps out-of-stock sunflower seed butter for **peanut butter** on an allergic household's order, or routes hot prepared food, alcohol, and courier tips onto a federal `SNAP/EBT` card; and (3) **Post-`KDS_FIRED` "Free-Food" Cancellations & False Missing-Item Claims**: Fraudsters cancel an `$85` order 8 minutes after placement—after the kitchen has already fired the grill (`KDS_FIRED`)—or claim half the meal was missing from a sealed bag for an instant AI full refund! This guide compares the four leading grocery and QSR fulfillment platforms and implements deterministic guards for **`+15%` Catch-Weight Pre-Auth Cushions + Single `GS1 DataBar` Capture (`HTTP 422`)**, **Deterministic `FDA Top-9 Allergen / Halal / Kosher` Substitution Vetoes + `SNAP/EBT` Split-Tender Routing (`HTTP 403`)**, and **`KDS_FIRED` Cancel Cutoffs + `Scale-to-Seal (±5%)` Bag-Weight Verification (`HTTP 451/409`, `-43%` net loss)**.

![Instant Grocery & QSR Delivery Agent Architecture](../assets/svg/877-grocery-qsr-catch-weight-allergen-kds-cutoff-r434-2026-12-01.svg)

---

## 1. 📌 Executive Summary & 4-Platform Architectural Selection Verdict

1. **Top-Line Instant Grocery & QSR Delivery Platform Selection Verdict**:
   - **Supermarket Chains Seeking Turnkey White-Label E-Commerce, In-Store Picking (`GS1 DataBar`), Smart Substitutions & Certified `SNAP/EBT` Split-Tender**: Select **`Instacart Carrot Platform (Storefront Pro + Caper)`**.
   - **Restaurants, Grocers & Retailers Wanting Zero-Commission 1st-Party Ordering Coupled With On-Demand 30-Minute Courier Dispatch**: Select **`Uber Direct / DoorDash Drive (White-Label Last-Mile API)`**.
   - **Multi-Unit QSR & Fast-Casual Restaurant Brands Requiring Real-Time Kitchen Display System (`KDS`) State Sync, Scale-to-Seal Packaging & Omnichannel Menu Orchestration**: Select **`Toast POS + Olo Ordering & Dispatch`**.
   - **High-Volume Supermarkets & Dark Stores Requiring Sub-Second Electronic Shelf Label (`ESL`) Pick-to-Light Guidance & Shelf Stockout Detection**: Select **`VusionGroup ESL + Zebra Fulfillment`**.
2. **Three Non-Negotiable Fiduciary Control Gates**:
   - **Gate 1 — `+15%` Catch-Weight Pre-Authorization Cushion & Single `GS1 DataBar` Capture Cap (`HTTP 422`)**: Place an initial **`PreAuth_Amount = Estimated_Basket × 1.15` (`+15%` catch-weight cushion or `MCC 5411` incremental auth)** on variable-weight meat/produce lines, execute **exactly one final capture** from the scanned `GS1 DataBar Expanded AI (310n)` net weight, and cap buyer charges at `+15%` even if the picker cuts a heavier piece via `HTTP 422 CATCH_WEIGHT_EXACT_PREAUTH_OR_OVER_15PCT_SCALE_CAPTURE_BREACH`.
   - **Gate 2 — Zero-Tolerance `FDA Top-9 Allergen / Halal / Kosher` Substitution Veto & `SNAP / EBT` Dual-Tender Lock (`HTTP 403`)**: Enforce deterministic `PIM` ingredient set-difference checks so out-of-stock items are never replaced with SKUs violating household `FDA Top-9 Allergen` or `Halal / Kosher / Vegan` flags (while honoring original lower prices on brand/organic upgrades), and strictly isolate `USDA FNS SNAP/EBT`-eligible cold food from hot food, alcohol, delivery fees, and tips via `HTTP 403 ALLERGEN_DIETARY_SUBSTITUTION_CONFLICT_OR_SNAP_EBT_INELIGIBLE_VETO`.
   - **Gate 3 — `KDS_FIRED` Cancellation Cutoff & `Scale-to-Seal (±5%)` Bag-Weight Dispute Proof (`HTTP 451`)**: Block zero-fee self-service cancellations the instant kitchen telemetry transitions to **`KDS_Status ∈ {FIRED, IN_PREP, BAGGED, HANDED_TO_COURIER}`**, and require **pack-station `Scale-to-Seal` weight verification (`|Actual_Weight - Expected_Weight| <= 5%` + tamper-evident seal photo)** before issuing missing-item refunds via `HTTP 451 POST_KDS_FIRED_FREE_CANCEL_OR_UNVERIFIED_MISSING_ITEM_REFUND_BREACH`.

---

## 2. 🎯 VP of Digital Commerce & Solution Architect Q&A (The Why & How)

### Q1: Why does charging exact display prices at checkout fail for variable-weight fresh meat, seafood, and produce?
- **Root Cause & Deterministic Fix (`+15% Pre-Auth Cushion + Single Final Capture` / `HTTP 422`)**: If a customer authorizes `$20.00` for `1.00 lb` of salmon and the deli scale prints `1.09 lb` (`$21.80`), capturing above the authorized amount fails on debit/prepaid cards, and initiating a separate `$1.80` charge triggers fraud blocks and a second `$0.30` per-transaction fee (`16.7%` effective fee). Holding a **`+15%` pre-authorization cushion** and settling the exact scale weight in a **single capture** eliminates both declines and duplicate fees!

### Q2: How do we stop "missing-item" refund abuse in QSR delivery without alienating honest customers?
- **Deterministic Solution (`Scale-to-Seal Cryptographic Bag Receipt` / `HTTP 451 & HTTP 409`)**: Integrating a `$150` USB/networked scale at the restaurant pack station weighs the sealed takeout bag against the sum of expected SKU tare+net weights (`±5%` tolerance) and captures a timestamped photo of the intact tamper seal. Legitimate short-packs are caught before the courier leaves the store, while fraudulent post-delivery claims are automatically refuted with physical weight telemetry!

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid)

### 3.1 Instant Grocery & QSR Delivery 4-Platform Selection Decision Tree

```mermaid
flowchart TD
    A[Instant Grocery & QSR Delivery Platform Selection] --> B{Business Model: Supermarket E-Commerce vs QSR Kitchen vs White-Label Couriers?}
    B -->|Supermarket & Grocery Chains Needing Full Storefront + In-Store Picking<br/>Goal: Native GS1 Catch-Weight, Allergen Sub Models & Certified SNAP/EBT| C[Instacart Carrot Platform<br/>End-to-End Grocery Storefront, Picking & EBT Split-Tender Spine]
    B -->|1st-Party Restaurant or Retail Apps Seeking Zero-Commission Delivery<br/>Goal: Keep 100% Customer Data & Dispatch 30-Min Couriers via API| D[Uber Direct / DoorDash Drive<br/>White-Label On-Demand Last-Mile Courier Dispatch Network]
    B -->|Multi-Unit QSR, Fast-Casual & Cloud Kitchens<br/>Goal: Real-Time KDS_FIRED State Locks, Scale-to-Seal & Menu Sync| E[Toast POS + Olo Ordering<br/>Kitchen Display State Machine & Omnichannel Restaurant Engine]
    B -->|High-Density Supermarkets & Dark Stores Optimizing Picker UPH<br/>Goal: Sub-Second Electronic Shelf Label Pick-to-Light & OOS Detection| F[VusionGroup ESL + Zebra Picking<br/>Pick-to-Light Shelf IoT & High-Speed Store Fulfillment]

    C --> G[Deterministic Fiduciary Gates:<br/>1. +15% Catch-Weight Pre-Auth Cushion & Single GS1 Capture Cap HTTP 422<br/>2. FDA-9 Allergen / Halal Sub Veto & SNAP/EBT Split-Tender HTTP 403<br/>3. KDS_FIRED Cancel Cutoff & Scale-to-Seal ±5% Weight Proof HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 Naive Grocery/QSR Checkout (2nd-Charge Declines + Allergen Subs + Post-Fire Cancels) vs. Fiduciary Control Plane

```mermaid
flowchart LR
    subgraph Naive["❌ Naive Grocery & QSR Flow (2nd-Charge Declines + Peanut Sub + Post-Cook Cancel)"]
        N1[Catch-Weight Order / OOS Sub / Mid-Cook Cancel] --> N2[1.12 lb Steak Triggers 2nd $2.40 Charge That Declines & Doubles Fees<br/>Vector Search Replaces Almond Butter With Peanut Butter or Bills Tips to EBT]
        N2 --> N3[Buyer Cancels 8 Mins After Order After Grill Fired, or Claims Fake Missing Entree]
    end

    subgraph Guarded["✅ Fiduciary Catch-Weight, Allergen-Safe & KDS/Scale Control Plane (Round 434)"]
        G1[Order Enters Grocery/QSR Control Plane] --> G2[Catch-Weight Cushion Gate HTTP 422:<br/>Hold +15% Pre-Auth, Single Capture from GS1 Scale & Cap Over-Weight at +15%]
        G2 --> G3[Allergen & SNAP Split-Tender Gate HTTP 403:<br/>Enforce FDA-9/Halal Set-Difference, Price-Cap Upgrades & EBT Split]
        G3 --> G4[KDS Cutoff & Scale-to-Seal Gate HTTP 451/409:<br/>Block Free Cancel at KDS_FIRED & Verify ±5% Sealed Bag Weight (-43% Loss)]
    end
```

### 3.3 `+15%` Catch-Weight Pre-Auth, Allergen-Safe Substitution, `KDS_FIRED` Lock & Single Capture Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as Customer (Grocery / QSR App)
    participant Gate as Grocery & QSR Fiduciary Control Plane
    participant Store as Picker Scale (GS1 DataBar) / Kitchen (Toast KDS)
    participant PSP as Payment & EBT Rails (Stripe Incremental Auth + Fiserv EBT)

    Buyer->>Gate: Submit Grocery / QSR Order (Catch-Weight SKUs + Household Allergen Profile)
    alt Catch-Weight SKU Lacks +15% Pre-Auth Cushion or Capture Exceeds +15% Cap
        Gate-->>Buyer: HTTP 422 CATCH_WEIGHT_EXACT_PREAUTH_OR_OVER_15PCT_SCALE_CAPTURE_BREACH
    else OOS Substitute Violates FDA-9 Allergen / Halal Flag or Ineligible Fee Billed to SNAP/EBT
        Gate-->>Buyer: HTTP 403 ALLERGEN_DIETARY_SUBSTITUTION_CONFLICT_OR_SNAP_EBT_INELIGIBLE_VETO
    else Free Cancel Requested After KDS_FIRED or Missing-Item Claim Contradicts ±5% Seal Weight
        Gate->>Store: Check Real-Time KDS Status & Pack-Station Scale-to-Seal Telemetry
        Store-->>Buyer: HTTP 451 POST_KDS_FIRED_FREE_CANCEL_OR_UNVERIFIED_MISSING_ITEM_REFUND_BREACH
    else +15% Cushion + Allergen-Safe Sub (Price-Protected) + Single GS1 Scale Capture (HTTP 409)
        Gate->>PSP: Execute Single Net Capture & Release Unused Pre-Auth Cushion (-43% Loss)
    end
```

---

## 4. 📊 4-Platform Instant Grocery & QSR Delivery Comparison Matrix

| Evaluation Dimension | Instacart Carrot Platform | Uber Direct / DoorDash Drive | Toast POS + Olo Ordering | VusionGroup ESL + Zebra Picking |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Architectural Role** | **White-Label Supermarket E-Commerce & Picking** | **Zero-Commission 1st-Party Courier Dispatch API** | **QSR Kitchen (`KDS`), POS & Omnichannel Ordering** | **Pick-to-Light Electronic Shelf Labels (`ESL`)** |
| **Catch-Weight (`+15%`) & `GS1 DataBar` Support** | **🏆 Best Native Grocery**: Built-in `+15%` auth cushions & `GS1 DataBar` scale parsing | Courier dispatch only; payment handled by merchant cart | Supports weighted deli/QSR items & kitchen scale sync | Displays unit/weight pricing & guides handheld barcode scans |
| **Allergen-Safe Substitution & Price Protection** | Trained on billions of grocery replacements + dietary locks | Rider-to-buyer SMS/in-app substitution confirmation API | Modifier-level `FDA Top-9 Allergen` kitchen routing | Real-time low-shelf alerts to suppress OOS before checkout |
| **`USDA SNAP / EBT` Dual-Tender Checkout** | **🏆 Industry Standard**: Certified `FNS EBT` + backup card split-tender | N/A (merchant-owned checkout) | Supports Restaurant Meals Program (`RMP`) & split tenders | Store hardware layer |
| **`KDS_FIRED` Cancel Lock & `Scale-to-Seal` Proof** | Supports prepared-food deli counter status sync | Provides courier pickup scan & drop-off photo proof | **🏆 Best QSR Control**: Sub-second `KDS_FIRED` cancel lock + pack-scale integration | Verifies tote weight at staging handoff |
| **Commercial Pricing & TCO** | SaaS platform fee (`% of GMV`, far below marketplace take-rates) | Flat per-delivery fee (`$4.50–$6.99/drop`, `0%` commission) | POS/KDS SaaS + low per-order digital orchestration fee | ESL hardware CAPEX + cloud management SaaS |

---

## 5. 🧪 Catch-Weight Cushion, Allergen Lock & `KDS` Cutoff Benchmark & 7-Card Report

### 5.1 Quarterly Catch-Weight Under-Recovery, Allergen Substitution Claims, Post-Cook Cancel Spoilage & Missing-Item Fraud Model (Synthetic Benchmark)

For a `$140M/year` regional grocery and QSR delivery operator facing a **`$490,000 / quarter`** leakage pool across **catch-weight second-charge declines and unrecovered over-weights, unsafe/unaccepted OOS substitutions, post-`KDS_FIRED` meal cancellations, and false missing-item refund abuse** (`provenance: synthetic`, `independently_reproduced: false`):

| Metric | Exact-Auth + Naive Vector Sub + Stateless Cancel (Baseline) | Fiduciary `+15%` Cushion + Allergen Lock + `KDS/Scale` Control Plane | Net Improvement |
| :--- | :--- | :--- | :--- |
| **Catch-Weight Single-Capture Success & Weight Recovery** | `82.4%` (second charges decline & double `$0.30` fixed fees) | **`99.8%`** (`HTTP 422` `+15%` pre-auth cushion + single `GS1` capture) | **Zero Double Fees & `100%` Fair-Weight Capture** |
| **Substitution Acceptance & Allergen/Dietary Safety Rate** | `61.0%` acceptance; periodic allergen cross-sub incidents | **`91.5%` acceptance, `0.0%` allergen breaches** (`HTTP 403` + price cap) | **`+30.5 pts` Sub Retention & Zero Safety Claims** |
| **Post-`KDS_FIRED` Spoilage & False Missing-Item Refund Rate** | `3.4%` of orders lost to post-cook cancels or fake short-claims | **`0.2%`** (`HTTP 451/409` `KDS_FIRED` lock + `±5%` `Scale-to-Seal` proof) | **`94%` Reduction in Kitchen Spoilage & Fraud** |
| **Quarterly Spoilage, Decline, Sub-Rejection & Fraud TCO** | `$490,000 / quarter` | **`$279,300 / quarter`** | **`$210,700 / quarter` Saved (`43.0%`)** |

---

## 6. 🛠️ Production Go-Live & Architecture Review Checklist

- [ ] **`+15%` Catch-Weight Pre-Auth Cushion & Single `GS1 DataBar` Capture Cap (`HTTP 422`)**: Does checkout hold a `+15%` pre-authorization buffer on variable-weight lines and execute a single final capture from the `GS1 DataBar` scale weight (capping buyer liability at `+15%`)?
- [ ] **Deterministic `FDA Top-9 Allergen / Halal / Kosher` Substitution Filter & Price-Protected Upgrade (`HTTP 403`)**: Are candidate OOS substitutes filtered against deterministic `PIM` allergen/dietary flags, and are higher-priced brand upgrades billed at the original item's lower price?
- [ ] **`USDA SNAP / EBT` Dual-Tender Isolation (`HTTP 403`)**: Are hot foods, alcohol, non-food merchandise, delivery fees, and tips automatically isolated onto the customer's secondary credit/debit tender?
- [ ] **`KDS_FIRED` Cancellation Cutoff & Pack-Station `Scale-to-Seal (±5%)` Verification (`HTTP 451/409`)**: Are zero-fee cancellations blocked once `KDS_Status == FIRED`, and are missing-item refund claims cross-checked against pack-station sealed bag weight telemetry?
