# 🏆 Omnichannel Retail Distributed Order Management (`DOM`), `BOPIS / Curbside Pickup` & `Ship-from-Store (SFS)` Agent Selection: `Manhattan Active Omni` vs. `Fluent Commerce` vs. `Blue Yonder Luminate` vs. `Shopify POS + Narvar` Architecture Guide (🏆 Historic 950th SVG & 400th Enterprise Policy Sandbox Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing real-time Omnichannel Available-to-Promise (`ATP`), Buy-Online-Pickup-In-Store (`BOPIS`), Ship-from-Store (`SFS`), and Buy-Online-Return-In-Store (`BORIS`) orchestration engines
> - **Core Scenarios**: Selling the last 2 open sales-floor display units on `BOPIS` while an in-store customer is already carrying them to the fitting room (**`22%` short-pick cancellation rate**), capturing credit card funds at online checkout instead of pickup scan (losing `2.9%` non-refundable acquiring MDR on the `14%` of `BOPIS` orders never collected) or letting a fraud mule pick up a `$1,200` phone using a forwarded static email QR screenshot, and splitting an `$80` 5-item order across 5 separate retail stores (`$45` UPS split-shipping loss)
> - **Milestone Badge**: **🏆 Historic 950th Vector Architecture Diagram (SVG #950) & Historic 400th Interactive Enterprise Policy Sandbox Dual Major Milestone (Round 507 · #626 · Test #1,504)**
> - **Language / 双语版本**: [**English (Current)**](omnichannel-dom-bopis-ship-from-store-950th-svg-400th-sandbox-faq.en.md) | [**中文 (`omnichannel-dom-bopis-ship-from-store-950th-svg-400th-sandbox-faq.md`)**](omnichannel-dom-bopis-ship-from-store-950th-svg-400th-sandbox-faq.md)

![Omnichannel Retail DOM, BOPIS & Ship-from-Store Architecture](../assets/svg/950-omnichannel-dom-bopis-sfs-950th-svg-400th-sandbox-2026-12-05.svg)

---

## 1. 📌 Executive Summary

Turning 500 brick-and-mortar retail stores into micro-fulfillment hubs requires a deterministic **Distributed Order Management (`DOM`)** control plane. Exposing raw store ERP inventory counts directly to online AI shopping agents triggers three operational failures:
1. **`22%` Open Sales-Floor Short-Pick Cancellations (`Phantom Inventory`)**: Unlike access-controlled distribution centers (`DCs`), open retail sales floors suffer from in-store shoppers holding items in baskets, fitting-room pileups, and shrinkage. Promising the last `1–2` open sales-floor units for `BOPIS` results in a `22%` associate short-pick rate, forcing order cancellations after the buyer has already driven to the store;
2. **Uncollected `BOPIS` Acquiring Fee Bleed & Static Email QR Mule Fraud**: Approximately `10%–14%` of `BOPIS` orders are never picked up within the 5-day hold window. Capturing payment at online checkout instead of store pickup scan forfeits `2.9% + $0.30` in non-refundable card processing fees upon refund; meanwhile, static barcode emails allow CNP fraudsters to forward screenshots to local mules for curbside pickup;
3. **5-Store Split-Shipment Margin Wipeout & `BORIS` Store Commission Penalties**: Naive sourcing algorithms split a 5-item `$80` order across 5 stores (`$45` in parcel freight), turning the order margin-negative; meanwhile, deducting **Buy-Online-Return-In-Store (`BORIS`)** refunds from the receiving store's daily POS sales quota incentivizes store associates to refuse online returns or hoard popular stock.

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Tier-1 Global Retailers (`500+` Stores, Unified POS, Store Fulfillment & `MILP` Profit Optimization)**: Choose **`Manhattan Active Omni`**;
- **Composable `MACH` Enterprises Needing Sub-Second Global `ATP` & Zone-Segmented Virtual Pools**: Choose **`Fluent Commerce`**;
- **Fashion & Seasonal Retail Needing AI Demand Forecasting & Markdown-Avoidance Sourcing**: Choose **`Blue Yonder Luminate Commerce`**;
- **High-Growth D2C Brands Scaling to `10–150` Stores (`BOPIS`, Curbside & `BORIS`)**: Choose **`Shopify POS Pro + Narvar`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we separate high-confidence backroom RFID stock from volatile sales-floor display stock to push `BOPIS` short-pick rates below `0.8%`?
- **Root Cause**: Treating enclosed backroom stock and open sales-floor units as a single undifferentiated quantity.
- **Deterministic Architectural Redline (`HTTP 422 UNBUFFERED_OPEN_SALES_FLOOR_STOCK_PROMISED_AS_BOPIS_ATP_BREACH`)**:
  1. **Zone-Segmented `ATP` Formula (`Backroom UHF-RFID [Buffer = 0]` vs. `Open Sales Floor [Buffer >= 3]`)**:
     $$\text{BOPIS\_ATP} = \text{Backroom\_RFID\_Qty} + \max\left(0, \text{Open\_Sales\_Floor\_Qty} - \text{Safety\_Buffer}_{\ge 3}\right)$$
     Block (`HTTP 422`) any `BOPIS` promise relying on `< 3` open sales-floor units when backroom `RFID` stock is zero;
  2. **Instant `<1s` Short-Pick Zero-Out & Sister-Store Re-Sourcing**: If a store associate flags a short-pick, immediately zero out that store's online `ATP` for the SKU, trigger a cycle-count task, and silently re-route `Ship-from-Store` fulfillment to the next optimal node.

### Q2: How do we eliminate the 2.9% processing fee loss on uncollected `BOPIS` orders while stopping curbside pickup mules?
- **Root Cause**: Capturing card funds at checkout instead of handover and issuing static pickup barcodes via email.
- **Deterministic Architectural Redline (`HTTP 403 PRE_PICKUP_PAYMENT_CAPTURE_OR_STATIC_EMAIL_PICKUP_QR_VETO`)**:
  1. **`Capture-on-Pickup` (`Pre-Auth Hold` -> `Scan Capture` / `Day-5 ISO 8583 0420 Void`)**: Place only an authorization hold at online checkout; execute `Capture` at the exact moment the store associate scans the customer's pickup pass, or fire an automated **`ISO 8583 0420 Reversal`** on Day 5 if uncollected (`$0.00` MDR loss);
  2. **Hardware-Bound `30-Second` Rotating `RFC 6238 TOTP` Pickup Pass**: Veto (`HTTP 403`) static email QR codes; require an in-app `30s TOTP` rotating code (plus government ID verification on orders `> $300`).

### Q3: How do we prevent split shipments from destroying order margin and align store associate incentives on `BORIS` returns?
- **Root Cause**: Sourcing algorithms that optimize solely for fulfillment speed and accounting rules that penalize physical stores for online returns.
- **Deterministic Architectural Redline (`HTTP 451 EXCESSIVE_SPLIT_SHIPMENTS_OR_BORIS_STORE_COMMISSION_PENALTY_BREACH`)**:
  1. **Profit-Aware Split-Parcel Cap (`Max_Splits <= 2` & `Post_Split_Net_Margin >= $5.00`)**: Reject (`HTTP 451`) any `Ship-from-Store` allocation that splits an order into `> 2` parcels or pushes net contribution margin below `$5.00`;
  2. **Store P&L Shield on `BORIS` Returns (`E-Commerce GL Isolation`)**: Book 100% of `BORIS` return contra-revenue against the digital e-commerce P&L (`$0.00` deduction from store associate commission quotas) and credit the store a `$2.00` restocking handling credit (`HTTP 451` if store P&L is penalized).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + `DOM` Control Plane + `Capture-on-Pickup` Sequence)

