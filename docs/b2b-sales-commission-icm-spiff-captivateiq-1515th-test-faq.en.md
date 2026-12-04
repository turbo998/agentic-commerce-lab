# 🏆 Enterprise B2B Sales Commission (`ICM / SPM`), `50/50 Cash-Collected` Split Vesting, `90-Day` Churn Clawback & `FASB ASC 340-40` Amortization Agent Selection: `Salesforce Spiff` vs. `CaptivateIQ` vs. `Xactly Incent` vs. `QuotaPath` Architecture Guide (🏆 1,515th Deterministic Unit Test Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing Incentive Compensation Management (`ICM / SPM`) engines, margin-aligned discount decelerators, and automated `FASB ASC 340-40 / IFRS 15` commission capitalization ledgers for B2B SaaS and enterprise technology vendors
> - **Core Scenarios**: An Account Executive (`AE`) granting a desperate `45%` end-of-quarter discount to close a credit-risky buyer on a `$200,000` contract, collecting `100%` of their `$20,000` commission on signature day before the buyer defaults on the `Net-60` invoice (**paying cash commissions on uncollected bad debt**); four sales roles (`AE + SE + Channel Manager + CSM`) all claiming full credit on the same deal, pushing total commission payout to `34%` of `ACV`; and finance teams manually tracking multi-year commission amortization in fragile spreadsheets that fail `FASB ASC 340-40` audit checks
> - **Milestone Badge**: **🏆 Historic 1,515th Deterministic Unit Test Major Milestone (Round 518 · #637 · SVG #961 · Sandbox #411)**
> - **Language / 双语版本**: [**English (Current)**](b2b-sales-commission-icm-spiff-captivateiq-1515th-test-faq.en.md) | [**中文 (`b2b-sales-commission-icm-spiff-captivateiq-1515th-test-faq.md`)**](b2b-sales-commission-icm-spiff-captivateiq-1515th-test-faq.md)

![Enterprise B2B Sales Commission ICM, 50/50 Vesting & ASC 340-40 Architecture](../assets/svg/961-b2b-sales-commission-icm-asc340-1515th-test-2026-12-05.svg)

---

## 1. 📌 Executive Summary

Sales commissions represent the largest variable customer-acquisition cost (`10%–20%` of new `ACV`) in B2B software. Paying `100%` of commissions upon CRM `Closed-Won` signature without tying payouts to **`ERP` cash collection** and **pocket gross margin** creates severe moral hazard. Solution Architects must enforce three deterministic `ICM` and revenue-accounting gates:
1. **`50% Booking / 50% ERP Cash-Collected` Split Vesting + Margin-Aligned Discount Decelerator**: Never release `100%` of cash commissions at contract signature. Vest `50%` upon countersigned booking and hold the remaining `50%` in `LOCKED_AWAITING_CASH` until the `ERP` (`NetSuite / SAP`) confirms full invoice payment; simultaneously apply a **Discount Decelerator** that scales down the commission rate (`0.5x`) whenever rep discounting exceeds `20%` (`HTTP 422`);
2. **Deal-Level Multi-Role Overlay Cap (`Sum(AE + SE + Partner + CSM) <= 18.0% Net ACV`) & Automated `90-Day` Churn Clawback**: Cap total multi-role commission payouts per opportunity at `18.0%` of net `ACV`, and automatically post a negative clawback entry against the rep's next payroll draw if the customer cancels or defaults within `90 days` (`HTTP 403`);
3. **Contract-Level `FASB ASC 340-40 / IFRS 15` Daily Straight-Line Capitalization (`36–60 Months`) & Immediate Churn Impairment**: Automatically capitalize incremental contract acquisition commissions and amortize them daily over the expected customer benefit period (`36–60 months`), while immediately writing off unamortized balances in the exact month a customer churns (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Native Salesforce `CPQ` Live Commission Previews & Built-In `ASC 340-40` Ledgers**: Choose **`Salesforce Spiff`**;
- **Multi-Source Usage (`Snowflake`) + `ERP` Cash-Collected `SmartGrid` Modeling**: Choose **`CaptivateIQ`**;
- **Global Enterprise (`5,000+` Reps) Territory Hierarchies, Draw Recovery & `SOX` Audits**: Choose **`Xactly Incent`**;
- **Fast Mid-Market `HubSpot / Salesforce + Stripe` Paid-Invoice Triggers**: Choose **`QuotaPath`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we stop reps from giving away `40%` discounts or signing uncreditworthy buyers just to hit quarter-end quota and collect upfront cash commissions?
- **Root Cause**: Paying `100%` commission on gross booked `ACV` at signature without waiting for invoice collection or penalizing deep discounts.
- **Deterministic Architectural Redline (`HTTP 422 UNCOLLECTED_BOOKING_100PCT_PAYOUT_OR_MISSING_DISCOUNT_DECEL_BREACH`)**:
  1. **`50/50` Booking-to-Cash Split Vesting**: Release the second `50%` tranche only after `ERP_Invoice_Status == PAID_IN_FULL`;
  2. **Margin-Aligned Discount Decelerator Curve**: Step down the effective commission rate proportionally for every discount percentage point above the standard `15%–20%` corridor (`HTTP 422`).

### Q2: How do we prevent four overlapping sales roles from pushing single-deal commission cost to `34%` of `ACV`, and how do we recover payouts on early churn?
- **Root Cause**: Uncapped additive overlay rules and manual spreadsheet clawback tracking.
- **Deterministic Architectural Redline (`HTTP 403 MULTI_ROLE_OVERLAY_ABOVE_18PCT_CAP_OR_UNCLAWED_90D_CHURN_VETO`)**:
  1. **Hard `<= 18.0% Net ACV` Deal-Level Commission Envelope**: Verify `Sum(All_Payee_Splits) <= 0.18 * Net_ACV` prior to payroll export;
  2. **Automated `90-Day` Cancellation/Default Clawback**: Subscribe to billing cancellation and `AR > 90d` delinquency webhooks to automatically insert negative clawback ledger rows (`HTTP 403`).

### Q3: How do we eliminate `FASB ASC 340-40` audit deficiencies caused by manual commission amortization spreadsheets?
- **Root Cause**: Expensing multi-year commissions upfront or failing to impair capitalized assets when customers churn early.
- **Deterministic Architectural Redline (`HTTP 451 UNCAPITALIZED_ASC340_40_OR_MISSING_CHURN_IMPAIRMENT_BREACH`)**:
  1. **Automated Contract-Level Daily Amortization & Churn Impairment**: Generate exact daily `ASC 340-40` amortization schedules (`36–60 months`) and trigger immediate unamortized asset write-offs upon subscription termination (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + `ICM & ASC 340-40` Control Plane + Sequence)

### 3.1 Enterprise B2B Sales Commission (`ICM / SPM`) Platform Selection Decision Tree
```mermaid
flowchart TD
    A[Enterprise B2B Sales Commission ICM & ASC 340-40 Selection] --> B{Org Scale, CRM/ERP Stack & Plan Complexity?}
    B -->|Salesforce CPQ Native Stack<br/>Needs real-time rep commission preview on quotes & built-in ASC 340-40| C["Salesforce Spiff<br/>(In-quote discount decelerator preview + native ASC 340-40 ledger)"]
    B -->|Hybrid Subscription + Consumption Usage Models<br/>Needs flexible multi-source (Snowflake + NetSuite) modeling| D["CaptivateIQ<br/>(SmartGrid calculation engine + automated ERP cash-collected sync)"]
    B -->|Global Enterprise (5,000+ Payees)<br/>Needs complex hierarchy roll-ups, recoverable draws & SOX controls| E["Xactly Incent<br/>(Enterprise territory/quota management + strict SOX audit trails)"]
    B -->|High-Growth Mid-Market (HubSpot / Salesforce + Stripe)<br/>Needs rapid setup & automated paid-invoice triggers| F["QuotaPath<br/>(Turnkey Stripe/ERP paid-invoice triggers + rep payout simulator)"]
```

### 3.2 End-to-End `50/50` Cash Vesting, Discount Decelerator, `<=18%` Cap & `ASC 340-40` Control Plane
```mermaid
flowchart LR
    subgraph Triggers["CRM Booking, ERP Cash & Churn Events"]
        E1["CRM Closed-Won: $200k ACV (12% Discount)"]
        E2["ERP Event: Cash Received / Day-65 Early Churn"]
    end

    subgraph ControlPlane["Deterministic ICM & ASC 340-40 Control Plane"]
        G1["Gate 1: 50/50 Cash-Collected Vest & Discount Decel<br/>Hold 50% until ERP cash + penalize deep discounts (HTTP 422)"]
        G2["Gate 2: <=18% Multi-Role Cap & 90d Clawback<br/>Cap AE+SE+Partner splits + auto-clawback churn (HTTP 403)"]
        G3["Gate 3: FASB ASC 340-40 Daily Amortization Gate<br/>Capitalize over 36-60m + impair on early churn (HTTP 451)"]
    end

    subgraph Ledger["Reconciled Payroll & Audit-Clean ERP GL"]
        L1[Zero Bad-Debt Payout + Protected Margin + SOX Compliant]
    end

    E1 --> G1 --> G2 --> G3
    E2 --> G1 & G2 & G3
    G3 -->|HTTP 409/200 Verified Commission & GL Posting| L1
```

### 3.3 `50/50` Cash-Collected Split Release, `90-Day` Churn Clawback & `ASC 340-40` Impairment Sequence
```mermaid
sequenceDiagram
    autonumber
    participant CRM as Salesforce CPQ / CRM
    participant G as ICM & ASC 340-40 Control Plane
    participant ERP as NetSuite / SAP AR & General Ledger
    participant PAY as Payroll & ASC 340-40 Sub-Ledger

    CRM->>G: 1. Closed-Won: $100,000 ACV deal (10% discount, AE 10% = $10,000; total overlay 15% <= 18% cap)
    G->>PAY: 2. Vest first 50% ($5,000); lock 50% ($5,000) awaiting ERP cash; start 36m ASC 340-40 schedule (prevent HTTP 422/403)
    ERP->>G: 3. Day 30: Customer pays $100,000 invoice in full -> Unlock remaining 50% ($5,000)
    Note over CRM,PAY: Exception Branch: Another customer cancels at Day 65
    ERP->>G: 4. Emit Day-65 cancellation event (within 90d clawback window)
    G->>PAY: 5. Post -$5,000 clawback deduction to next draw & immediately write off unamortized ASC 340-40 asset (HTTP 409)
```

---

## 4. 📊 4-Platform Enterprise B2B Sales Commission (`ICM / SPM`) Comparison Matrix

| Evaluation Dimension | `Salesforce Spiff` | `CaptivateIQ` | `Xactly Incent` | `QuotaPath` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Native Salesforce `CPQ` commission preview & `ASC 340-40` | Flexible multi-source (`Snowflake + ERP`) `SmartGrid` plans | Global enterprise `5,000+` rep hierarchies & `SOX` compliance | Mid-market rapid setup & `Stripe / ERP` paid-invoice triggers |
| **`50/50` ERP Cash Vesting & Decelerators** | **Best-in-Class** (live in-quote decelerator impact for reps) | **Best-in-Class** (native ERP cash-receipt split vesting) | **Best-in-Class** (complex multi-tier margin & aging matrices) | **Best-in-Class** (native Stripe/NetSuite invoice-paid triggers) |
| **`<=18%` Overlay Cap & `90d` Clawbacks** | **Best-in-Class** (automated team split caps & credit reversals) | **Best-in-Class** (dynamic deal-cap formulas & clawback rules) | **Best-in-Class** (enterprise recoverable draw & clawback engine) | Strong (clear split caps & automated refund clawbacks) |
| **`FASB ASC 340-40` Amortization Ledger** | **Best-in-Class** (turnkey contract-level daily amortization & GL) | **Best-in-Class** (built-in `ASC 340-40` capitalization & write-offs) | **Best-in-Class** (enterprise accounting compliance module) | Exports data for ERP amortization |
| **Reference Pricing (`official_list_price`)** | `$65–$95/commissioned user/mo` | Enterprise per-payee annual subscription | Enterprise SPM platform fee + implementation | `$30–$55/user/mo` transparent tiers |

---

## 5. 🧪 `50/50` Cash Vesting, Overlay Cap & `ASC 340-40` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_sales_commission_1515th_test_policy` in `lab/webiq_commerce_demo.py` modeling a `$480,000/quarter` uncollected-deal commission payout, unpenalized deep-discount margin bleed, multi-role overlay double-counting, and `ASC 340-40` audit restatement risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$480,000/quarter` bad-debt commission payout, deep-discount erosion, overlay stacking, and `ASC 340-40` audit risk pool, enforcing `50/50` Cash Vesting + Discount Decelerators + `<=18%` Overlay Caps cuts net loss to `$278,400`, **saving `$201,600/quarter` (`-42.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks paying `100%` commission prior to ERP cash collection or without discount decelerators (`HTTP 422`), vetoes multi-role overlays `>18% ACV` or unclawed `<90d` churn (`HTTP 403`), and halts missing `ASC 340-40` daily amortization (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (`100%` payout before ERP cash collection or missing discount decelerator), `HTTP 403` (multi-role overlay `>18% ACV` or unclawed `90-day` churn), `HTTP 451` (uncapitalized `FASB ASC 340-40` commissions or missing early-churn impairment), and `HTTP 409` (1,515th Unit Test Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `SalesCommission1515thTestPolicyInput` and the `ASC 340-40` daily amortization engine. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `$0.00` bad-debt commission loss and `0` cent GL amortization drift across 100 multi-role deal traces. |
| **Card 6** | `6/7 · LATENCY` | Discount decelerator curve, overlay cap sum, and daily amortization schedule compute in `< 0.6ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All B2B SaaS, cloud, and enterprise sales organizations; **Not for**: No-touch consumer impulse retail. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **`50% Booking / 50% ERP Cash-Collected` Split Vesting & Margin-Aligned Discount Decelerator**: Never pay full commission on uncollected invoices or margin-destroying discounts (`HTTP 422`).
- [ ] **Hard `<= 18.0% Net ACV` Multi-Role Overlay Cap & Automated `90-Day` Churn Clawback**: Cap additive team splits and automatically recover commissions on early defaults (`HTTP 403`).
- [ ] **Automated Contract-Level `FASB ASC 340-40` Daily Straight-Line Capitalization & Churn Write-Off**: Eliminate manual spreadsheet accruals and audit restatements (`HTTP 451`).
