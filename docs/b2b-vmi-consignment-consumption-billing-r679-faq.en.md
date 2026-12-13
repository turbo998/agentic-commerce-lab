# Enterprise B2B `VMI` & Consignment Inventory, `EDI 852` Consumption-to-`ERS` Self-Billing, Title-Transfer Locks & Shrinkage Split Agent Selection Guide: SAP S/4HANA Consignment + Ariba SCC vs. E2open / Kinaxis VMI vs. SPS Commerce / TrueCommerce (Scan-Based Trading) vs. Tecsys / Terso RFID Medical Consignment (Round 679)

> **Reading Guide**: This decision guide is written for **Cloud & AI Solution Architects** designing **Vendor-Managed Inventory (`VMI`), Consignment Stock Lifecycle (`Fill-Up KB` vs. `Issue KE`), Evaluated Receipt Settlement (`ERS / EDI 861` Self-Billing), and Silent-Consumption Shrinkage Reconciliation** across hospital medical-device cabinets, big-box retail Scan-Based Trading (`SBT`), electronics contract manufacturing, and industrial MRO supply chains. Modeled strictly after `ib-vs-ethernet-roce-selection-faq.md`, it delivers a 6-part executive decision framework, three architectural Q&As, Mermaid visual flows, a 4-platform comparison matrix, a 7-Card benchmark report, and a production risk checklist.

![B2B VMI & Consignment Inventory, EDI 852 Consumption-to-ERS Billing & Shrinkage Split Architecture](../assets/svg/1122-b2b-vmi-consignment-consumption-billing-r679-2026-12-14.svg)

---

## 1. 📌 Executive Summary

In hospital surgical suites (where MedTech vendors stock `$3,500` orthopedic implants and pacemakers in smart cabinets), big-box retail (`Scan-Based Trading, SBT`), and electronics manufacturing hubs, **Vendor-Managed & Consignment Inventory (`VMI`)** unlocks zero buyer working-capital tie-up and zero stockouts: **inventory sits physically inside the buyer's facility, but legal title remains with the supplier until the exact second a unit is withdrawn for production/surgery or scanned at a retail POS register**.

Without a deterministic title-transfer state machine and real-time consumption telemetry, autonomous VMI agents suffer **three multi-hundred-thousand-dollar operational failures**:
1. **Premature Invoicing on `Consignment Fill-Up` (`ASC 606` Revenue Restatement) & Withdrawal Price-Tier Drift**: A vendor's ERP mistakenly emits an `EDI 810` invoice upon dock delivery (`Fill-Up`) before title has transferred—violating `ASC 606-10-55-79` consignment accounting rules—or bills at the 60-day-old ship-in price instead of the active contract price on the date of consumption;
2. **Quarter-End `Over-Max` Channel Stuffing into Buyer Bins & `FEFO` Expiry Disputes**: Supplier sales reps dump excess stock into the buyer's VMI cage beyond the contractual `Max_Days_of_Supply` ceiling, or warehouse pickers grab new front-row lots while older back-row VMI lots expire—sparking bitter disputes over who pays for `$200,000` of expired stock;
3. **Unrecorded "Silent Consumption" (`Ghost Inventory` Shrinkage)**: Clinicians or line workers pull parts from a consignment bin during an emergency without scanning the barcode; six months later, a physical audit reveals `40` missing units (`$140,000`) that the buyer consumed without ever triggering a billing event.