### 3.1 Omnichannel `DOM` Platform Selection Decision Tree
```mermaid
flowchart TD
    A[Omnichannel DOM & Store Fulfillment Platform Selection] --> B{Store Footprint & Supply-Chain Architecture?}
    B -->|Tier-1 Global Retail (500+ Stores + Enterprise WMS)<br/>Needs unified POS, store picking & MILP profit optimization| C["Manhattan Active Omni<br/>(Unified cloud-native OMS + POS + store fulfillment)"]
    B -->|Composable MACH Retailers & Multi-Brand Groups<br/>Needs sub-second global ATP & zone-segmented virtual pools| D["Fluent Commerce<br/>(Event-driven DOM + backroom vs. sales-floor buffer rules)"]
    B -->|Fashion, Apparel & Seasonal Retailers<br/>Needs AI demand forecasting & markdown-avoidance sourcing| E["Blue Yonder Luminate Commerce<br/>(Routes SFS orders to high-markdown-risk stores first)"]
    B -->|D2C Brands Scaling to 10–150 Physical Stores<br/>Needs rapid BOPIS, Curbside & BORIS deployment| F["Shopify POS Pro + Narvar Curbside / BORIS<br/>(Turnkey store pickup routing & BORIS restocking)"]
```

### 3.2 End-to-End Zone `ATP`, `Capture-on-Pickup` & `<=2` Split-Parcel Control Plane
```mermaid
flowchart LR
    subgraph Ingress["Omnichannel BOPIS / SFS / BORIS Requests"]
        O1["BOPIS Same-Day Pickup / Ship-from-Store"]
        O2["BORIS In-Store Return of Online Order"]
    end

    subgraph ControlPlane["Deterministic Omnichannel DOM Control Plane"]
        G1["Gate 1: Backroom RFID (Buffer=0) vs Floor (Buffer>=3)<br/>Block promising <3 open-floor display units (HTTP 422)"]
        G2["Gate 2: Capture-on-Pickup & 30s TOTP QR Gate<br/>Day-5 0420 void ($0 MDR) + block static QR mules (HTTP 403)"]
        G3["Gate 3: <=2 Split-Parcel Cap & BORIS P&L Shield<br/>Enforce >=$5 net margin + 0 store quota penalty (HTTP 451)"]
    end

    subgraph Execution["High-Margin Store Fulfillment Network"]
        S1[<0.8% Short-Pick Rate + $0 Uncollected MDR + 0 Return Friction]
    end

    O1 & O2 --> G1 --> G2 --> G3 -->|HTTP 409/200 Historic 400th Sandbox Seal| S1
```

