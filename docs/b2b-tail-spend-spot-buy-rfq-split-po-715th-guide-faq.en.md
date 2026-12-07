# 🏆 715th Bilingual SA Decision Guide Milestone: Enterprise B2B Tail-Spend & Spot-Buy Automation, Autonomous `3-Bid RFQ`, Anti-Split-PO Structuring Lock & Ghost-Vendor `COI` Shield Guide: `Fairmarkit` vs. `SAP Ariba Spot Buy + Amazon Business PunchOut` vs. `Coupa Advantage` vs. `Zip Intake-to-Pay / Globality` Selection & Deterministic Control Plane Architecture

> **Language / 语言切换**: **[中文 (`b2b-tail-spend-spot-buy-rfq-split-po-715th-guide-faq.md`)](b2b-tail-spend-spot-buy-rfq-split-po-715th-guide-faq.md)** | **English (Current)**  
> **End-to-End Navigation**: **[📚 Full SA Decision Guide Catalog (715 Bilingual FAQs)](index.en.md)** · **[🚀 Interactive SA Workbench (489 Policy Sandboxes)](../live-demo.en.html)** · **[📊 7-Card Benchmark Deck](../benchmark-cards.en.html)**  
> **Milestone Badge**: **🏆 715th Bilingual SA Decision Guide Major Milestone (156th Pillar-4 Guide) · Round 596 Research · 1,039th Architecture SVG · 489th Interactive Policy Sandbox · 1,593rd Deterministic Unit Test**

![B2B Tail-Spend Spot Buy, 3-Bid RFQ & Anti-Split-PO Evasion Control Plane](../assets/svg/1039-b2b-tail-spend-spot-buy-rfq-split-po-715th-guide-2026-12-08.svg)

---

## 📌 1. Executive Summary & Selection Verdict

In large manufacturing, retail, technology, and healthcare enterprises, **B2B Tail Spend & Spot Buys** (`$500–$50,000` non-catalog purchases across MRO spare parts, IT peripherals, marketing collateral, and tactical services) represent **`20%` of total spend dollar volume but `80%` of total purchase orders (`POs`) and active suppliers**. Because human category managers cannot manually negotiate thousands of small requisitions, enterprises deploy **Autonomous Tail-Spend & Spot-Buy Procurement Agents**. However, without a deterministic **catalog redirect, rolling anti-split-PO structuring lock, and HR-to-Vendor Conflict-of-Interest (`COI`) control plane**, autonomous spot buying triggers three severe financial and compliance failures:
1. **Split-PO Approval Structuring (`Evasion`) & Off-Contract Maverick Spend**: To bypass a `$10,000` VP approval threshold, a requester instructs the procurement agent to submit three consecutive `$9,500` purchase requisitions (`$28,500` total) within 48 hours; or submits a free-text requisition for 10 monitors at full retail price instead of routing to the enterprise's `35%-off` contracted `cXML PunchOut` catalog;
2. **Single-Bid Maverick Overpricing & `$1,400/Vendor` ERP `VMF` Onboarding Bloat**: Awarding an `$8,500` non-catalog purchase to a single requester-picked vendor without soliciting **`>= 3` competitive bids (`3-Bid RFQ`)** results in `15%–40%` price inflation; worse, onboarding a one-time `$600` vendor into the ERP **Vendor Master File (`VMF`)** costs an industry-average **`$1,400`** in KYB, tax, bank-verification, and maintenance overhead;
3. **Employee-to-Vendor Conflict-of-Interest (`COI`) & Ghost-Vendor Shell Fraud**: A rogue insider incorporates a shell LLC whose address, phone number, or bank routing matches their `Workday HR` record (or emergency contact) and routes recurring `$4,800` "consulting" spot-buy POs to steal corporate funds.

