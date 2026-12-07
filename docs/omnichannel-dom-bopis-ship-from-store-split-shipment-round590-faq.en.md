# 🏆 Round 590 Major Milestone: Omnichannel Distributed Order Management (`DOM`), `BOPIS` Phantom-Inventory Protection & `Ship-from-Store (SFS)` Split-Shipment Margin Control Guide: `Manhattan Active Omni` vs. `IBM Sterling Order Management` vs. `Salesforce Order Management` vs. `Fluent Commerce + Shopify POS` Selection & Deterministic Control Plane Architecture

> **Language / 语言切换**: **[中文 (`omnichannel-dom-bopis-ship-from-store-split-shipment-round590-faq.md`)](omnichannel-dom-bopis-ship-from-store-split-shipment-round590-faq.md)** | **English (Current)**  
> **End-to-End Navigation**: **[📚 Full SA Decision Guide Catalog (709 Bilingual FAQs)](index.en.md)** · **[🚀 Interactive SA Workbench (483 Policy Sandboxes)](../live-demo.en.html)** · **[📊 7-Card Benchmark Deck](../benchmark-cards.en.html)**  
> **Milestone Badge**: **🏆 Round 590 Major Milestone · 709th Bilingual SA Decision Guide (252nd Pillar-3 Guide) · 1,033rd Architecture SVG · 483rd Interactive Policy Sandbox · 1,587th Deterministic Unit Test**

![Omnichannel DOM, BOPIS Phantom-ATP & Ship-from-Store Control Plane](../assets/svg/1033-omnichannel-dom-bopis-ship-from-store-split-shipment-round590-2026-12-08.svg)

---

## 📌 1. Executive Summary & Selection Verdict

In omnichannel retail (apparel, footwear, beauty, department stores, consumer electronics), **Buy Online, Pick Up In Store (`BOPIS`)** and **Ship-from-Store (`SFS`)** now account for **`30%–48%`** of digital order volume. However, when AI shopping assistants promise "In stock for 2-hour pickup at your local store" or route multi-item carts across retail locations using raw POS inventory counts and greedy distance rules, three fatal fulfillment failures emerge:
1. **Last-Unit Store Phantom Inventory (`38%` Short-Pick Cancellation Rate)**: While automated Distribution Centers (`DCs`) maintain `99.8%` inventory accuracy, physical retail stores suffer from walk-in shoppers holding items in fitting rooms, misplaced stock, damaged floor samples, and unrecorded theft (`Shrinkage`). When store POS shows `On_Hand = 1`, store associates fail to find the item **`35%–42%`** of the time—causing walk-in `BOPIS` cancellations after the buyer has already driven to the store;
2. **Unbounded `Ship-from-Store (SFS)` Split-Shipment Margin Bleed**: A buyer checks out a `$65` free-shipping cart (`$26` gross margin) containing 4 T-shirts. Because no single store holds all 4 items, a naive DOM splits the order into 4 separate parcels shipped from 4 stores across different carrier zones (`4 × $9.20 = $36.80` parcel fee + 4 store pick-and-pack labor touches), turning a profitable order into a **`-$10.80` net loss**;
3. **Premature `BOPIS` Card Capture, Static QR Screenshot Hijacking & Unclaimed Hold Lockups**: Charging (`Capturing`) the buyer's card at online checkout before the store associate scans the item into a pickup locker incurs non-refundable PSP fees when short-picks occur; accepting static email QR codes allows account takeover or screenshot forwarding to steal `$2,000` laptops; and failing to auto-void unclaimed holds after 5 days traps high-velocity store inventory off the shelf.