| Evaluation Dimension | **SAP S/4HANA Consignment + Ariba SCC** | **E2open / Kinaxis Collaborative VMI** | **SPS Commerce / TrueCommerce (SBT / EDI 852)** | **Tecsys / Terso Solutions RFID Consignment** |
| :--- | :--- | :--- | :--- | :--- |
| **Core Positioning** | ERP-native off-balance-sheet `Special Stock K`, `MIGO 201 K` withdrawal, and `MRKO ERS` self-billing engine | AI demand-sensing `Min/Max` replenishment and multi-tier inventory balancing platform | Turnkey retail `Scan-Based Trading (SBT)` & `EDI 852/867/861` POS sell-through network | `UHF RFID` smart-cabinet & badge-locked medical/industrial consignment tracker |
| **Best-Fit Scenario** | Global enterprises on SAP S/4HANA requiring strict title-transfer accounting and automated self-billing | CPG, automotive, and semiconductor supply chains managing 10,000+ SKUs across VMI hubs | Consumer brands supplying big-box retailers (Walmart, Home Depot, Lowe's) under SBT | High-value surgical implants, stents, orthopedic screws, and lab reagents in hospitals |
| **Title-Transfer & `ERS` Self-Billing** | ⭐⭐⭐⭐⭐ (Zero GL impact on `101 K` receipt; instant liability + `MRKO ERS` self-invoice on `201 K` withdrawal) | ⭐⭐⭐⭐ (Optimizes replenishment plans; delegates financial settlement to core ERP) | ⭐⭐⭐⭐⭐ (Auto-converts daily retail POS scan feeds into verified self-billing payouts) | ⭐⭐⭐⭐⭐ (Auto-detects removed `UDI` serials within 3s of cabinet door close & bills case) |
| **Anti-Silent-Consumption & `FEFO` Control** | ⭐⭐⭐⭐ (Native batch `FEFO` picking + `MI01 Special Stock K` physical inventory clearing) | ⭐⭐⭐⭐⭐ (Real-time `Days-of-Supply` aging alerts & cross-site rebalancing) | ⭐⭐⭐ (Relies on store POS scan accuracy and periodic physical counts) | ⭐⭐⭐⭐⭐ (**Zero unbilled usage**: continuous 15m `RFID` cabinet census + badge attribution) |

> 💡 **Architect's One-Line Selection Rule**:
> - **Global SAP S/4HANA enterprises needing airtight off-balance-sheet `Special Stock K` accounting and `MRKO Evaluated Receipt Settlement (ERS)`** 👉 Choose **SAP S/4HANA Consignment + Ariba SCC**;
> - **Multi-tier CPG, electronics, and automotive networks needing AI demand-sensing `Min-Max` replenishment** 👉 Choose **E2open or Kinaxis VMI**;
> - **Brands selling into big-box retail stores via `Scan-Based Trading (SBT)` (`EDI 852`)** 👉 Choose **SPS Commerce (or TrueCommerce)**;
> - **MedTech, pharma, and high-value industrial suppliers placing `$1,000+` items in hospital/plant consignment cabinets** 👉 Choose **Tecsys or Terso Solutions (`UHF RFID` Smart Cabinets)**.

---

## 2. 🎯 Architect & Business Stakeholder Q&A (The Tough Questions)

### Q1: Why must a `$500,000` consignment replenishment shipment never post to the buyer's balance sheet or trigger a vendor invoice at dock receipt—and which price applies if the contract price drops between delivery and actual withdrawal?
- **Business Pain Point**: Under `ASC 606-10-55-79` and `IFRS 15`, legal title and control remain with the vendor until the buyer withdraws the item from consignment. Invoicing at ship-in violates revenue recognition rules, and pricing at ship-in rather than withdrawal causes 3-way match failures.
- **Architectural Solution (`Off-Balance-Sheet Special Stock K` + `Withdrawal-Timestamp Price Pinning` + `ERS Self-Billing`)**:
  1. **Zero-GL `Consignment Fill-Up` Gate (`HTTP 422`)**: Dock receipt of consignment goods (`MIGO 101 K`) increments off-balance-sheet quantity only (`$0` general ledger entry). Any vendor `EDI 810` invoice submitted against a `Fill-Up` PO or priced at stale ship-in rates is rejected with `HTTP 422 PREMATURE_CONSIGNMENT_FILLUP_INVOICE_OR_PRICE_MISMATCH_VETO`;
  2. **Consumption-Timestamp Price Lookup & `ERS` Self-Billing**: At the exact timestamp of withdrawal (`MIGO 201 K` or `POS Scan`), the engine queries the active `Consignment Info Record` price tier, transfers legal title, and settles periodically via buyer-generated **Evaluated Receipt Settlement (`ERS / EDI 861`)** without vendor paper invoices.

### Q2: How do we stop a vendor from dumping excess Q4 inventory into our VMI warehouse beyond our needs—and how do we protect the vendor when a buyer leaves custom-ordered consignment stock untouched for 9 months?
- **Business Pain Point**: Uncapped VMI lets vendors stuff buyer warehouses to hit internal shipping quotas, while unrotated or abandoned consignment lots leave vendors holding expired stock.
- **Architectural Solution (`Dynamic Days-of-Supply Min-Max Gate` + `FEFO Picking Lock` + `180-Day Drop-Dead Auto-Buyout`)**:
  1. **Dynamic `Max_DoS` `ASN` Gate (`HTTP 403`)**: Compute `Max_Allowed_Qty` daily from rolling 30-day `EDI 852` consumption velocity (e.g., `Max = 28 Days of Supply`). Any vendor `EDI 856 ASN` where `On_Hand + In_Transit + ASN_Qty > Max_Allowed_Qty` or remaining shelf life `<75%` is rejected pre-shipment with `HTTP 403 VMI_OVER_MAX_STUFFING_OR_FEFO_AGING_BYPASS_VETO`;
  2. **Mandatory `FEFO` Enforcement & `180-Day Drop-Dead` Auto-Transfer**: Lock WMS directed picking to oldest consignment lots first (`FEFO`), and enforce an automated **180-day Drop-Dead buyout rule** (`MIGO 411 K`: auto-converting unconsumed buyer-forecasted stock to buyer-owned inventory and triggering `ERS` payment at Day 180).

### Q3: In hospital surgical suites and factory cribs, workers grab consignment items in a rush and forget to scan them (`Silent Consumption`). How do we eliminate year-end "ghost inventory" write-offs?
- **Business Pain Point**: When physical stock disappears without a `201 K` withdrawal scan, the ERP still shows the units on hand—causing both stockouts (since VMI thinks the bin is full) and unbilled revenue loss for the vendor.
- **Architectural Solution (`UHF RFID Smart-Cabinet Census` + `Custodial Shrinkage Auto-ERS Conversion`)**:
  1. **Continuous `UHF RFID` Delta Sensing**: Badge-unlocked `RFID` cabinets scan all `SGTIN-96 / UDI` tags within 3 seconds of door closure, automatically binding removed serials to the badge holder and active surgical/work order;
  2. **Daily Perpetual-to-Physical Shrinkage Lock (`HTTP 451`)**: Reconcile book consignment against `RFID` / cycle counts daily:
     $$\text{Missing\_Units} = \big(\text{Opening\_VMI} + \text{FillUp\_101K} - \text{Withdrawn\_201K} - \text{Returns\_KA}\big) - \text{Physical\_Count}$$
     If `Missing_Units` exceeds the `0.2%` shrinkage allowance, raise `HTTP 451 UNBILLED_SILENT_CONSUMPTION_OR_SHRINKAGE_BREACH`, pause non-critical replenishment, and auto-convert unrecovered custodial shortages into billable `ERS` withdrawals after a 48-hour recount window.

---

## 3. 🧭 Visual Architecture & Flows

### 3.1 4-Platform Selection Decision Tree

```mermaid
flowchart TD
    A[B2B VMI & Consignment Inventory Platform Selection] --> B{Primary Industry & Consumption Trigger?}
    B -->|Hospital Surgical Implants / High-Value Medical Devices / Lab Reagents| C[Tecsys / Terso Solutions RFID Consignment<br/>UHF RFID Smart Cabinets + 3s UDI Case Billing]
    B -->|Big-Box Retail POS Scan-Based Trading (SBT)| D[SPS Commerce / TrueCommerce EDI 852/861<br/>Automated Daily POS Scan-to-Payout Network]
    B -->|Manufacturing, Industrial MRO & CPG Distribution VMI| E{Primary Need: Core ERP Title Accounting or Multi-Tier Planning?}
    E -->|SAP S/4HANA Core Ledger: Strict Special Stock K & MRKO ERS| F[SAP S/4HANA Consignment + Ariba SCC<br/>Off-Balance-Sheet Fill-Up + 201 K Issue + ERS]
    E -->|Global Multi-Echelon Supply Chain: AI Min-Max Demand Sensing| G[E2open / Kinaxis Collaborative VMI<br/>Dynamic Days-of-Supply Caps + Hub Rebalancing]
```

### 3.2 End-to-End Title-Transfer, `Min-Max` Cap & `RFID` Shrinkage Control Plane

```mermaid
flowchart LR
    subgraph Inbound["Vendor VMI Replenishment (EDI 856)"]
        ASN["Consignment Fill-Up ASN<br/>Title Remains with Vendor"]
    end

    subgraph ControlPlane["B2B Consignment Title & Consumption Control Plane (G1 / G2 / G3)"]
        G2["Gate 2: Dynamic Min-Max & FEFO Lock<br/>Block >28d DoS Stuffing + 180d Buyout (HTTP 403)"]
        G1["Gate 1: Title-Transfer & Price Lock<br/>Block Fill-Up Invoice + Pin Usage Price (HTTP 422)"]
        G3["Gate 3: RFID Delta & Shrinkage Lock<br/>Auto-Bill Missing Stock >0.2% Band (HTTP 451)"]
    end

    subgraph Settlement["Evaluated Receipt Settlement (SAP MRKO / EDI 861)"]
        ERS["Automated Buyer ERS Self-Billing<br/>100% Book-to-Physical Match · Zero Invoice Disputes"]
    end

    ASN --> G2 --> G1 --> G3 --> ERS
```

### 3.3 Off-Balance-Sheet `Fill-Up` to `RFID`-Triggered `ERS` Self-Billing Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as Vendor VMI Agent
    participant Gate as Consignment Title & Min-Max Gate
    participant Cabinet as Buyer VMI Bin / RFID Smart Cabinet
    participant ERP as Buyer SAP S/4HANA (Special Stock K & MRKO)

    Vendor->>Gate: Submit EDI 856 ASN for 200 units (Current On-Hand: 50, Max Cap: 300)
    Gate->>ERP: Gate 2 Approved (250 <= 300 Max); post MIGO 101 K Fill-Up (Qty +200, GL Accounting = $0)
    Note over Cabinet,ERP: Day 12: Clinician/Technician badges into RFID cabinet & removes 15 units (FEFO lot)
    Cabinet->>Gate: Emit UHF RFID withdrawal event (15 units, UDI serials captured)
    Gate->>ERP: Gate 1 triggers MIGO 201 K Goods Issue: transfer title & accrue $2,700 at today's $180 contract price
    ERP-->>Vendor: Execute MRKO ERS run; emit EDI 861 self-billing credit advice & pay $2,700 (Mandate: vmi_cons_r679_optim_409)
```

---

## 4. 📊 4-Platform Comparison Matrix

| Dimension | **SAP S/4HANA + Ariba SCC** | **E2open / Kinaxis VMI** | **SPS Commerce / TrueCommerce** | **Tecsys / Terso RFID** |
| :--- | :--- | :--- | :--- | :--- |
| **Off-Balance-Sheet `K` & `ERS` Self-Billing** | **Kernel-native** (`Special Stock K` + `MRKO` self-billing gold standard) | Syncs consumption events to underlying ERP for settlement | Native retail `Scan-Based Trading (SBT)` settlement | Pushes `UDI` consumption directly to hospital ERP (Workday/SAP) |
| **Dynamic `Min-Max` Demand Sensing** | Rule-based MRP + Ariba forecast collaboration | **Industry-leading** multi-echelon AI demand sensing | Store-level POS velocity replenishment alerts | OR surgical-schedule-driven pre-positioning |
| **Anti-Silent-Consumption (`Ghost Stock`)** | Relies on barcode discipline & `MI01 K` cycle counts | Inventory anomaly detection alerts | Relies on retail POS scan & shrink audits | **100% physical capture** via 3-second `UHF RFID` cabinet scans |
| **`FEFO` & `180-Day Drop-Dead` Buyout** | Native batch `FEFO` + automated `411 K` ownership transfer | Strong shelf-life & cross-hub re-allocation | Retail seasonal return & markdown workflows | Real-time implant expiry tracking (`T-60d` swap alerts) |
| **Pricing (`official_list_price`)** | 3–6 mo setup; Ariba SCC tiered by supplier volume | `$150k–$500k+/yr` enterprise SaaS | `$500–$3,000/mo` by retail trading partner count | `$3k–$8k/cabinet` hardware + cloud SaaS subscription |

---

## 5. 🧪 Consignment Shrinkage & Working-Capital Savings & 7-Card Benchmark Report

> **Provenance & Anonymization**: Metrics below are generated deterministically by `evaluate_b2b_vmi_consignment_consumption_billing_r679_policy` in `lab/webiq_commerce_demo.py` (`provenance="synthetic"`, `independently_reproduced=False`), modeling a `$55M/yr` MedTech and industrial consignment network facing a `$550,000/quarter` silent-consumption shrinkage, over-max expiry, and premature-invoicing dispute pool.

| Card # | Headline-as-Finding | Key Quantitative Evidence & Architectural Finding |
| :---: | :--- | :--- |
| **Card 1** | **HANDS-ON · B2B VMI & CONSIGNMENT ERS** | Quarterly silent-consumption shrinkage, over-max expiry, and invoice dispute bleed drops from **$550,000** to **$308,000**, saving **$242,000/quarter (-44.0%)** with mandate `vmi_cons_r679_optim_409`. |
| **Card 2** | **SCENARIO: HOSPITAL RFID & SAP 201-K ERS** | Blocks an `$80,000` premature `Fill-Up` invoice, rejects an over-max Q4 stuffing `ASN`, and captures `18` unrecorded surgical implants via `RFID` cabinet delta scans. |
| **Card 3** | **WHAT I TESTED (FULL EVALUATION MATRIX)** | Evaluates 4 deterministic states: `HTTP 422` (premature `Fill-Up` invoice / price drift), `HTTP 403` (`>Max_DoS` stuffing / `FEFO` bypass), `HTTP 451` (unbilled silent consumption / shrinkage `>0.2%`), and `HTTP 409/200`. |
| **Card 4** | **UNDER THE HOOD (ERS & SHRINKAGE FORMULA)** | Deterministic verifier: `Unbilled_Shrinkage = (Opening_K + FillUp_101K - Issue_201K - Return_KA) - Physical_RFID_Count`. |
| **Card 5** | **ROBUSTNESS CHECK (PERTURBATION TEST)** | Consumption-timestamp price pinning resolves mid-month tiered contract price changes and `202 K` reversal credits at **100%** accuracy (**0.0 pts** variance). |
| **Card 6** | **LATENCY (RFID CABINET TO SAP MRKO ERS)** | End-to-end `UHF RFID` cabinet door-close census to `SAP MIGO 201 K` withdrawal posting completes in **1.4 s P95**. |
| **Card 7** | **MY TAKE (GOOD FIT VS. NOT FOR)** | ✅ **Good fit**: MedTech implants, big-box retail `SBT`, automotive/electronics VMI hubs; ⛔ **Not for**: One-off spot purchases with non-recurring vendors. |

```chart
{
  "data": {
    "values": [
      { "scenario": "Ungoverned Baseline (Silent Shrinkage + Stuffing Expiry + Disputes)", "category": "Quarterly Consignment Bleed (USD)", "amount": 550000 },
      { "scenario": "Governed 201K/ERS + Min-Max Cap + RFID True-Up Plane", "category": "Quarterly Consignment Bleed (USD)", "amount": 308000 },
      { "scenario": "Quarterly Recovered Unbilled Usage & Avoided Expiry (-44%)", "category": "Quarterly Net Savings (USD)", "amount": 242000 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "amount": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "B2B Consignment ERS Title Lock, Min-Max Cap & RFID True-Up Save $242,000/Qtr (-44%)",
    "subtitle": "Deterministic simulation across a $550,000 quarterly VMI shrinkage & expiry bleed pool (synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "amount",
      "color": "category"
    }
  }
}
```

---

## 6. 🛠️ Production Readiness & Risk Review Checklist

- [ ] **1. Off-Balance-Sheet `Special Stock K` Isolation & Withdrawal-Only `ERS` Billing (`HTTP 422`)**: Are `Fill-Up` receipts blocked from posting GL liabilities or accepting vendor `EDI 810` invoices, with `ERS` self-billing triggered strictly on `201 K` / `POS` withdrawal at that day's active contract price?
- [ ] **2. Rolling `EDI 852` `Min-Max Days-of-Supply` `ASN` Gate (`HTTP 403`)**: Are inbound vendor replenishment `ASNs` rejected automatically when projected on-hand inventory exceeds the contractual `Max_DoS` ceiling?
- [ ] **3. Mandatory `FEFO` Picking & `180-Day Drop-Dead` Auto-Buyout (`HTTP 403`)**: Does the WMS enforce oldest-lot-first picking and automatically convert unconsumed custom consignment stock to buyer-owned inventory at Day 180?
- [ ] **4. `UHF RFID` / Daily Book-to-Physical Reconciliation & Shrinkage Auto-Billing (`HTTP 451`)**: Are unrecorded silent withdrawals (`Book_K - Physical > 0.2%`) automatically flagged and converted into billable `ERS` settlements?
- [ ] **5. Custodial Bailee Insurance & `UDI` Lot Traceability**: Does the master VMI contract define custodial damage/theft liability while maintaining serial/lot traceability from cabinet withdrawal to end-use?
