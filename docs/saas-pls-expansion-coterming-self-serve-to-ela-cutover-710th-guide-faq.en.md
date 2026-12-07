# 🏆 710th Bilingual SA Decision Guide Milestone: Subscription SaaS Product-Led Sales (`PLS`) Expansion, Exact-Second `Co-Terming Proration` & `Self-Serve-to-ELA Cutover` Anti-Double-Billing Guide: `Pocus / Endgame + Salesforce` vs. `HubSpot Breeze + Stripe Billing` vs. `Gainsight PX/CS + Zuora` vs. `Amplitude + Chargebee` Selection & Deterministic Control Plane Architecture

> **Language / 语言切换**: **[中文 (`saas-pls-expansion-coterming-self-serve-to-ela-cutover-710th-guide-faq.md`)](saas-pls-expansion-coterming-self-serve-to-ela-cutover-710th-guide-faq.md)** | **English (Current)**  
> **End-to-End Navigation**: **[📚 Full SA Decision Guide Catalog (710 Bilingual FAQs)](index.en.md)** · **[🚀 Interactive SA Workbench (484 Policy Sandboxes)](../live-demo.en.html)** · **[📊 7-Card Benchmark Deck](../benchmark-cards.en.html)**  
> **Milestone Badge**: **🏆 710th Bilingual SA Decision Guide Major Milestone (68th Pillar-5 Guide) · Round 591 Research · 1,034th Architecture SVG · 484th Interactive Policy Sandbox · 1,588th Deterministic Unit Test**

![SaaS PLS Expansion, Co-Terming Proration & Self-Serve-to-ELA Cutover Control Plane](../assets/svg/1034-saas-pls-expansion-coterming-self-serve-to-ela-cutover-710th-guide-2026-12-08.svg)

---

## 📌 1. Executive Summary & Selection Verdict

Across modern B2B SaaS platforms (collaborative workspaces, AI developer tools, cloud security, and data analytics), over **`65%`** of six-figure Enterprise License Agreements (`ELAs`) originate from bottom-up departmental credit-card subscriptions (`PLG Self-Serve`). However, when a company deploys **Product-Led Sales (`PLS`) & Autonomous Expansion Agents** to consolidate fragmented team workspaces into a unified corporate `ELA` or process mid-term seat expansions, lacking a deterministic **co-terming proration and atomic cutover control plane** triggers three severe revenue and customer-trust failures:
1. **Shadow-IT Subscription Sprawl & Un-Prorated Full-Year Mid-Term Charges**: Fourteen teams at `@acme.com` swipe 14 separate corporate cards with 14 different renewal dates; or when a customer with 3 months left on an annual contract asks an agent to add 20 seats, the billing engine creates a new standalone 12-month subscription or charges a full un-prorated year instead of executing **Exact-Second Co-Terming Proration**;
2. **Self-Serve Credit Card + Enterprise `ELA` Invoice Double-Billing**: A customer's CIO signs a `$120,000 Net-30` enterprise-wide `ELA` in Salesforce, but the 14 existing self-serve Stripe credit-card subscriptions are neither atomically canceled nor credited for their unused prepaid balances—causing 14 department managers' cards to keep getting charged every month alongside the `$120,000` invoice;
3. **Silent Seat `True-Up` Bill Shock Without a 14-Day Admin Grace Window**: An employee accidentally invites 50 external contractors into a workspace, and the expansion agent immediately charges `$45,000` for 50 annual seats overnight without giving the IT Administrator a **14-Day True-Up Review Grace Window** or declarative `A2UI` approval gate.