| Commercial Scenario & Retail Tier | Primary Omnichannel DOM | Alternative / Complement | Core Architectural Rationale (SA Verdict) |
|---|---|---|---|
| **Tier-1 National Apparel, Footwear & Big-Box Retailers (`500–5,000+` stores, heavy markdown optimization)** | **`Manhattan Active Omni`** | `Blue Yonder Luminate Commerce` | Industry gold standard for large store networks: cloud-native microservices with built-in **Markdown-Avoidance `MILP` optimization** (prioritizing `SFS` fulfillment from slow-moving stores to prevent end-of-season 50% clearance markdowns) and unified `DOM + Store POS + Store Fulfillment`. |
| **Global Complex B2B2C Supply Chains & High-Volume Probabilistic Inventory Promising** | **`IBM Sterling Order Management` + `SIP`** | `SAP Order Management Foundation` | Powered by **`Sterling Intelligent Promising (SIP)`**, which computes real-time probabilistic `ATP` per store SKU using historical short-pick rates and `RFID` scan freshness, plus sub-30ms in-transit container promising. |
| **Retailers Standardized on Salesforce Commerce/Service Cloud + `Agentforce`** | **`Salesforce Order Management (SOM)` + `OCI`** | `Deck Commerce` | Native high-concurrency `Omnichannel Inventory (OCI)` location-group reservations and zero-glue `Agentforce` customer service flows for automated short-pick re-sourcing and appeasement credits. |
| **Fast-Growing Composable MACH & D2C Omnichannel Brands (`20–300` stores)** | **`Fluent Commerce` + `Shopify Plus POS`** | `NewStore Omnichannel Platform` | Low-latency GraphQL event-driven orchestration (`<30ms` global inventory views) paired with `Shopify POS` mobile associate pick-pack-stage workflows and `Uber Direct / DoorDash` local courier dispatch. |

---

## 🎯 2. The Tough Questions (Business & Architect Q&A)

### Q1: Why does `On_Hand = 2` in an automated Distribution Center (`DC`) fulfill at 99.8% reliability, whereas `On_Hand = 2` in a retail store suffers a 35%+ short-pick cancellation rate on `BOPIS` orders? How do we eliminate store phantom inventory?
* **Commercial Pain Point & Physical Store Entropy**:
  Retail sales floors are open, high-entropy environments: an item with `On_Hand = 1` or `2` may be inside an in-store shopper's basket, left in a fitting room, damaged on display, or shoplifted. Exposing raw `Store_On_Hand - Reserved` directly to an AI shopping agent guarantees high cancellation rates on last-unit store promises.
* **Deterministic Architectural Fix (`Bayesian Shrinkage Safety Buffer + EPC Gen2 RFID Decay` · `HTTP 422`)**:
  1. **Probabilistic Store Safety Stock Buffer**: Never expose raw store `On_Hand` as online `BOPIS` `ATP`. Compute sellable store `ATP` dynamically using the store's trailing 30-day short-pick rejection rate ($r_{\text{reject}}$) and hours elapsed since the last **`EPC Gen2 UHF RFID` / cycle-count scan ($\Delta t_{\text{scan}}$)**:
     $$\text{Store\_BOPIS\_ATP} = \max\left(0,\; \text{On\_Hand} - \text{Reserved} - \left\lceil \alpha_{\text{category}} + \beta \cdot r_{\text{reject}} \cdot \ln(1 + \Delta t_{\text{scan}}) \right\rceil\right)$$
     For stores without overhead real-time `RFID` readers, enforce `Safety_Buffer >= 2` on high-velocity SKUs (suppressing online `BOPIS` promises when `On_Hand <= 2` via `HTTP 422 STORE_PHANTOM_ATP_LAST_UNIT_SHRINKAGE_OVERSALE_VETO` so walk-in shoppers absorb the last unit naturally);
  2. **Silent Short-Pick Re-Sourcing & Instant Zero-Out**: If Store A rejects a pick within its `30-minute SLA`, the DOM immediately zeroes out that SKU's online `ATP` at Store A, triggers a local cycle-count task, and silently re-routes the order to Store B (`<3 km`) or upgrades the buyer to free express courier delivery with an automatic `$10` appeasement credit.

