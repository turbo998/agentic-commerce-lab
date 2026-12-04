# 🏆 Grocery, QSR & Instant-Delivery Catch-Weight Pre-Auth (`+15% Buffer`), `GTIN` Allergen/Dietary Substitution & Cold-Chain `KDS` Dispatch Agent Selection: `Instacart Carrot Platform` vs. `Uber Direct / DoorDash Drive` vs. `Toast / Olo` vs. `RELEX + Stripe` Architecture Guide (🏆 960th SVG, 410th Sandbox & 230th Pillar-3 Guide Triple Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing variable catch-weight payment flows (`MCC 5411`), allergen-safe out-of-stock substitution graphs, and courier-arrival-synchronized Kitchen Display System (`KDS`) dispatch engines for grocery chains, dark stores, and Quick-Service Restaurants (`QSR`)
> - **Core Scenarios**: A customer ordering `1.00 kg` of fresh ribeye steak (`$30.00/kg`) where the butcher cuts `1.12 kg` (`$33.60`), forcing the store to give away `$3.60` of meat for free because the card was pre-authorized for an exact `$30.00` ceiling; an AI picker assistant substituting out-of-stock oat milk with almond milk for a nut-allergy household (or substituting a larger `$9` pack for a `$6` item and charging the buyer the `$3` difference without consent); and firing hot QSR burgers on the kitchen `KDS` at `T = 0` when the delivery courier is still 28 minutes away
> - **Milestone Badge**: **🏆 960th SVG, 410th Sandbox & 230th Pillar-3 Guide Triple Major Milestone (Round 517 · #636 · Test #1,514)**
> - **Language / 双语版本**: [**English (Current)**](grocery-qsr-catch-weight-allergen-substitution-kds-960th-svg-faq.en.md) | [**中文 (`grocery-qsr-catch-weight-allergen-substitution-kds-960th-svg-faq.md`)**](grocery-qsr-catch-weight-allergen-substitution-kds-960th-svg-faq.md)

![Grocery & QSR Catch-Weight Pre-Auth, Allergen Substitution & KDS Sync Architecture](../assets/svg/960-grocery-qsr-catch-weight-allergen-kds-960th-svg-2026-12-05.svg)

---

## 1. 📌 Executive Summary

On-demand grocery and QSR fulfillment operate on thin `2%–6%` net margins where **catch-weight over-cuts, unsafe out-of-stock substitutions, and premature kitchen firing** quickly turn profitable orders into net losses. Solution Architects must enforce three deterministic fulfillment and settlement gates:
1. **`MCC 5411` Catch-Weight `+15%` Pre-Authorization Buffer & `GS1 DataBar (AI 01 + AI 3103)` Exact-Gram Scale Capture**: Never pre-authorize variable-weight meat, seafood, or produce at `100%` nominal weight. Apply a **`+15%` pre-authorization buffer** on catch-weight line items, require in-store pickers to scan the deli scale's **`GS1 DataBar` barcode (`AI 01 GTIN + AI 3103 Net Grams`)**, capture the exact scale weight, and release any unused pre-auth hold in `<5 seconds` via `ISO 8583 0420` (`HTTP 422`);
2. **Deterministic `FDA FALCPA` 9-Allergen & Dietary (`Halal / Kosher / Vegan / Gluten-Free`) Bitmask Veto + Substitution Price-Cap Shield**: Out-of-stock substitutions must never rely on unconstrained LLM text similarity. Enforce a hard bitwise intersection check (`Candidate_Allergens & Buyer_Excluded_Allergens == 0`) against verified `PIM` ingredient graphs, and cap unconfirmed substitution billing at `min(Original_SKU_Price, Substitute_SKU_Price)` (`HTTP 403`);
3. **Courier `GPS ETA <= Prep_Time + 3m` `KDS` Fire-Delay & 3-Temperature Tote Segregation (`Frozen -18°C / Chilled 0–4°C / Hot >60°C`)**: Hold QSR hot-line kitchen firing until live courier telemetry confirms `Courier_Arrival_ETA <= Dish_Prep_Minutes + 3m`, and require separate barcode scans for frozen, chilled, and hot insulated totes (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Enterprise Grocery In-Store Picking, Deli Scale Sync (`FoodStorm`) & Allergen Graphs**: Choose **`Instacart Carrot Platform`**;
- **Commission-Free `1P` White-Label 30-Minute Courier Dispatch & Live `GPS ETA` Webhooks**: Choose **`Uber Direct` or `DoorDash Drive`**;
- **QSR Kitchen Display (`KDS`) Courier-Arrival Pacing & Real-Time `86'd` Menu Sync**: Choose **`Toast POS` or `Olo (Expo & Dispatch)`**;
- **Fresh `FEFO` Expiry Markdowns & `MCC 5411` Incremental Pre-Auth Settlement**: Choose **`RELEX Solutions + Stripe Incremental Auth`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we stop losing `$3.60` every time a butcher cuts a `1.12 kg` steak for a `1.00 kg` online order without triggering a second card charge?
- **Root Cause**: Authorizing exact nominal cart totals without a catch-weight buffer or `GS1` scale barcode integration.
- **Deterministic Architectural Redline (`HTTP 422 CATCH_WEIGHT_OVERFLOW_OR_UNVERIFIED_GS1_SCALE_BARCODE_BREACH`)**:
  1. **`+15%` Catch-Weight Pre-Auth Corridor**: Pre-authorize `115%` on variable-weight SKUs at checkout with explicit buyer disclosure;
  2. **Mandatory `GS1 AI (3103)` Scale Barcode Scan & `<5s 0420` Release**: Parse exact net grams from the scale-printed `GS1` barcode (blocking manual weight typing), capture exact prorated cents up to the `+15%` ceiling, and void residual holds in `<5s` (`HTTP 422`).

### Q2: How do we guarantee an AI substitution agent never swaps a nut-containing or non-Halal product into a restricted shopper's bag, or upcharges them without consent?
- **Root Cause**: Using vector similarity on product titles without structured allergen/dietary bitmasks or price caps.
- **Deterministic Architectural Redline (`HTTP 403 ALLERGEN_DIETARY_VIOLATION_OR_UNAPPROVED_SUB_UPCHARGE_VETO`)**:
  1. **`FDA FALCPA` 9-Allergen & Dietary Bitmask Gate**: Hard-reject any candidate substitute that introduces a restricted allergen or drops a required dietary certification (`Halal / Kosher / Vegan / Gluten-Free`);
  2. **Price-Cap Shield (`Billed <= Original_Price`)**: If an higher-priced substitute is selected without explicit buyer approval inside the `300s` review window, bill at the original SKU price and absorb the delta (`HTTP 403`).

### Q3: How do we prevent burgers from sitting on the pickup shelf for 25 minutes or ice cream from melting next to a hot rotisserie chicken?
- **Root Cause**: Firing kitchen tickets at order placement (`T = 0`) instead of syncing with live courier `GPS ETA`, and mixing thermal zones.
- **Deterministic Architectural Redline (`HTTP 451 PREMATURE_KDS_FIRE_OR_MIXED_TEMPERATURE_TOTE_BREACH`)**:
  1. **Courier `ETA`-Gated `KDS` Firing**: Release the order to the kitchen `KDS` screen only when `Live_Courier_ETA_Minutes <= Prep_Minutes + 3`;
  2. **3-Temperature Tote Barcode Lock**: Require distinct tote barcode scans for `Frozen`, `Chilled`, and `Hot` items (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + Grocery/QSR Control Plane + Sequence)

### 3.1 Grocery, QSR & Instant-Delivery Platform Selection Decision Tree
```mermaid
flowchart TD
    A[Grocery, QSR & Instant-Delivery Agent Selection] --> B{Primary Operational Layer?}
    B -->|Enterprise Grocery In-Store Picking & Deli Scales<br/>Needs GS1 catch-weight parsing & allergen-safe substitutions| C["Instacart Carrot Platform<br/>(White-label picker workflows + FoodStorm scale sync + allergen graph)"]
    B -->|1P Brand App Needing Commission-Free 30-Min Delivery<br/>Needs flat-fee couriers & real-time GPS ETA webhooks| D["Uber Direct / DoorDash Drive<br/>(Flat-fee white-label dispatch + sub-second courier ETA telemetry)"]
    B -->|QSR & Fast-Casual Restaurant Chains<br/>Needs courier-arrival KDS firing & real-time 86'd menu sync| E["Toast POS / Olo (Expo & Dispatch)<br/>(ETA-synced KDS order firing + kitchen capacity throttling)"]
    B -->|Perishable FEFO Dynamic Markdowns & Card Settlement<br/>Needs expiry-aware pricing & +15% incremental card holds| F["RELEX Solutions + Stripe Incremental Auth<br/>(FEFO shelf-life optimization + MCC 5411 +15% pre-auth capture)"]
```

### 3.2 End-to-End `+15%` Catch-Weight Pre-Auth, `FALCPA` Allergen Gate & `KDS ETA` Control Plane
```mermaid
flowchart LR
    subgraph Order["Live Grocery & QSR Order Stream"]
        O1["Catch-Weight: 1.00kg Ribeye ($30/kg)"]
        O2["OOS Item + Hot QSR Burger Combo"]
    end

    subgraph ControlPlane["Deterministic Grocery, Allergen & KDS Control Plane"]
        G1["Gate 1: MCC 5411 +15% Pre-Auth & GS1 AI 3103<br/>Hold $34.50 + scan exact scale grams + <5s 0420 (HTTP 422)"]
        G2["Gate 2: FALCPA 9-Allergen Bitmask & Price Cap<br/>Block allergen/dietary conflict + cap sub price (HTTP 403)"]
        G3["Gate 3: Courier ETA <= Prep+3m KDS & 3-Temp Split<br/>Fire KDS on courier approach + isolate frozen/hot (HTTP 451)"]
    end

    subgraph Handover["Fresh Handover & Exact Settlement"]
        L1[Zero Over-Cut Giveaway + 100% Allergen Safe + Hot-Off-Grill]
    end

    O1 --> G1
    O2 --> G2 --> G3
    G1 & G3 -->|HTTP 409/200 Exact-Gram Capture & Fresh Dispatch| L1
```

### 3.3 `GS1 AI 3103` Scale Capture, Allergen Substitution Veto & Courier `ETA KDS` Fire Sequence
```mermaid
sequenceDiagram
    autonumber
    participant S as Picker Handheld / Kitchen KDS
    participant G as Grocery & QSR Control Plane
    participant PSP as Payment Gateway (Stripe / Adyen MCC 5411)
    participant FLT as Courier Fleet API (Uber Direct)

    S->>PSP: 1. Order 1.00kg Steak ($30) -> Pre-authorize +15% ($34.50 hold)
    S->>G: 2. Butcher cuts 1.12kg; scan GS1 barcode (AI 3103 = 001120g) -> Capture $33.60 & release $0.90 in <5s (prevent HTTP 422)
    S->>G: 3. Oat milk OOS; picker proposes Almond Milk for nut-allergy buyer
    G-->>S: 4. FALCPA Tree-Nut bitmask collision! Veto HTTP 403; suggest Soy Milk capped at original $4.50 price
    FLT->>G: 5. Courier GPS webhook: Courier ETA = 9 mins (Burger prep time = 6 mins)
    G->>S: 6. ETA <= Prep+3m satisfied! Fire KDS hot line & verify separate Frozen/Hot tote barcodes (HTTP 409)
```

---

## 4. 📊 4-Platform Grocery, QSR & Instant-Delivery Comparison Matrix

| Evaluation Dimension | `Instacart Carrot Platform` | `Uber Direct / DoorDash Drive` | `Toast / Olo` | `RELEX + Stripe` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Enterprise grocery picking, deli scales & substitution AI | White-label `0%`-commission 30-min courier dispatch | QSR kitchen `KDS` pacing & courier-arrival firing | Perishable `FEFO` markdowns & `MCC 5411` payment holds |
| **`GS1 AI 3103` Catch-Weight Sync** | **Best-in-Class** (native scale barcode parsing & pre-auth adjustment) | Courier dispatch layer only | Supports restaurant weight items | **Best-in-Class** (Stripe incremental auth + exact-gram capture) |
| **`FALCPA` Allergen & Dietary Graph** | **Best-in-Class** (deep CPG nutrition/allergen substitution graph) | N/A | **Best-in-Class** (menu modifier allergen flags & real-time `86'd`) | Rule-based category substitution trees |
| **Courier `ETA KDS` Sync & 3-Temp Totes** | **Best-in-Class** (staging zone frozen/chilled/hot tote scanning) | **Best-in-Class** (real-time courier `GPS ETA` webhooks) | **Best-in-Class** (native `KDS` hold-until-courier-approaches) | Focused on inventory forecasting |
| **Reference Pricing (`official_list_price`)** | Enterprise platform license + per-order fulfillment fee | Flat `$4.50–$6.99/delivery` (`0%` marketplace commission) | Per-location SaaS + digital order fee | Enterprise supply-chain license + PSP MDR |

---

## 5. 🧪 `+15%` Catch-Weight Pre-Auth, Allergen Gate & `KDS` Sync Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_grocery_qsr_960th_svg_policy` in `lab/webiq_commerce_demo.py` modeling a `$500,000/quarter` catch-weight over-cut giveaway, allergen/upcharge substitution refund, and premature `KDS` soggy/melted food spoilage pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$500,000/quarter` catch-weight giveaway, bad substitution refund, and cold-chain/KDS spoilage pool, enforcing `+15%` Pre-Auth Buffers + `FALCPA` Allergen Locks + Courier `ETA KDS` Sync cuts net loss to `$285,000`, **saving `$215,000/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks unbuffered catch-weight checkouts or manual weight entry without `GS1 AI 3103` scans (`HTTP 422`), vetoes allergen-conflicting or upcharged substitutions (`HTTP 403`), and halts premature `KDS` firing or mixed-temp totes (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (catch-weight overflow without `+15%` buffer or missing `GS1 AI 3103` scale scan), `HTTP 403` (`FALCPA` allergen/dietary violation or unapproved substitution price hike), `HTTP 451` (premature `KDS` fire when `Courier_ETA > Prep + 3m` or mixed frozen/hot totes), and `HTTP 409` (960th SVG & 410th Sandbox Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `GroceryQsr960thSvgPolicyInput` and the `GS1 AI 3103` catch-weight verifier. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0.0%` allergen substitution breaches and `$0.00` uncollected over-cut loss across 100 variable-weight traces. |
| **Card 6** | `6/7 · LATENCY` | `GS1` barcode decode, allergen bitmask check, and `KDS` fire-time delta execute in `< 0.6ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All omnichannel grocers, dark-store delivery apps, and QSR chains; **Not for**: Non-perishable dry-goods parcel shipping. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **`MCC 5411` `+15%` Catch-Weight Pre-Auth Buffer & Mandatory `GS1 DataBar (AI 3103)` Scale Scan + `<5s 0420` Release**: Capture exact scale grams and eliminate meat/seafood over-cut giveaways (`HTTP 422`).
- [ ] **`FDA FALCPA` 9-Allergen & Dietary Bitmask Intersection Gate + Substitution Price-Cap Shield**: Block unsafe substitutions and never upcharge buyers for auto-substitutions (`HTTP 403`).
- [ ] **Courier `GPS ETA <= Prep + 3m` `KDS` Fire-Delay & 3-Temperature Tote Barcode Segregation**: Keep hot food hot and frozen items frozen (`HTTP 451`).