| Commercial Scenario & Procurement Tier | Primary Tail-Spend & Spot-Buy Stack | Alternative / Complement | Core Architectural Rationale (SA Verdict) |
|---|---|---|---|
| **Mid-Ticket Non-Catalog Goods, MRO & Tactical Services (`$1,000–$100,000` Autonomous `3-Bid RFQ`)** | **`Fairmarkit` (`Autonomous Tail-Spend RFQ`)** | `Arkestro / Keelvar` | Intercepts free-text ERP purchase requisitions (`PRs`), automatically matches and solicits **`>= 3` qualified supplier bids (`11%–16%` average savings)**, and settles one-time tail vendors through **`Fairmarkit Pay` (`Master MoR`)** with zero ERP `VMF` bloat. |
| **Standardized IT Peripherals, Office Supplies & Industrial MRO (`$50–$10,000`)** | **`SAP Ariba Spot Buy` + `Amazon Business / Grainger cXML PunchOut`** | `Coupa Open Buy + Mercateo` | `Level-2 cXML PunchOut` redirects free-text searches directly to contracted corporate catalog SKUs with automated PO flip and consolidated monthly tax invoicing. |
| **Pre-Negotiated Group Purchasing (`GPO`) Discounts & Instant Single-Use Virtual Card Settlement** | **`Coupa Advantage` + `Coupa Pay Virtual Cards`** | `Jaggaer + Bottomline` | Unlocks pre-negotiated community volume discounts and pays one-time spot vendors via single-use `JIT Virtual Cards (VCNs)` without creating permanent ERP vendor bank records. |
| **Conversational Enterprise Intake & Cross-Functional SOW Orchestration** | **`Zip Intake-to-Pay` / `Globality (Glo AI)`** | `Oro Labs / Tropic` | Turns natural-language employee requests into structured SOWs while running parallel InfoSec, Legal, Budget, and anti-split-PO approval workflows. |

---

## 🎯 2. The Tough Questions (Business & Architect Q&A)

### Q1: Corporate policy requires VP sign-off on any purchase `>=$10,000`. How do we stop employees or agents from splitting a `$28,500` purchase into three `$9,500` requisitions across three days—or typing free-text PRs to dodge contracted `PunchOut` catalogs?
* **Commercial Pain Point & Stateless Single-PR Blindness**:
  Stateless approval rules (`if pr.amount < 10000: auto_approve()`) are trivially bypassed when an employee submits multiple sub-threshold requisitions to the same vendor or for the same project within a week.
* **Deterministic Architectural Fix (`Semantic Catalog Redirect + 14-Day Rolling Cumulative Spend Window` · `HTTP 422`)**:
  1. **Vector Catalog Intercept (`Sim >= 0.88`)**: Before allowing any free-text non-catalog requisition, query contracted `Level-2 cXML PunchOut` catalogs (`Amazon Business / Dell / Grainger`); if an in-stock contracted equivalent exists (`cosine_similarity >= 0.88`), block the free-text PR and redirect to the `35%-off` contracted SKU;
  2. **Rolling `14-Day` Multi-Dimensional Cumulative Approval Lock**: Compute effective approval tier across a trailing `14-day (336-hour)` window grouped by `Cost_Center (or Requester) + Parent_Vendor_LEI (or 4-Digit UNSPSC Category)`:
     $$\text{Effective\_Approval\_Amount} = \text{Current\_PR\_Cents} + \sum_{\tau \in [t - 14\text{d}, t]} \text{PR\_Cents}(\text{CostCenter},\; \text{Vendor\_LEI} \lor \text{UNSPSC}_4)$$
     Once cumulative 14-day spend crosses `$10,000`, the control plane raises `HTTP 422 SPLIT_PO_APPROVAL_EVASION_OR_OFF_CONTRACT_MAVERICK_PR_VETO` and escalates all linked requisitions for VP approval.

### Q2: For true non-catalog purchases (`$1,000–$50,000`), how do we prevent single-source overpricing by a requester's favored vendor, and avoid spending `$1,400` in administrative overhead to onboard a one-time `$600` vendor into SAP?
* **Commercial Pain Point & Single-Bid Markup + `VMF` Pollution**:
  Requesters naturally attach a single high-priced quote from a familiar supplier; meanwhile, adding thousands of one-time tail vendors to the ERP Vendor Master File (`VMF`) costs `$1,400` per vendor in compliance/tax/bank setup and creates dormant fraud vectors.
* **Deterministic Architectural Fix (`Autonomous 3-Bid RFQ + Master Vendor MoR / Single-Use VCN Settlement` · `HTTP 403`)**:
  1. **Mandatory Autonomous `3-Bid RFQ` on Non-Catalog Spend `>=$1,000`**: Block single-bid PO creation on non-catalog requisitions `>=$1,000` (unless backed by a verified patent/OEM `Sole_Source_Exemption_Token`). `Fairmarkit` automatically dispatches structured RFQs to `>= 3` qualified suppliers and selects the lowest `Landed-TCO` compliant bid;
  2. **Zero-`VMF` Settlement via `Master Vendor MoR` or Single-Use `JIT VCN`**: Vendors with `< 3` annual transactions and `< $15,000` annual volume are blocked from permanent ERP `VMF` creation (`HTTP 403 SINGLE_BID_OVERPRICING_OR_VMF_ONBOARDING_BLOAT_VETO`) and settled through a single pre-onboarded **`Master Vendor MoR` (`Fairmarkit Pay / Ariba Spot Buy`)** or a single-use **`JIT Virtual Card`**.