### Q2: `Ship-from-Store (SFS)` is supposed to monetize trapped store inventory. Why do many retailers see parcel shipping expenses jump 65% and unit economics turn negative after turning on `SFS`?
* **Commercial Pain Point & Greedy Split-Shipment Bleed**:
  Naive sourcing rules optimize solely for proximity or fulfillment speed. When a buyer orders 4 items for `$65` (free shipping, `$26` gross margin) and no single node has all 4 items, the router splits the order across 4 different stores—paying 4 base parcel charges (`$36.80`) plus 4 store pick-and-pack labor touches (`$14.00`), losing money on the order.
* **Deterministic Architectural Fix (`Margin-Constrained MILP Sourcing & Markdown-Avoidance Objective` · `HTTP 403`)**:
  1. **Hard Split-Shipment Cap (`<=2`) & Net Fulfillment Margin Floor (`>=$0.00`)**: Enforce two hard constraints inside the Mixed-Integer Linear Programming (`MILP`) sourcing solver:
     $$\text{Split\_Nodes} \le 2 \quad \land \quad \left(\text{Cart\_Gross\_Margin} - \sum_{i=1}^{k} (\text{Carrier\_Zone\_Rate}_i + \text{Pick\_Labor}_i)\right) \ge \$0.00$$
     Any candidate sourcing plan exceeding 2 split packages or driving net post-fulfillment margin below `$0.00` triggers `HTTP 403 UNBOUNDED_SFS_SPLIT_SHIPMENT_PARCEL_MARGIN_BLEED_VETO`, consolidating fulfillment to a regional `DC` or prompting an in-stock alternative;
  2. **Markdown-Avoidance Sourcing Bonus**: When an item is available in both a fast-selling `DC` and a slow-moving store facing an upcoming `50%` end-of-season clearance markdown (`$80` margin loss), the `MILP` objective credits a **`+$40` markdown-avoidance bonus** to the slow-moving store—lifting full-price sell-through by **`14%`**.

### Q3: In `BOPIS` store pickup, how do we stop fraudsters from picking up a `$2,000` laptop with a forwarded email screenshot, and how do we prevent unclaimed orders from locking up hot inventory for weeks?
* **Commercial Pain Point & Handoff Vulnerability**:
  Capturing card funds before the store associate confirms physical pick readiness creates costly refund churn on short-picks; static barcode emails allow screenshot forwarding fraud; and abandoned pickup orders freeze sellable store inventory during peak promotional weeks.
* **Deterministic Architectural Fix (`Two-Phase Auth/Capture-at-Handoff + 30s Rotating TOTP QR + 5d Auto-Void` · `HTTP 451`)**:
  1. **Three-Stage Payment State Machine (`Authorize -> Stage-Lock -> Capture at Physical Handoff`)**: Online checkout performs only a card `Authorization Hold`; the buyer is notified only after the store associate completes the `Stage-to-Locker Scan`; and **final `Capture` executes at the exact millisecond the buyer's pickup code is scanned at physical handoff**;
  2. **`30-Second` Rotating `RFC 6238 TOTP` QR Code + `120-Hour` Auto-Void & Restock**: Replace static email barcodes with a 30-second rotating `TOTP` QR code in the mobile app/Wallet (paired with NFC tap or government ID check for orders `>=$500`); if unclaimed after `120 hours` (`5 days`), automatically `Void` the payment authorization and issue a mandatory POS **`Restock-to-Shelf Scan`** task before releasing `ATP`.

---

## 🧭 3. Visual Architecture & Deterministic Flows

### 3.1 Omnichannel `DOM`, `BOPIS` & `Ship-from-Store` Selection Decision Tree