| Commercial Scenario & SaaS Tier | Primary PLS & Billing Stack | Alternative / Complement | Core Architectural Rationale (SA Verdict) |
|---|---|---|---|
| **High-Velocity PLG-to-Enterprise Sales Assist (`PQA/PQL` Scoring & Shadow-IT Rollup)** | **`Pocus / Endgame` + `Salesforce CPQ / Revenue Cloud`** | `Correlated / Calixa` | Queries live product telemetry from `Snowflake / Databricks` (seat utilization `>=85%`, SSO paywall hits), automatically clusters fragmented workspaces by verified corporate domain / `DUNS / 20-Char LEI`, and generates consolidated `ELA` quotes. |
| **Mid-Market B2B SaaS (`$5M–$100M ARR`) Hybrid Self-Serve Card + Net-30 Invoicing** | **`HubSpot Breeze Agent` + `Stripe Billing (Subscription Schedules)`** | `Paddle Billing + HubSpot` | `Stripe Subscription Schedules` natively supports exact-second co-terming (`billing_cycle_anchor` alignment) and atomic cancellation of self-serve subscriptions into `Customer Balance Credits`. |
| **Public / Pre-IPO Enterprise SaaS (`>$100M ARR`) Multi-Entity `ELA` & `ASC 606`** | **`Gainsight PX / CS` + `Zuora Billing & Zephr`** | `Totango + SAP Billing (BRIM)` | `Zuora Order Actions` executes atomic 4-step `Cancel + Credit + Co-Term + Owner Transfer` transactions while recalculating `ASC 606 / IFRS 15` revenue recognition schedules. |
| **Product-Telemetry Triggered In-App Self-Serve Seat & Tier Upgrades** | **`Amplitude / Mixpanel` + `Chargebee Billing`** | `LaunchDarkly + Recurly` | Real-time behavioral cohorts trigger declarative in-app upgrade modals with transparent exact-day proration previews. |

---

## 🎯 2. The Tough Questions (Business & Architect Q&A)

### Q1: A customer signed a 100-seat annual contract on Jan 1 (`$1,200/seat/yr`) and asks our expansion agent to add 20 seats on Oct 1 (with only 92 days remaining). How do we prevent the billing system from charging a full `$24,000` year or splitting renewal dates?
* **Commercial Pain Point & Renewal-Date Fragmentation**:
  If every mid-term seat addition spawns a new 12-month subscription term, an enterprise expanding 5 times a year ends up with 5 separate renewal dates and 5 procurement cycles. Worse, charging a full year or rounding up to whole months overcharges the customer for unused time.
* **Deterministic Architectural Fix (`Domain Entity Rollup + Exact-Second Co-Terming Proration` · `HTTP 422`)**:
  1. **Corporate Domain & `20-Char LEI` Anchor Lock**: Whenever an expansion agent detects a verified corporate domain (excluding public freemail domains like `gmail.com / outlook.com`) that already holds an active `Master Subscription`, it blocks standalone subscription creation and pins `billing_cycle_anchor = Master_End_Timestamp`;
  2. **64-Bit Integer-Cent Exact-Second Proration Formula (`Co-Terming`)**: Mid-term seat additions are prorated to the exact remaining second of the master term while applying the Retroactive/Tiered Volume Price for the combined seat count:
     $$\text{Prorated\_Add\_Cents} = \left\lfloor \Delta\text{Seats} \times \text{Tier\_Unit\_Price\_Cents}(\text{Total\_Seats}) \times \frac{T_{\text{contract\_end}} - T_{\text{effective\_now}}}{T_{\text{contract\_end}} - T_{\text{contract\_start}}} + 0.5 \right\rfloor$$
     Any expansion request that fails to co-term to the master end date or charges an un-prorated full year triggers `HTTP 422 UNCONSOLIDATED_SHADOW_IT_SUBSCRIPTIONS_OR_FULL_YEAR_PRORATION_VETO`.

### Q2: Fourteen departments at a customer are paying via self-serve credit cards (with `$8,400` in unused prepaid time remaining), and today their CIO signs a `$120,000` corporate `ELA`. How do we guarantee zero double-billing and zero lost prepaid credits at cutover?
* **Commercial Pain Point & Dual-Rail Double-Billing**:
  When sales reps close a `$120,000 Net-30` deal in CRM without atomically retiring the 14 self-serve Stripe subscriptions, department managers continue getting charged on their corporate cards while AP receives the `$120,000` invoice—triggering immediate chargebacks and executive escalation.
* **Deterministic Architectural Fix (`Atomic Self-Serve-to-ELA Cutover & Unused Prepaid Credit Rollover Saga` · `HTTP 403`)**:
  1. **Atomic Self-Serve Subscription Freeze & Cancellation**: Inside the same distributed Saga that provisions the enterprise `ELA` tenant, the control plane enumerates all $N$ self-serve workspaces migrating into the `Enterprise Org ID` and executes `cancel_at = cutover_timestamp` across every self-serve card subscription;
  2. **`100%` Unused Prepaid Balance Rollover into `ELA` Invoice Line #2**: The engine calculates the exact unused prepaid value across all $N$ canceled subscriptions as of the cutover second ($\sum_{i=1}^{N} \text{Unused\_Prepaid\_Cents}_i = \$8,400.00$) and attaches an immutable `Consolidation Credit Memo` directly to the `$120,000` master `ELA` invoice (net amount due: `$111,600.00`). Any `ELA` cutover that leaves self-serve cards active or forfeits unused prepaid balances triggers `HTTP 403 SELF_SERVE_CARD_AND_ELA_INVOICE_DOUBLE_BILLING_VETO`.

