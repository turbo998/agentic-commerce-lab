# 🏆 255th Pillar-3 Guide Milestone: Omnichannel Instant Grocery & Dark-Store `Q-Commerce`, `Catch-Weight` `+15%` Auth Cushion & Net-of-Tare Capture, Allergen-Safe Smart Substitution & Courier Dispatch Synchronization Guide: `Instacart Enterprise (Carrot Platform)` vs. `DoorDash Drive / Wolt` vs. `Uber Direct` vs. `Ocado Smart Platform (OSP)` Selection & Deterministic Control Plane Architecture

> **Language / 语言切换**: **[中文 (`instant-grocery-catch-weight-smart-substitution-qcommerce-r604-faq.md`)](instant-grocery-catch-weight-smart-substitution-qcommerce-r604-faq.md)** | **English (Current)**  
> **End-to-End Navigation**: **[📚 Full SA Decision Guide Catalog (723 Bilingual FAQs)](index.en.md)** · **[🚀 Interactive SA Workbench (497 Policy Sandboxes)](../live-demo.en.html)** · **[📊 7-Card Benchmark Deck](../benchmark-cards.en.html)**  
> **Milestone Badge**: **🏆 255th Pillar-3 Guide Major Milestone · Round 604 Research · 723rd Bilingual SA Decision Guide · 1,047th Architecture SVG · 497th Interactive Policy Sandbox · 1,601st Deterministic Unit Test**

![Instant Grocery Catch-Weight & Smart Substitution Control Plane](../assets/svg/1047-instant-grocery-catch-weight-smart-substitution-qcommerce-r604-2026-12-08.svg)

---

## 📌 1. Executive Summary & Selection Verdict

In omnichannel supermarket grocery, warehouse clubs, 30-minute dark-store quick commerce (`Q-Commerce`), and B2B foodservice distribution, AI meal-planning and grocery shopping agents face three physical and financial realities that do not exist in standard fixed-SKU apparel e-commerce: **Variable Catch-Weight Items (`meat, seafood, deli, produce`)**, **High Shelf Out-of-Stock Rates (`8%–15% OOS`)**, and **Tight Cold-Chain & On-Demand Courier Coupling**. Applying naive fixed-amount card authorizations and unconstrained vector-similarity substitutions triggers three severe operational and regulatory failures:
1. **Catch-Weight Over-Capture Declines & Un-Tared `Weights & Measures` Fines**: A buyer orders `1.0 lb` of Ribeye steak (`$20.00/lb`) and the checkout agent authorizes exactly `$20.00` on their card. When the butcher cuts a `1.12 lb` steak (`$22.40`), the payment gateway rejects the `+$2.40` over-capture without a **`+15%` Incremental Auth Cushion**—forcing the grocer to give away `0.12 lb` for free. Conversely, charging `$20.00` when the actual cut weighs `0.85 lb` (`$17.00`), or failing to deduct plastic container **Tare Weight**, violates statutory **Weights & Measures laws** (`$1,000+` fine per violation);
2. **Allergen-Crossing Substitutions & Unapproved Price-Spike Captures**: When a buyer's `$4.00` unsweetened almond milk (`Dairy-Free`) is out of stock, a naive embedding recommender substitutes `$4.00` cow's milk (containing lactose!) or peanut-protein milk—creating life-threatening anaphylaxis risk—or substitutes an `$18.00` Wagyu cut for a `$9.00` sirloin and charges the `$9.00` difference without buyer consent;
3. **Premature Courier Dispatch (`$8.50` Detention Wait Fees) & Melted Cold-Chain Goods**: Dispatching an `Uber Direct / DoorDash Drive` courier at `t = 0` when a 35-item grocery order is placed causes the rider to arrive in 5 minutes and wait 18 minutes while the store associate is still picking—incurring costly courier wait-time penalties—while picking frozen ice cream first causes it to melt on the picking cart.