```mermaid
flowchart TD
    A["🏬 Retailer Selecting Omnichannel DOM<br/>(BOPIS Store Pickup + SFS + Same-Day Local Delivery)"] --> B{"Store Network Scale &<br/>Primary Fulfillment Bottleneck?"}
    B -- "500–5,000+ Apparel / Department Stores<br/>Needs Markdown-Avoidance MILP & Unified POS" --> C["✅ Option 1: Manhattan Active Omni<br/>Native Markdown-Avoidance Solver + DOM/POS/WMS"]
    B -- "Complex Global B2B2C Supply Chain<br/>Needs ML Probabilistic ATP & In-Transit Promising" --> D["✅ Option 2: IBM Sterling OMS + SIP<br/>Short-Pick & RFID Decay Probabilistic Engine"]
    B -- "Standardized on Salesforce Commerce/Service<br/>Needs Native Agentforce CS + OCI Sync" --> E["✅ Option 3: Salesforce Order Management (SOM)<br/>High-Concurrency OCI Location Groups + CS Flows"]
    B -- "20–300 Store Composable MACH / D2C Brand<br/>Needs Fast Shopify POS & Local Courier Dispatch" --> F["✅ Option 4: Fluent Commerce + Shopify Plus POS<br/>Sub-30ms GraphQL Global ATP + Mobile Pick-Pack"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 Probabilistic Store ATP, MILP Split-Cap & TOTP Handoff Architecture

```mermaid
flowchart LR
    subgraph Edge ["1. Real-Time Inventory Edge"]
        I1["Automated Regional DC (99.8% Acc)<br/>100% Real-Time ATP Exposure"]
        I2["Retail Store POS + RFID Scans<br/>Deduct Shrinkage Safety Buffer"]
    end

    subgraph DOM ["2. Deterministic Omnichannel DOM Control Plane"]
        D1["Phantom-ATP Filter (HTTP 422)<br/>Block Unverified Last-Unit BOPIS"]
        D2["MILP Split-Margin Gate (HTTP 403)<br/>Max_Splits <= 2 & Net_Margin >= $0"]
        D3["BOPIS Handoff FSM (HTTP 451)<br/>Capture-at-Pickup + 30s TOTP + 5d Void"]
    end

    subgraph Exec ["3. Store & Carrier Execution Layer"]
        E1["Associate Mobile Pick-to-Stage<br/>30m SLA Silent Re-Sourcing"]
        E2["Locker / 30s TOTP Handoff Scan<br/>Triggers Instant PSP Capture"]
        E3["Consolidated SFS Parcel Dispatch<br/>Prioritizes Slow-Moving Store Stock"]
    end

    I1 --> D1
    I2 --> D1
    D1 --> D2 --> D3
    D3 --> E1
    D3 --> E2
    D3 --> E3

    style DOM fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 `BOPIS` Probabilistic Reservation, Silent Short-Pick Re-Sourcing & `30s TOTP` Capture Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as Buyer / Shopping Agent
    participant DOM as Omnichannel DOM Control Plane
    participant StoreA as Store A (Primary Node)
    participant StoreB as Store B / Local Micro-FC
    participant PSP as Payment Gateway (Stripe / Adyen)

    Buyer->>DOM: 1. Request Local BOPIS Pickup or Multi-Item SFS Checkout
    DOM->>DOM: 2. Compute Store_ATP = On_Hand - Shrinkage_Buffer (HTTP 422 Last-Unit Gate)
    DOM->>DOM: 3. Run MILP Solver: Enforce Split_Packages <= 2 & Net_Margin >= $0 (HTTP 403)
    DOM->>PSP: 4. Place Card Authorization Hold Only (Block Premature Capture)
    DOM->>StoreA: 5. Dispatch Associate Pick Task (30-Minute SLA)
    alt Store A Associate Logs Short-Pick (Damaged / Missing Unit)
        StoreA-->>DOM: 6a. Report Short-Pick; Zero Out Store A SKU ATP & Queue Cycle Count
        DOM->>StoreB: 6b. Silently Re-Route to Store B Courier or Regional DC (Zero Friction)
    else Store A Associate Scans Item into Pickup Locker (Staged)
        StoreA-->>DOM: 6c. Confirm Staged_Scan
        DOM->>Buyer: 7. Send "Ready for Pickup" Alert & Activate 30s Rotating TOTP QR
        Buyer->>StoreA: 8. Present 30s Rotating TOTP QR at Counter (Block Static Screenshot, HTTP 451)
        StoreA->>DOM: 9. Verify TOTP Signature & Complete Handoff Scan
        DOM->>PSP: 10. Execute Final Payment Capture & Recognize Revenue (HTTP 409)
    end