### Q3: PLG products thrive on frictionless viral invites, where users invite teammates without waiting for IT. How do we preserve viral adoption without ambushing the CFO with an unapproved `$45,000` seat `True-Up` invoice?
* **Commercial Pain Point & Silent True-Up Bill Shock**:
  Hard-blocking every invite kills product-led growth, but silently auto-billing `$900/seat` the moment a user accidentally invites 50 external contractors violates commercial billing consent and triggers churn.
* **Deterministic Architectural Fix (`14-Day True-Up Grace Window & IT Admin Declarative A2UI Sign-Off` · `HTTP 451`)**:
  1. **`14-Day` Provisional Seat Burst & Grace Clock**: Newly invited users receive immediate access under a `PROVISIONAL_BURST` state (`$0` billed initially) while the expansion agent sends a declarative `A2UI` roster-review card to the `IT / Billing Admin` on Days 1, 7, and 12;
  2. **Zero-Cost Admin Deprovisioning vs. Signed Commitment**: If the IT Admin removes or downgrades accidental guests to free `Viewer` roles within the 14-day window, `$0` is charged; permanent seat billing executes only after explicit `A2UI` Admin approval (or within a pre-signed `Auto-Expansion Seat Cap`), blocking silent bill shock via `HTTP 451 SILENT_SEAT_TRUE_UP_BILL_SHOCK_WITHOUT_14D_ADMIN_GRACE_BREACH`.

---

## 🧭 3. Visual Architecture & Deterministic Flows

### 3.1 SaaS Product-Led Sales (`PLS`) & Billing Consolidation Decision Tree

```mermaid
flowchart TD
    A["🚀 SaaS Platform Designing PLS Expansion & Self-Serve-to-ELA Cutover"] --> B{"Current ARR Scale &<br/>Primary Revenue Bottleneck?"}
    B -- "High-Velocity PLG Sales-Assist Team<br/>Needs PQA/PQL Scoring & Shadow-IT Discovery" --> C["✅ Option 1: Pocus / Endgame + Salesforce CPQ<br/>Warehouse Telemetry Scoring + Domain Entity Rollup"]
    B -- "$5M–$100M ARR Mid-Market B2B SaaS<br/>Needs Seamless Card-to-Invoice Cutover" --> D["✅ Option 2: HubSpot Breeze + Stripe Billing<br/>Subscription Schedules Exact-Second Co-Terming"]
    B -- ">$100M ARR Public / Multi-Entity Enterprise<br/>Needs Complex ELA Amendments & ASC 606" --> E["✅ Option 3: Gainsight PX/CS + Zuora Billing<br/>Atomic 4-Step Order Actions + Revenue Recalculation"]
    B -- "Self-Serve In-App Paywall Upgrades<br/>Needs Behavioral Cohort Proration Modals" --> F["✅ Option 4: Amplitude + Chargebee Billing<br/>Real-Time Cohort Triggers + In-App Proration Preview"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 Domain Rollup, Exact-Second Co-Terming & Atomic `ELA` Cutover Architecture

```mermaid
flowchart LR
    subgraph Telemetry ["1. Telemetry & Domain Discovery"]
        T1["Seat Utilization >=85% &<br/>SSO / SCIM Paywall Signals"]
        T2["Corporate Domain + 20-Char LEI<br/>Clusters 14 Shadow-IT Cards"]
    end

    subgraph Control ["2. Deterministic PLS & Cutover Control Plane"]
        C1["Exact-Second Co-Termer (HTTP 422)<br/>Aligns Master End Date + Volume Tier"]
        C2["Atomic ELA Cutover Lock (HTTP 403)<br/>Cancels 14 Cards + Rolls Over Credit"]
        C3["14-Day True-Up Grace Gate (HTTP 451)<br/>Free Guest Removal + Admin Sign"]
    end

    subgraph Billing ["3. Enterprise Billing & ASC 606 Ledger"]
        B1["Stripe Subscription Schedules<br/>or Zuora Order Actions"]
        B2["Master Net-30 ELA Invoice<br/>Auto-Deducts $8,400 Unused Credit"]
        B3["ASC 606 / IFRS 15 Contract Mod<br/>Unified RPO Amortization"]
    end

    T1 --> C3
    T2 --> C1
    C1 --> C2 --> C3
    C3 --> B1 --> B2 --> B3

    style Control fill:#0f172a,stroke:#38bdf8,color:#f8fafc