| Commercial Scenario & Grocery Tier | Primary Q-Commerce & Fulfillment Stack | Alternative / Complement | Core Architectural Rationale (SA Verdict) |
|---|---|---|---|
| **North American & Enterprise Supermarket Chains (End-to-End Storefront, Scale & Pick)** | **`Instacart Enterprise (Carrot Platform / Caper)`** | `Shipt / Mercatus` | Native `GS1 DataBar Expanded` variable-weight barcode parsing, `+15%` catch-weight authorization buffers, allergen-safe ML substitution models trained on 1B+ orders, and in-store picker workflows. |
| **Zero-Commission White-Label 30-Minute Local Delivery (Own Web/App Storefront)** | **`DoorDash Drive` / `Wolt Drive`** | `Stuart / Relay` | Eliminates `20%–30%` third-party marketplace commissions by dispatching white-label couriers at a flat per-order fee (~**`$5.50–$8.50/delivery`**, `official_list_price`) triggered when `Pick_Progress >= 80%`. |
| **Global 6,000+ City Express & Hybrid `Shop-and-Deliver` Elastic Labor** | **`Uber Direct` + `Cornershop API`** | `Glovo On-Demand` | Flexibly switches between courier-only pickup (`Pick-Up & Drop-Off`) and full `Shop-and-Deliver` (where trained couriers pick and weigh items inside the store during peak labor crunches). |
| **High-Density Automated Dark Stores & Customer Fulfillment Centers (`CFCs`)** | **`Ocado Smart Platform (OSP)` / `Takeoff Technologies`** | `AutoStore + Fabric` | Robotic grid totes pick a 50-item tri-temp grocery order in 5 minutes with **`99.6%` inventory accuracy**, reducing out-of-stock substitution events to `< 0.5%`. |

---

## 🎯 2. The Tough Questions (Business & Architect Q&A)

### Q1: A butcher's steak or deli cut never weighs exactly `1.000 lb`. How do we prevent card capture failures when a cut weighs `1.12 lb` while strictly complying with `Weights & Measures` net-weight laws when it weighs `0.88 lb`?
* **Commercial Pain Point & Exact-Cent Card Auth Rigidity**:
  Standard card authorizations fail if final `Capture` exceeds `Authorize` by even `$0.01`, yet overcharging for underweight cuts or including packaging tare weight is illegal under retail `Weights & Measures` statutes.
* **Deterministic Architectural Fix (`+15% Catch-Weight Auth Cushion + GS1 DataBar Net-of-Tare Capture` · `HTTP 422`)**:
  1. **Segmented `+15%` Catch-Weight Authorization Buffer**: Partition the cart into fixed-price SKUs and variable-weight SKUs, placing an initial authorization hold of:
     $$\text{Auth\_Hold\_Cents} = \sum_{i \in \text{Fixed}} P_i + \left\lceil 1.15 \times \sum_{j \in \text{CatchWeight}} (\text{Est\_Weight}_j \times \text{Unit\_Rate}_j) \right\rceil$$
     with an explicit `A2UI` disclosure of the temporary `+15%` weight reserve;
  2. **`GS1 DataBar (AI 01 + AI 3103)` Net-of-Tare Scale Capture**: The certified deli/meat scale subtracts container **Tare Weight** (`Net_Weight = Gross_Weight - Tare`) and prints a `GS1 DataBar` barcode. Upon picker scan, the OMS captures `Min(Auth_Hold, Net_Weight * Unit_Rate)` and immediately releases unused authorization hold (`HTTP 422 UNBUFFERED_CATCH_WEIGHT_OVER_CAPTURE_OR_TARE_OVERCHARGE_VETO` blocks unbuffered or un-tared captures).

### Q2: When an item is out of stock on the shelf, how do we recommend an instant replacement without ever introducing a lethal allergen (`peanuts, dairy, gluten`), breaking `Halal/Kosher/Vegan` rules, or overcharging the buyer?
* **Commercial Pain Point & Unconstrained Embedding Similarity**:
  Dense vector embeddings place "almond milk" and "whole dairy milk" or "peanut butter" near each other in semantic space—making raw vector similarity dangerous for food substitutions.
* **Deterministic Architectural Fix (`Hard Allergen/Dietary Lattice Filter + Price-Cap Subsidy & 10m A2UI Window` · `HTTP 403`)**:
  1. **Zero-New-Allergen & Dietary Subset Lattice**: Before ranking candidate substitutes, enforce a hard boolean lattice filter:
     $$\text{Allow\_Substitute}(\text{Orig}, \text{Sub}) \iff (\text{Allergens}(\text{Sub}) \subseteq \text{Allergens}(\text{Orig})) \;\land\; (\text{Dietary\_Flags}(\text{Orig}) \subseteq \text{Dietary\_Flags}(\text{Sub}))$$
     (Zero new Big-9 allergens may be introduced, and all `Lactose-Free / Gluten-Free / Sugar-Free / Vegan / Halal / Kosher / Organic` flags on the original item must be preserved);
  2. **Price-Match Upgrade Subsidy (`<= +10%` Cap)**: If the approved substitute costs less, charge the lower price; if it costs up to `+10%` more and the buyer does not explicitly approve a price increase within the `10-minute` live-pick `A2UI` window, **the grocer automatically price-matches the original lower price** (`HTTP 403 ALLERGEN_CROSS_SUBSTITUTION_OR_UNAPPROVED_UPCHARGE_VETO`).