### Q3: How do we catch an insider employee who sets up a shell LLC ("Apex Marketing LLC") using their spouse's address or secondary phone number and approves recurring `$4,500` tail-spend POs to themselves?
* **Commercial Pain Point & Tail-Spend Ghost-Vendor Embezzlement**:
  Tail spend is the #1 target for internal billing schemes because individual invoices sit below executive review thresholds.
* **Deterministic Architectural Fix (`Workday HR ↔ Vendor UBO Entity-Resolution Graph & Shell-Company Gate` · `HTTP 451`)**:
  1. **Zero-Knowledge `HR-to-Vendor UBO` Graph Cross-Check**: Before dispatching any RFQ or payment to a non-catalog vendor, cross-hash normalized `Street_Address / Phone / Bank_Routing_Account / Tax_ID_SSN` of the vendor's Ultimate Beneficial Owners (`UBOs`) against `Workday / SuccessFactors HR` records for all current and recently departed (`24-month`) employees and emergency contacts;
  2. **Newly Incorporated Shell-Company Gate**: Any vendor matching an HR attribute or incorporated `< 90 days` ago without a verified `20-character LEI / DUNS` and commercial physical address triggers `HTTP 451 EMPLOYEE_VENDOR_COI_GHOST_SHELL_COMPANY_BREACH` and freezes payout.

---

## 🧭 3. Visual Architecture & Deterministic Flows

### 3.1 Enterprise B2B Tail-Spend & Spot-Buy Platform Selection Tree

```mermaid
flowchart TD
    A["🛒 Enterprise Selecting B2B Tail-Spend & Spot-Buy Platform"] --> B{"Spend Category Profile &<br/>Primary Procurement Bottleneck?"}
    B -- "$1,000–$100,000 Industrial MRO & Non-Catalog Goods<br/>Needs Autonomous 3-Bid RFQ & Master MoR Pay" --> C["✅ Option 1: Fairmarkit (Autonomous Tail-Spend RFQ)<br/>AI Solicits >=3 Supplier Bids + Fairmarkit Pay Master MoR"]
    B -- "$50–$10,000 Standardized IT, Office & MRO Supplies<br/>Needs Contracted Catalog Redirect & Consolidated Tax Invoice" --> D["✅ Option 2: SAP Ariba Spot Buy + Amazon Business<br/>Level-2 cXML PunchOut Redirect + Automated PO Flip"]
    B -- "Mid-Market Seeking Pre-Negotiated GPO Discounts<br/>& Instant Single-Use Virtual Card Settlement" --> E["✅ Option 3: Coupa Advantage + Coupa Pay VCN<br/>Community GPO Pricing + Zero-VMF JIT Virtual Cards"]
    B -- "Cross-Functional SaaS / Marketing / Service Intake<br/>Needs Conversational SOW Scoping & Parallel Reviews" --> F["✅ Option 4: Zip Intake-to-Pay / Globality<br/>AI SOW Builder + Parallel InfoSec/Legal/Finance Canvas"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 Catalog Redirect, 14-Day Anti-Split Lock, `3-Bid RFQ` & `HR-COI` Architecture

```mermaid
flowchart LR
    subgraph Intake ["1. Intake & Catalog Intercept Layer"]
        I1["Vector Catalog Matcher (Sim >= 0.88)<br/>Redirects to 35%-Off PunchOut SKU"]
        I2["14-Day Anti-Split Lock (HTTP 422)<br/>Cumulative Vendor/UNSPSC >=$10k -> VP"]
    end

    subgraph Control ["2. Deterministic 3-Bid RFQ & COI Control Plane"]
        C1["Autonomous 3-Bid RFQ Gate (HTTP 403)<br/>>=$1k Non-Catalog Requires >=3 Bids"]
        C2["HR ↔ Vendor UBO Graph (HTTP 451)<br/>Blocks Employee COI & <90d Shell LLCs"]
        C3["Master MoR / JIT VCN Router<br/>Prevents $1,400 One-Time VMF Bloat"]
    end

    subgraph Settle ["3. ERP General Ledger & Settlement"]
        S1["Master Vendor MoR Consolidated Invoice<br/>Zero New ERP Vendor Onboarding"]
        S2["SAP S/4HANA / Oracle / Coupa<br/>Automated PO & 3-Way Match"]
    end

    I1 --> I2 --> C1 --> C2 --> C3
    C3 --> S1 --> S2

    style Control fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 Anti-Split-PO Verification, Autonomous `3-Bid RFQ` & `Master MoR` Settlement Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Req as Business Requester
    participant Gate as Tail-Spend & Anti-Fraud Control Plane
    participant RFQ as Fairmarkit / 3-Bid Sourcing Engine
    participant ERP as Enterprise ERP & Workday HR Graph

    Req->>Gate: 1. Submit $8,500 Free-Text Non-Catalog Purchase Requisition (PR)
    Gate->>Gate: 2. Check Contracted PunchOut Catalogs: Confirm True Non-Catalog Spec
    Gate->>ERP: 3. Sum Trailing 14-Day CostCenter + Vendor/UNSPSC Spend (HTTP 422 Anti-Split Lock)
    Gate->>RFQ: 4. Spend >= $1,000: Auto-Dispatch RFQ to 4 Qualified Suppliers (Block Single-Bid, HTTP 403)
    RFQ-->>Gate: 5. Collect 3 Compliant Bids ($8,500 vs. $7,600 vs. $7,150 Best Landed TCO)
    Gate->>ERP: 6. Run Workday HR ↔ Winning Vendor UBO Address/Phone/Bank COI Graph Check (HTTP 451)
    Gate->>ERP: 7. One-Time Tail Vendor Detected: Route via Master MoR / JIT VCN (Zero VMF Bloat, HTTP 409)
    ERP-->>Req: 8. Issue PO at $7,150 ($1,350 Bid Savings + $1,400 VMF Onboarding Saved)