```

---

## 📊 4. 4-Platform Omnichannel Distributed Order Management (`DOM`) Matrix

| Evaluation Dimension | `Manhattan Active Omni` | `IBM Sterling Order Management` (`+ SIP`) | `Salesforce Order Management` (`SOM + OCI`) | `Fluent Commerce` (`+ Shopify Plus POS`) |
|---|---|---|---|---|
| **Target Retail Scale** | Tier-1 Apparel, Department & Big-Box (`500–5,000+` stores) | Global Enterprise B2B2C & Complex Networks | Retailers on Salesforce Commerce/Service Cloud | Composable MACH & Fast-Growing Omnichannel D2C |
| **Phantom Store Inventory Mitigation** | Unified store ledger + adaptive velocity safety buffers | **ML-driven `Sterling Intelligent Promising (SIP)` probabilistic ATP** | `OCI` location-group safety stock floors | Sub-30ms edge inventory views + custom buffer rules |
| **Split-Shipment & Markdown Optimization** | **Native `MILP` Markdown-Avoidance & Split-Cost Solver** | Multi-objective cost solver (zone freight + labor + SLA) | Rule-based routing; custom MILP requires Apex/external service | Event-driven state machine with pluggable margin gates |
| **Store Associate Pick-Pack-Stage UX** | **Best-in-class native store fulfillment & POS app** | `Sterling Store Engagement` mobile suite | Seamless `Service Cloud` & `Agentforce` CS workflows | Fastest deployment with native `Shopify POS` UI extensions |
| **Official Pricing (`official_list_price`)** | Enterprise subscription ~**`$350,000+/yr`** | Order-line volume tier ~**`$250,000+/yr`** | GMV / Order tier + `Agentforce` credits | Composable SaaS ~**`$120,000+/yr`** + POS license |

---

## 🧪 5. Fulfillment Conversion/Margin Modeling & 7-Card Benchmark Report (4:5 Portrait Standard)

> **Provenance & Honesty Disclosure**:
> - Platform licensing tiers reflect publicly documented enterprise ranges (`official_list_price`);
> - Control-plane interception and quarterly savings metrics are produced by the deterministic evaluator `evaluate_omnichannel_dom_bopis_round590_policy` in `lab/webiq_commerce_demo.py` (modeling a `$490,000` quarterly exposure pool across store phantom-inventory `BOPIS` cancellations, unbounded `SFS` split-shipment parcel margin bleed, and premature capture / static-QR pickup fraud), explicitly labeled `provenance = "synthetic"` and `independently_reproduced = False`.

```chart
{
  "data": {
    "values": [
      { "scenario": "1. Raw Store On-Hand + Unbounded Greedy SFS Splits", "category": "Quarterly Short-Pick Cancel, Split Freight & Fraud Loss ($K)", "value": 490.0 },
      { "scenario": "2. Static Buffer Only (No MILP Split Cap or TOTP Handoff)", "category": "Quarterly Short-Pick Cancel, Split Freight & Fraud Loss ($K)", "value": 382.0 },
      { "scenario": "3. Probabilistic ATP + MILP <=2 Splits + 30s TOTP Capture (HTTP 409)", "category": "Quarterly Short-Pick Cancel, Split Freight & Fraud Loss ($K)", "value": 279.3 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "Probabilistic Store ATP + MILP Split Cap Saves $210.7K/Quarter (-43%)",
    "subtitle": "Quarterly Store Short-Pick Cancel, Split-Parcel Bleed & BOPIS Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 Visual Report Mapping (`EvaluateOmnichannelDomBopisRound590`)

| Card # | Headline-as-Finding | Core Quantitative / Architectural Takeaway |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · OMNICHANNEL DOM & BOPIS`)** | **Probabilistic Store ATP + MILP Split-Shipment Cap + 30s TOTP Pickup Cuts Quarterly Fulfillment Bleed by 43% (`$210,700` Saved)** | On a `$490,000` quarterly exposure pool, deterministic `HTTP 422 / 403 / 451` gates reduce net execution cost to `$279,300` (`mandate_token = "omnichannel_dom_round590_optim_409"`). |
| **Card 2 (`2 / 7` · `SCENARIO: $65 4-ITEM SFS & LAST-UNIT BOPIS`)** | **Blocks `$65` Free-Shipping Cart Splitting Across 4 Stores (`-$10.80` Loss) and Vetoes Unverified Last-Unit Store Promises** | Action pill: `Confirm` (`HTTP 409`); enforces `Max_Split_Nodes <= 2` and delays payment `Capture` until physical `30s TOTP` handoff scan. |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 Deterministic States Verified: Baseline `200`, Phantom ATP `422`, Split Bleed `403`, Premature Capture/Static QR `451`, Optimized `409`** | Verified by `test_omnichannel_dom_bopis_round590_selection` in `tests/test_webiq_commerce_demo.py`. |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **Contract `OmnichannelDomBopisRound590PolicyInput` & Evaluator `evaluate_omnichannel_dom_bopis_round590_policy`** | Strict deterministic precedence (`451 -> 403 -> 422 -> 409 -> 200`) with zero external network calls. |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **Zero-Floor Clamping on Negative Exposure & Security Precedence (`451 > 403 > 422`) Under Concurrent Faults** | Any static QR pickup bypass or premature card capture deterministically triggers `HTTP 451` even when optimization is enabled. |
| **Card 6 (`6 / 7` · `LATENCY`)** | **Sub-Millisecond (`< 0.15ms`) In-Memory Store Safety-Buffer & Split-Margin Gate Before Carrier Label API Calls** | Rejects unprofitable 4-way store splits locally before invoking external carrier rate APIs. |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: Omnichannel apparel, footwear, beauty & big-box retail; `⛔ Not for`: Pure digital goods** | Explicitly labeled `provenance: "synthetic"` and `independently_reproduced: False`. |

---

## 🛠️ 6. Production Risk & Architecture Review Checklist

- [ ] **[Probabilistic Store Safety Buffer (`HTTP 422`)]** Does the inventory control plane deduct a dynamic shrinkage buffer (`Store_BOPIS_ATP = On_Hand - Reserved - Safety_Buffer`) based on 30-day short-pick rates and `RFID` scan freshness, suppressing last-unit `BOPIS` promises at non-RFID stores?
- [ ] **[Split-Shipment Cap & Net Margin Floor (`HTTP 403`)]** Does the `Ship-from-Store` `MILP` solver enforce `Max_Split_Nodes <= 2` and `Cart_Gross_Margin - Total_Parcel_And_Pick_Cost >= $0.00` while crediting a markdown-avoidance bonus to slow-moving stores?
- [ ] **[Capture-at-Handoff & `30s TOTP` Pickup Verification (`HTTP 451`)]** Does `BOPIS` checkout perform only an `Authorization Hold`, executing final payment `Capture` only when the buyer presents a rotating `30-second TOTP` QR code at physical handoff?
- [ ] **[Silent Short-Pick Re-Sourcing & Instant Zero-Out]** When a store associate logs a `Short-Pick`, does the DOM immediately zero out that store's online `ATP` for the SKU, queue a cycle-count task, and silently re-route the order to a nearby store or `DC` before alerting the buyer?
- [ ] **[`120-Hour` Unclaimed Hold Auto-Void & Restock Scan]** If a `BOPIS` order remains unclaimed after 5 days (`120 hours`), does the system automatically `Void` the card authorization and require a physical `Restock-to-Shelf Scan` before releasing `ATP`?