### Q3: How do we eliminate `$8.50` courier wait-time penalties at the store pickup counter and prevent frozen foods from melting during a 25-minute multi-aisle pick walk?
* **Commercial Pain Point & Pick-vs-Courier Clock Desynchronization**:
  Summoning an on-demand courier at order creation (`t = 0`) when picking takes 22 minutes forces the courier to wait 16 minutes at the store (`$0.50/min` detention penalty) while frozen items picked early sit at room temperature.
* **Deterministic Architectural Fix (`Three-Temp Pick-Path Sequencing + Pick_Progress >= 80% Dynamic Courier Dispatch` · `HTTP 451`)**:
  1. **Mandatory Tri-Temp Pick Walk (`Ambient -> Chilled -> Frozen Last`)**: The picker handheld PDA locks barcode scanning order: `100%` of `Ambient` aisles must be completed first, followed by `Chilled (2–4°C)`, unlocking `Frozen (-18°C)` last so frozen items spend `< 10 minutes` outside a freezer;
  2. **`Pick_Progress >= 80%` Courier Dispatch Trigger**: Hold the `DoorDash Drive / Uber Direct` dispatch API call until `Pick_Progress >= 80%` (where remaining pick-and-stage time equals live courier arrival `ETA`), blocking premature dispatch or cold-chain violations via `HTTP 451 PREMATURE_COURIER_DISPATCH_WAIT_FEE_OR_COLD_CHAIN_MELT_BREACH`.

---

## 🧭 3. Visual Architecture & Deterministic Flows

### 3.1 Instant Grocery, Catch-Weight & White-Label Delivery Selection Tree

```mermaid
flowchart TD
    A["🥬 Grocer Selecting Instant Q-Commerce & Fulfillment Stack"] --> B{"Store Format &<br/>Primary Fulfillment Bottleneck?"}
    B -- "Regional / National Supermarket Chain<br/>Needs Turnkey GS1 Scale Parsing, ML Sub & Picker App" --> C["✅ Option 1: Instacart Enterprise (Carrot Platform)<br/>Native Catch-Weight Buffers + Allergen-Safe ML Substitutions"]
    B -- "Own Web/App Storefront + In-House Store Pickers<br/>Needs Zero-Commission Flat-Fee Local Delivery" --> D["✅ Option 2: DoorDash Drive / Wolt Drive<br/>0% Commission ($5.50-$8.50 Flat) + 80%-Pick Dispatch Trigger"]
    B -- "Global Multi-City Retail & Peak Labor Overflow<br/>Needs Elastic Courier Pickup + Shop-and-Deliver" --> E["✅ Option 3: Uber Direct + Cornershop API<br/>6,000+ Cities + Dynamic Switch to Courier In-Store Picking"]
    B -- "High-Density Urban Volume (>10k Orders/Day)<br/>Needs Robotic CFC Picking & <0.5% OOS Rate" --> F["✅ Option 4: Ocado Smart Platform (OSP) Robotics<br/>5-Minute 50-Item Robotic Pick + 99.6% Inventory Accuracy"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `+15%` Catch-Weight Cushion, Allergen Lattice & `80%` Courier Dispatch Architecture

```mermaid
flowchart LR
    subgraph Checkout ["1. Catch-Weight Buffered Checkout"]
        A1["Fixed 1.0x + Catch-Weight 1.15x Hold<br/>+15% Scale Cushion (HTTP 422)"]
        A2["Buyer Allergen & Dietary Profile<br/>(Dairy-Free / Nut-Free / Halal)"]
    end

    subgraph Pick ["2. Tri-Temp Pick & Safe Substitution Plane"]
        P1["Tri-Temp Sequence Lock (HTTP 451)<br/>Ambient -> Chilled -> Frozen Last"]
        P2["Zero-New-Allergen Lattice (HTTP 403)<br/>Sub_Allergens ⊆ Orig_Allergens"]
        P3["GS1 DataBar Net-of-Tare Scan<br/>Deducts Packaging Tare Weight"]
    end

    subgraph Dispatch ["3. 80%-Progress Dispatch & Exact Capture"]
        D1["Pick_Progress >= 80% Rider Call<br/>Rider ETA == Remaining Pack Time"]
        D2["Exact Scale Net Capture + Hold Release<br/>Price-Matches Unapproved Upgrades"]
    end

    A1 & A2 --> P1 --> P2 --> P3
    P3 --> D1 --> D2

    style Pick fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 Net-of-Tare Steak Capture, Lactose-Free Substitution & `80%` Courier Dispatch Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as Buyer (Host A2UI)
    participant OMS as Instant Grocery Control Plane
    participant Picker as Store Picker PDA & Certified Scale
    participant Rider as White-Label Courier (DoorDash / Uber)
    participant PSP as Payment Gateway (Stripe / Adyen)

    Buyer->>OMS: 1. Order: 1.0 lb Ribeye Steak ($20/lb) + $4 Lactose-Free Almond Milk + Frozen Ice Cream
    OMS->>PSP: 2. Place +15% Catch-Weight Auth Cushion on Steak (Hold = $23.00 + Fixed SKUs, HTTP 422)
    OMS->>Picker: 3. Dispatch Tri-Temp Pick Walk (Lock: Ambient -> Chilled -> Frozen Last, HTTP 451)
    Picker-->>OMS: 4. Log Out-of-Stock (OOS) on $4.00 Almond Milk
    OMS->>OMS: 5. Block Dairy/Peanut Milk; Select $4.30 Oat Milk & Auto-Absorb $0.30 Upgrade (HTTP 403)
    Picker->>OMS: 6. Scan GS1 Scale Barcode on Steak: Net-of-Tare Weight = 1.08 lb ($21.60 <= $23.00 Hold)
    OMS->>Rider: 7. Pick_Progress Reaches 82% (Entering Frozen Aisle): Dispatch Rider 5m Away
    Rider-->>Picker: 8. Rider Arrives Exactly at Staging Handoff (0m Detention Wait Fee!)
    OMS->>PSP: 9. Capture Exact $21.60 Steak + $4.00 Price-Matched Sub & Release $1.40 Hold (HTTP 409)