```

### 3.3 Self-Serve-to-ELA Consolidation & `14-Day True-Up` Grace Audit Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Admin as Customer CIO / IT Admin
    participant Agent as PLS Expansion & Cutover Control Plane
    participant Stripe as Self-Serve Gateway (Stripe)
    participant Zuora as Enterprise Ledger (Zuora / ERP)

    Agent->>Agent: 1. Cluster 14 Shadow-IT Workspaces under @acme.com ($8,400 Unused Prepaid Balance)
    Admin->>Agent: 2. Request Upgrade to 200-Seat Enterprise ELA ($120,000/yr) or Mid-Term Seat Add
    Agent->>Agent: 3. Enforce Master End-Date Co-Terming & 200-Seat Volume Tier Pricing (HTTP 422)
    Agent->>Stripe: 4. Atomically Cancel All 14 Self-Serve Card Subscriptions at Cutover (HTTP 403)
    Stripe-->>Agent: 5. Return Exact Unused Prepaid Credit Total ($8,400.00 Credit Memo)
    Agent->>Admin: 6. Render Host A2UI Cutover & 14-Day True-Up Roster Audit Card (HTTP 451)
    Admin->>Agent: 7. Prune 8 Temporary Guests ($0 Charge) & Sign Consolidated Mandate
    Agent->>Zuora: 8. Issue $120k Master ELA Invoice Less -$8,400 Credit ($111,600 Net, HTTP 409)
```

---

## 📊 4. 4-Platform SaaS Product-Led Sales (`PLS`) & Billing Consolidation Matrix

| Evaluation Dimension | `Pocus / Endgame` (`+ Salesforce CPQ`) | `HubSpot Breeze` (`+ Stripe Billing`) | `Gainsight PX/CS` (`+ Zuora Billing`) | `Amplitude` (`+ Chargebee Billing`) |
|---|---|---|---|---|
| **Target SaaS Stage & Scale** | High-Velocity PLG-to-Enterprise Sales Assist | Mid-Market B2B SaaS (`$5M–$100M ARR`) | Public / Enterprise SaaS (`>$100M ARR`) | In-App Self-Serve Upgrade & Growth Teams |
| **Shadow-IT Domain Rollup & `PQA` Scoring** | **Best-in-class warehouse-native multi-workspace rollup** | Native HubSpot domain association + Breeze AI | Strongest on existing enterprise health & expansion | Strongest on behavioral funnels & feature paywalls |
| **Exact-Second `Co-Terming` Proration** | Handled via `Salesforce CPQ` contract amendments | **Native `Stripe Subscription Schedules` proration** | **Industry standard `Zuora Order Actions`** | Native `Chargebee` exact-second/day co-terming |
| **Self-Serve Credit Rollover & `ASC 606`** | Requires billing connector to retire Stripe subs | Converts unused card time into `Customer Balance` | **Automated cross-sub credit rollover + `ASC 606`** | Automated `Credit Note` application to new invoice |
| **Official Pricing (`official_list_price`)** | ~**`$24,000–$60,000+/yr`** + CRM licenses | **`~0.7%` Stripe Billing fee** + HubSpot seats | Enterprise subscription ~**`$120,000+/yr`** | ~**`$599+/mo`** + overage revenue share |

---

## 🧪 5. NRR Expansion/Anti-Double-Billing Modeling & 7-Card Benchmark Report (4:5 Portrait Standard)

> **Provenance & Honesty Disclosure**:
> - Platform pricing tiers reflect publicly documented vendor rates (`official_list_price`);
> - Control-plane interception and quarterly savings metrics are produced by the deterministic evaluator `evaluate_saas_pls_expansion_710th_guide_policy` in `lab/webiq_commerce_demo.py` (modeling a `$480,000` quarterly exposure pool across unconsolidated shadow-IT proration overcharges, self-serve card + `ELA` invoice double-billing chargebacks, and silent seat `True-Up` bill-shock churn), explicitly labeled `provenance = "synthetic"` and `independently_reproduced = False`.