```

---

## 📊 4. 4-Platform Enterprise B2B Tail-Spend & Spot-Buy Selection Matrix

| Evaluation Dimension | `Fairmarkit` | `SAP Ariba Spot Buy` (`+ Amazon Business`) | `Coupa Advantage` (`+ Coupa Pay`) | `Zip Intake-to-Pay` / `Globality` |
|---|---|---|---|---|
| **Primary Spend Sweet Spot** | `$1,000–$100,000` Industrial MRO & Non-Catalog RFQs | `$50–$10,000` Standardized IT, Office & MRO | Pre-Negotiated GPO Catalogs & VCN Pay | Conversational Intake & Complex Services SOW |
| **Autonomous `3-Bid RFQ` Engine** | **Best-in-class AI spec extraction & multi-bid RFQ** | Marketplace catalog comparison focus | Quick-quote + community price benchmarks | `Globality` excels at AI service SOW bidding |
| **Catalog Redirect & Anti-Split Lock** | Intercepts free-text ERP PRs into RFQs/catalogs | **Native `Guided Buying` `cXML PunchOut` redirect** | Real-time budget & contract compliance | Visual cross-window cumulative approval flows |
| **Zero-`VMF` Tail Settlement** | **`Fairmarkit Pay` single `Master MoR` invoicing** | Consolidated Amazon Business single vendor | **Native `Coupa Pay` single-use `JIT VCNs`** | Integrates with ERP/card rails to gate VMF |
| **Official Pricing (`official_list_price`)** | Enterprise subscription ~**`$100,000+/yr`** (`4x–8x` ROI) | `SAP Ariba` license + `Amazon Business Prime` | Spend-volume tiered SaaS subscription | Per-employee / module enterprise license |

---

## 🧪 5. Competitive-Bid/Zero-VMF Modeling & 7-Card Benchmark Report (4:5 Portrait Standard)

> **Provenance & Honesty Disclosure**:
> - Platform licensing models reflect publicly documented enterprise tiers (`official_list_price`);
> - Control-plane interception and quarterly savings metrics are produced by the deterministic evaluator `evaluate_b2b_tail_spend_spot_buy_715th_guide_policy` in `lab/webiq_commerce_demo.py` (modeling a `$460,000` quarterly exposure pool across split-PO approval evasion / off-contract maverick purchases, single-bid markup + `$1,400/vendor` ERP `VMF` onboarding bloat, and employee-vendor `COI` ghost-company fraud), explicitly labeled `provenance = "synthetic"` and `independently_reproduced = False`.

```chart
{
  "data": {
    "values": [
      { "scenario": "1. Unchecked Split POs + Single-Bid Markups + Full VMF Onboarding", "category": "Quarterly Maverick Overpay, VMF Bloat & Ghost-Vendor Loss ($K)", "value": 460.0 },
      { "scenario": "2. Static Single-PR Limit Only (No 14d Window or HR COI Graph)", "category": "Quarterly Maverick Overpay, VMF Bloat & Ghost-Vendor Loss ($K)", "value": 358.0 },
      { "scenario": "3. 14d Anti-Split + Autonomous 3-Bid RFQ + Master MoR (HTTP 409)", "category": "Quarterly Maverick Overpay, VMF Bloat & Ghost-Vendor Loss ($K)", "value": 262.2 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "14-Day Anti-Split Lock + 3-Bid RFQ + Master MoR Saves $197.8K/Quarter (-43%)",
    "subtitle": "Quarterly Maverick Overpay, VMF Onboarding Bloat & Ghost-Vendor Fraud ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 Visual Report Mapping (`EvaluateB2bTailSpendSpotBuy715thGuide`)

| Card # | Headline-as-Finding | Core Quantitative / Architectural Takeaway |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · B2B TAIL SPEND & 3-BID RFQ`)** | **14-Day Anti-Split Lock + Autonomous 3-Bid RFQ + Master MoR Cuts Quarterly Tail-Spend Bleed by 43% (`$197,800` Saved)** | On a `$460,000` quarterly risk pool, deterministic `HTTP 422 / 403 / 451` gates reduce net execution cost to `$262,200` (`mandate_token = "b2b_tail_715th_optim_409"`). |
| **Card 2 (`2 / 7` · `SCENARIO: 3x $9.5K SPLIT PO & $8.5K RFQ`)** | **Blocks 3×`$9,500` Split-PO Structuring and Compresses an `$8,500` Single-Bid Requisition Down to `$7,150` via 3-Bid RFQ** | Action pill: `Confirm` (`HTTP 409`); settles one-time supplier via `Master MoR` to eliminate `$1,400` ERP `VMF` onboarding cost. |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 Deterministic States Verified: Baseline `200`, Split-PO/Off-Contract `422`, Single-Bid/VMF Bloat `403`, Ghost Vendor `451`, Optimized `409`** | Verified by `test_b2b_tail_spend_spot_buy_715th_guide_selection` in `tests/test_webiq_commerce_demo.py`. |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **Contract `B2bTailSpendSpotBuy715thGuidePolicyInput` & Evaluator `evaluate_b2b_tail_spend_spot_buy_715th_guide_policy`** | Strict deterministic precedence (`451 -> 403 -> 422 -> 409 -> 200`) with zero external network calls. |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **Zero-Floor Clamping on Negative Exposure & Fraud Precedence (`451 > 403 > 422`) Under Concurrent Faults** | Any `Workday HR ↔ Vendor UBO` address/phone/bank match deterministically triggers `HTTP 451` even on the lowest-priced bid. |
| **Card 6 (`6 / 7` · `LATENCY`)** | **Sub-Millisecond (`< 0.18ms`) In-Memory 14-Day Cumulative Rollup & `HR-to-Vendor` Hash Graph Lookup** | Intercepts split requisitions and insider shell vendors before dispatching external RFQs. |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: Enterprise MRO, tactical IT/marketing & spot buys; `⛔ Not for`: Direct BOM strategic raw materials** | Explicitly labeled `provenance: "synthetic"` and `independently_reproduced: False`. |

---

## 🛠️ 6. Production Risk & Architecture Review Checklist

- [ ] **[Rolling `14-Day` Anti-Split-PO Lock & Catalog Redirect (`HTTP 422`)]** Does the intake engine aggregate trailing 14-day spend by `Cost_Center + Parent_Vendor_LEI / 4-Digit UNSPSC` to block split-PO approval evasion, while redirecting free-text requests with `>=0.88` similarity to contracted `cXML PunchOut` catalogs?
- [ ] **[Autonomous `3-Bid RFQ` & `Master MoR` Settlement (`HTTP 403`)]** Do non-catalog requisitions `>=$1,000` automatically solicit `>= 3` competitive bids, and are one-time suppliers (`<3 orders/yr`) settled via a `Master Vendor MoR` or single-use `JIT VCN` without polluting the ERP `VMF`?
- [ ] **[`Workday HR ↔ Vendor UBO` Conflict-of-Interest Graph (`HTTP 451`)]** Are vendor street addresses, phone numbers, bank accounts, and beneficial owner tax IDs cross-hashed against current and recently departed (`24-month`) employee HR records to block ghost-vendor self-dealing?
- [ ] **[Sole-Source Patent/OEM Exemption Audit Trail]** When a requester claims a single-source exemption from the `3-Bid RFQ` rule, does the system require a signed Legal/Engineering OEM exclusivity attestation?
- [ ] **[Quarterly Tail-to-Catalog Graduation Loop]** Does the procurement agent automatically flag recurring spot-buy items (`>=20 orders/yr` or `>=$50k/yr`) for graduation into contracted `PunchOut` catalogs?