```

---

## 📊 4. 4-Platform Instant Grocery & White-Label Fulfillment Matrix

| Evaluation Dimension | `Instacart Enterprise (Carrot)` | `DoorDash Drive` / `Wolt Drive` | `Uber Direct` (`+ Cornershop`) | `Ocado Smart Platform (OSP)` |
|---|---|---|---|---|
| **Primary Grocery Model** | Turnkey supermarket digital storefront & picking | White-label 30-min courier dispatch (0% comm) | Global express courier & `Shop-and-Deliver` | Automated robotic dark stores & `CFCs` |
| **`GS1` Catch-Weight & Tare Support** | **Native meat/deli `GS1 DataBar` scale integration** | Relies on merchant OMS scale integration | `Cornershop` supports in-app weight entry | In-line automated conveyor check-weighers |
| **Allergen-Safe Smart Substitution** | **ML substitution graph trained on 1B+ orders** | Controlled by merchant's own shopping agent | Real-time shopper-to-buyer chat & barcode scan | `99.6%` CFC stock accuracy minimizes subs |
| **`80%-Pick` Courier Synchronization** | Unified picking + courier dispatch kernel | **Explicit `Quote -> Dispatch` API at `80%` pick** | Live courier density & minute-by-minute `ETA` | Robotic tote completion synced to van waves |
| **Official Pricing (`official_list_price`)** | Platform SaaS + optional pick/delivery labor | Flat **`$5.50–$8.50 / delivery` (`0%` commission!)** | Distance-tiered flat white-label rate | Enterprise robotics & software licensing |

---

## 🧪 5. Catch-Weight/Cold-Chain Modeling & 7-Card Benchmark Report (4:5 Portrait Standard)

> **Provenance & Honesty Disclosure**:
> - White-label courier dispatch rates reflect publicly documented flat-fee schedules (`official_list_price`);
> - Control-plane interception and quarterly savings metrics are produced by the deterministic evaluator `evaluate_instant_grocery_catch_weight_round604_policy` in `lab/webiq_commerce_demo.py` (modeling a `$460,000` quarterly exposure pool across unbuffered catch-weight over-capture losses / un-tared `Weights & Measures` fines, allergen-crossing substitution churn, and premature courier detention fees / cold-chain spoilage), explicitly labeled `provenance = "synthetic"` and `independently_reproduced = False`.

```chart
{
  "data": {
    "values": [
      { "scenario": "1. Exact 1.0x Auth + Unfiltered Vector Sub + t=0 Rider Dispatch", "category": "Quarterly Catch-Weight Loss, Sub Churn & Wait/Melt Bleed ($K)", "value": 460.0 },
      { "scenario": "2. Refund-Only on OOS (No +15% Weight Buffer or 80% Dispatch)", "category": "Quarterly Catch-Weight Loss, Sub Churn & Wait/Melt Bleed ($K)", "value": 358.0 },
      { "scenario": "3. +15% Net-of-Tare Auth + Allergen-Safe Sub + 80% Dispatch (HTTP 409)", "category": "Quarterly Catch-Weight Loss, Sub Churn & Wait/Melt Bleed ($K)", "value": 262.2 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "+15% Catch-Weight Cushion + Safe Sub + 80% Dispatch Saves $197.8K/Qtr (-43%)",
    "subtitle": "Quarterly Catch-Weight Loss, Substitution Churn & Courier Wait/Cold-Chain Bleed ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 Visual Report Mapping (`EvaluateInstantGroceryCatchWeightRound604`)

| Card # | Headline-as-Finding | Core Quantitative / Architectural Takeaway |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · INSTANT GROCERY & CATCH-WEIGHT`)** | **+15% Catch-Weight Cushion + Allergen-Safe Substitution + 80%-Pick Dispatch Cut Quarterly Bleed by 43% (`$197,800` Saved)** | On a `$460,000` quarterly exposure pool, deterministic `HTTP 422 / 403 / 451` gates reduce net execution cost to `$262,200` (`mandate_token = "instant_grocery_r604_optim_409"`). |
| **Card 2 (`2 / 7` · `SCENARIO: 1.08 LB STEAK & LACTOSE-FREE SUB`)** | **Captures Exact `1.08 lb` Net-of-Tare Steak (`$21.60`) and Blocks Dairy/Peanut Substitution on Almond Milk OOS** | Action pill: `Confirm` (`HTTP 409`); dispatches courier only at `82%` pick progress to eliminate detention wait fees. |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 Deterministic States Verified: Baseline `200`, Catch-Weight/Tare `422`, Allergen/Upcharge Sub `403`, Wait/Cold-Chain `451`, Optimized `409`** | Verified by `test_instant_grocery_catch_weight_round604_selection` in `tests/test_webiq_commerce_demo.py`. |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **Contract `InstantGroceryCatchWeightRound604PolicyInput` & Evaluator `evaluate_instant_grocery_catch_weight_round604_policy`** | Strict deterministic precedence (`451 -> 403 -> 422 -> 409 -> 200`) with zero external network calls. |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **Zero-Floor Clamping on Negative Exposure & Safety Precedence (`451 > 403 > 422`) Under Concurrent Faults** | Any cold-chain pick-order violation or premature courier dispatch deterministically triggers `HTTP 451` even when weights match. |
| **Card 6 (`6 / 7` · `LATENCY`)** | **Sub-Millisecond (`< 0.14ms`) In-Memory `GS1 DataBar` Tare Math & Big-9 Allergen Subset Check** | Evaluates safe substitutions and scale captures synchronously on the picker's handheld scanner. |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: Supermarkets, dark-store Q-commerce & foodservice; `⛔ Not for`: Fixed-weight non-perishable goods** | Explicitly labeled `provenance: "synthetic"` and `independently_reproduced: False`. |

---

## 🛠️ 6. Production Risk & Architecture Review Checklist

- [ ] **[`+15%` Catch-Weight Auth Cushion & Net-of-Tare Scale Capture (`HTTP 422`)]** Does checkout place a `+15%` incremental authorization cushion on variable-weight lines and capture exact net-of-tare weight from `GS1 DataBar` scale barcodes?
- [ ] **[Zero-New-Allergen Lattice & Price-Match Upgrade Cap (`HTTP 403`)]** Does the substitution engine enforce `Allergens(Sub) ⊆ Allergens(Orig)` and `Dietary_Flags(Orig) ⊆ Dietary_Flags(Sub)`, while absorbing unapproved price increases up to `+10%`?
- [ ] **[Tri-Temp Pick Sequencing & `Pick_Progress >= 80%` Courier Dispatch (`HTTP 451`)]** Does the picker PDA enforce `Ambient -> Chilled -> Frozen Last` scan order and summon `DoorDash Drive / Uber Direct` couriers only when `Pick_Progress >= 80%`?
- [ ] **[Minimum Remaining Shelf-Life (`>= 5 Days`) Lot Gate]** Does barcode scanning block perishable dairy/meat/bakery lots with `< 5 days` remaining before expiration from being packed into full-price orders?
- [ ] **[Insulated Tote Thermal Seal Verification]** Do multi-temperature orders require separate thermal-bag barcode scans for `Frozen (-18°C)` vs. `Hot Prepared` items at courier handoff?