### 3.3 Zone-Segmented `RFID ATP`, `30s TOTP` Handover & `Capture-on-Pickup` Sequence
```mermaid
sequenceDiagram
    autonumber
    participant B as Buyer (Brand Mobile App)
    participant G as Omnichannel DOM Control Plane
    participant INV as Zone ATP Engine (Backroom RFID vs. Floor)
    participant POS as Store Associate PDA / POS & PSP

    B->>G: 1. Request same-day BOPIS for $220 sneakers at Flagship Store #12
    G->>INV: 2. Check Zone ATP: Sales Floor = 2 (< Buffer 3), Backroom RFID = 4 -> Allocate 1 from Backroom RFID!
    G->>POS: 3. Place Pre-Auth Hold for $220 (block premature Capture to prevent HTTP 403!) & dispatch pick task
    POS-->>G: 4. Associate scans backroom RFID tag & stages parcel in BOPIS locker in 15m
    Note over B,POS: Path A (Picked Up): Buyer presents 30s rotating TOTP QR -> Scan triggers instant Capture (HTTP 409)
    Note over B,POS: Path B (Uncollected Day 5): Fire automatic ISO 8583 0420 reversal & restock ($0 MDR fee lost!)
```

---

## 4. 📊 4-Platform Omnichannel Distributed Order Management (`DOM`) Matrix