```chart
{
  "data": {
    "values": [
      { "scenario": "1. Fragmented Shadow Cards + Uncanceled ELA Cutover + Instant True-Up", "category": "Quarterly Double-Bill, Proration & Bill-Shock Loss ($K)", "value": 480.0 },
      { "scenario": "2. Manual CSV Card Cancel Only (No Exact Co-Term or 14d Grace)", "category": "Quarterly Double-Bill, Proration & Bill-Shock Loss ($K)", "value": 374.0 },
      { "scenario": "3. Domain Co-Term + Atomic Credit Cutover + 14d Grace (HTTP 409)", "category": "Quarterly Double-Bill, Proration & Bill-Shock Loss ($K)", "value": 273.6 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "Atomic ELA Cutover + 14-Day True-Up Grace Saves $206.4K/Quarter (-43%)",
    "subtitle": "Quarterly Double-Billing Chargeback, Proration Error & Bill-Shock Churn ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 Visual Report Mapping (`EvaluateSaasPlsExpansion710thGuide`)

| Card # | Headline-as-Finding | Core Quantitative / Architectural Takeaway |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · SAAS PLS & ELA CUTOVER`)** | **Exact-Second Co-Terming + Atomic Self-Serve Credit Rollover + 14-Day True-Up Grace Cuts Quarterly Bleed by 43% (`$206,400` Saved)** | On a `$480,000` quarterly exposure pool, deterministic `HTTP 422 / 403 / 451` gates reduce net execution cost to `$273,600` (`mandate_token = "saas_pls_710th_optim_409"`). |
| **Card 2 (`2 / 7` · `SCENARIO: 14 SHADOW CARDS TO $120K ELA`)** | **Atomically Cancels 14 Departmental Credit Cards and Credits `$8,400` Unused Prepaid Balance to the `$120k ELA` Invoice** | Action pill: `Confirm` (`HTTP 409`); eliminates double-billing and grants a 14-day grace window to prune accidental guests. |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 Deterministic States Verified: Baseline `200`, Un-Prorated/Sprawl `422`, Double-Billing `403`, Silent True-Up `451`, Optimized `409`** | Verified by `test_saas_pls_expansion_710th_guide_selection` in `tests/test_webiq_commerce_demo.py`. |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **Contract `SaasPlsExpansion710thGuidePolicyInput` & Evaluator `evaluate_saas_pls_expansion_710th_guide_policy`** | Strict deterministic precedence (`451 -> 403 -> 422 -> 409 -> 200`) with zero external network calls. |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **Zero-Floor Clamping on Negative Exposure & Regulatory Precedence (`451 > 403 > 422`) Under Concurrent Faults** | Any silent seat `True-Up` charge bypassing the 14-day admin grace window deterministically triggers `HTTP 451` even when optimization is enabled. |
| **Card 6 (`6 / 7` · `LATENCY`)** | **Sub-Millisecond (`< 0.15ms`) In-Memory Exact-Second Proration & Prepaid Credit Conservation Check** | Verifies cent-exact credit rollover locally before issuing ERP invoices or Stripe charges. |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: B2B PLG SaaS, AI devtools & collaborative platforms; `⛔ Not for`: One-off hardware sales** | Explicitly labeled `provenance: "synthetic"` and `independently_reproduced: False`. |

---

## 🛠️ 6. Production Risk & Architecture Review Checklist

- [ ] **[Domain Rollup & Exact-Second Co-Terming (`HTTP 422`)]** Do mid-term seat additions automatically align to the customer's master `billing_cycle_anchor`, prorating charges to the exact remaining second while applying the consolidated volume tier discount?
- [ ] **[Atomic Self-Serve Cancellation & Credit Rollover (`HTTP 403`)]** When self-serve workspaces migrate into an enterprise `ELA`, does a single atomic Saga cancel all $N$ self-serve card subscriptions and apply `100%` of their unused prepaid balance as a credit line on the first `ELA` invoice?
- [ ] **[`14-Day` True-Up Grace Window & Admin `A2UI` Sign-Off (`HTTP 451`)]** When viral invites exceed contracted seats, does the system start a 14-day `$0` grace clock (allowing IT Admins to remove accidental guests free of charge) and require explicit Admin approval before billing permanent seats?
- [ ] **[Freemail Domain Exclusion List]** Does the domain rollup engine exclude public consumer email providers (`gmail.com`, `outlook.com`, `yahoo.com`, `icloud.com`) and consolidate only verified corporate domains (`DNS TXT / SAML SSO / 20-Char LEI`)?
- [ ] **[`ASC 606` Contract Modification Accounting]** When mid-term self-serve subscriptions merge into a multi-year `ELA`, does the revenue subledger prospectively reallocate Remaining Performance Obligations (`RPO`) and deferred revenue under `ASC 606-10-25-12`?