| Evaluation Dimension | `Manhattan Active Omni` | `Fluent Commerce` | `Blue Yonder Luminate` | `Shopify POS + Narvar` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Tier-1 global omnichannel OMS, POS & store fulfillment | Cloud-native composable (`MACH`) global `ATP` & custom rules | AI demand-forecasting & markdown-avoidance store sourcing | D2C brands expanding to `10–150` physical retail stores |
| **Backroom `RFID` vs. Floor Buffers** | **Best-in-Class** (native sub-location inventory buckets & RFID) | **Best-in-Class** (sub-second virtual pools with zone buffers) | **Best-in-Class** (confidence-weighted store inventory buffers) | Store-level safety stock rules |
| **Profit & Markdown `MILP` Sourcing** | **Best-in-Class** (balances freight, splits, labor capacity & SLA) | **Best-in-Class** (customizable multi-step sourcing workflows) | **Best-in-Class** (drains overstocked stores before markdown season) | Proximity & stock-completeness routing |
| **`Capture-on-Pickup` & `BORIS` GL** | Native pickup-triggered settlement & cross-channel return GL | Event-driven state hooks for pre-auth/capture/void | Deep enterprise ERP financial & inventory integration | Manual capture workflows + Narvar BORIS routing |
| **Reference Pricing (`official_list_price`)** | Enterprise annual cloud subscription | Order-volume tiered annual license | Enterprise supply-chain suite contract | `Shopify Plus ($2,300+/mo)` + `$89/mo/store POS Pro` |

---

## 5. 🧪 Historic 950th SVG & 400th Sandbox: Omnichannel `DOM` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_omnichannel_dom_400th_sandbox_policy` in `lab/webiq_commerce_demo.py` modeling a `$510,000/quarter` sales-floor short-pick cancellation, uncollected `BOPIS` MDR bleed, static-QR mule pickup, 5-store split-shipment freight loss, and `BORIS` associate rejection risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$510,000/quarter` short-pick, uncollected MDR, split-freight, and `BORIS` friction risk pool, enforcing Zone `RFID` Buffers + `Capture-on-Pickup / 30s TOTP` + `<=2` Split Caps + `BORIS` P&L Shields cuts net loss to `$290,700`, **saving `$219,300/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks promising `<3` open sales-floor units as `BOPIS` ATP (`HTTP 422`), vetoes pre-pickup card capture or static email QR codes (`HTTP 403`), and halts `>2`-store split shipments (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (unbuffered open sales-floor `<3` units promised as `BOPIS` ATP), `HTTP 403` (pre-pickup payment capture or static email QR without `30s TOTP`), `HTTP 451` (`>2` split shipments or `BORIS` return deducted from store associate quota), and `HTTP 409` (Historic 950th SVG & 400th Sandbox dual milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `OmnichannelDom400thSandboxPolicyInput` and the zone-segmented `ATP` equation. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `< 0.8%` `BOPIS` short-pick rate and `$0.00` uncollected MDR waste across 100 peak-traffic store fulfillment simulations. |
| **Card 6** | `6/7 · LATENCY` | Zone `ATP` lookup, `TOTP` verification, and `<=2`-node split optimization complete in `< 1.1ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All omnichannel retailers operating `BOPIS`, Curbside, `Ship-from-Store`, and `BORIS`; **Not for**: Digital-only SaaS with zero physical stores. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Segregate Enclosed Backroom `UHF-RFID` (`Buffer = 0`) from Open Sales-Floor Stock (`Buffer >= 3`)**: Never promise the last 1–2 open display units for online `BOPIS` pickup (`HTTP 422`).
- [ ] **Enforce `Capture-on-Pickup` (`Day-5 ISO 8583 0420` Void) & `30s RFC 6238 TOTP` Pickup QR**: Eliminate non-refundable MDR loss on uncollected orders and block screenshot pickup mules (`HTTP 403`).
- [ ] **Cap `Ship-from-Store` at `<= 2 Parcels` (`Margin >= $5`) & Shield Store P&L on `BORIS` Returns**: Prevent split-freight margin wipeout and store associate return refusals (`HTTP 451`).
