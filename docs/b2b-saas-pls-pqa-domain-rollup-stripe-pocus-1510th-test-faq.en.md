# 🏆 B2B SaaS Product-Led Sales (`PLS`), Corporate Domain-Clustered `PQA` Roll-Up & Self-Serve-to-Enterprise Prorated Migration Agent Selection: `Pocus / Common Room` vs. `Stripe Billing + Salesforce` vs. `Zuora` vs. `WorkOS + Chargebee` Architecture Guide (🏆 1,510th Deterministic Unit Test Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing Product-Qualified Account (`PQA`) scoring pipelines, shadow-workspace consolidation, and atomic self-serve credit-card to enterprise `Net-30` invoice migration state machines for hybrid `PLG + Enterprise Sales` SaaS platforms
> - **Core Scenarios**: Six engineering teams inside a Fortune 500 company swiping six separate `$400/mo` corporate cards (`$28,800/yr` total) across isolated workspaces that remain invisible to Enterprise Account Executives (`AEs`); signing a `$120,000/yr` Enterprise Master Subscription Agreement (`MSA`) while **continuing to auto-charge those 6 employee credit cards every month** (**double-billing chargeback crisis**); and sales reps claiming `10%` new-business commission on `$80,000` of pre-existing organic self-serve `ARR` without adding net-new expansion
> - **Milestone Badge**: **🏆 Historic 1,510th Deterministic Unit Test Major Milestone (Round 513 · #632 · SVG #956 · Sandbox #406)**
> - **Language / 双语版本**: [**English (Current)**](b2b-saas-pls-pqa-domain-rollup-stripe-pocus-1510th-test-faq.en.md) | [**中文 (`b2b-saas-pls-pqa-domain-rollup-stripe-pocus-1510th-test-faq.md`)**](b2b-saas-pls-pqa-domain-rollup-stripe-pocus-1510th-test-faq.md)

![B2B SaaS Product-Led Sales PLS, Domain PQA Roll-Up & Prorated Migration Architecture](../assets/svg/956-b2b-saas-pls-pqa-rollup-proration-1510th-test-2026-12-05.svg)

---

## 1. 📌 Executive Summary

Modern AI and B2B SaaS leaders (`OpenAI`, `Figma`, `Notion`, `Cursor`, `Datadog`) run a hybrid motion: bottom-up self-serve credit-card adoption (`PLG`) paired with top-down Enterprise `Net-30` contract consolidation (`PLS`). Without a deterministic control plane governing the **Self-Serve-to-Enterprise Cutover**, three costly failures occur:
1. **Unclustered Shadow Workspaces & Freemail `PQL` Noise**: Treating every individual signup or single workspace as an isolated lead either hides 8 departmental workspaces belonging to the same parent `DUNS` enterprise or floods enterprise AEs with `@gmail.com / @edu` hobbyists (`HTTP 422`);
2. **Simultaneous Credit-Card + Enterprise `Net-30` Invoice Double-Billing**: When an enterprise signs a `$120,000/yr` consolidated `MSA`, failing to atomically cancel all underlying departmental credit-card subscriptions (`cancel_at = MSA_Start_Timestamp`) and credit their exact-second unused prepaid balances onto the first `Net-30` invoice results in simultaneous billing across both rails (`HTTP 403`);
3. **Self-Serve `ARR` Commission Poaching & Unverified `DNS TXT` Workspace Takeover**: Paying AEs full new-logo commission on organic self-serve `ARR` that existed before sales touch inflates `CAC`, while merging shadow workspaces into an enterprise `SAML SSO` tenant without cryptographic `DNS TXT` domain ownership proof risks cross-tenant data exposure (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Warehouse-Native `PQA` Domain Roll-Up & Multi-Workspace Sales Playbooks**: Choose **`Pocus` or `Common Room`**;
- **Atomic Self-Serve Card-to-Invoice Cutover & Exact-Second Proration Credits**: Choose **`Stripe Billing + Salesforce Revenue Cloud`**;
- **Multi-Subsidiary Parent-Child Hierarchical Billing & `ASC 606` Contract Modification**: Choose **`Zuora Unified Monetization`**;
- **Automated `DNS TXT` Domain Verification, Shadow-Workspace Claim & `SAML/SCIM`**: Choose **`WorkOS + Chargebee`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we surface a Fortune 500 account that has 40 active users split across 6 small credit-card workspaces without drowning AEs in `@gmail.com` signups?
- **Root Cause**: Scoring single users (`PQLs`) instead of clustering workspaces by corporate domain and `DUNS` parent hierarchy (`PQAs`).
- **Deterministic Architectural Redline (`HTTP 422 FREEMAIL_PQL_NOISE_OR_UNCLUSTERED_DOMAIN_PQA_BREACH`)**:
  1. **Freemail Disqualification & `DUNS` Corporate Hierarchy Clustering**: Strip public freemail/academic domains (`gmail.com`, `outlook.com`, `.edu`) from enterprise routing and roll up all verified corporate domains under their `Parent_DUNS_ID`;
  2. **Multi-Workspace `PQA` Threshold Gate**: Route to an Enterprise AE only when the aggregated parent account crosses `>= 15 active users` across `>= 3 workspaces` or triggers an enterprise feature gate (`SSO / SCIM / Audit Logs`) (`HTTP 422`).

### Q2: How do we guarantee that the moment an Enterprise `Net-30` contract starts, zero employee credit cards are ever charged again and all unused card balances are credited?
- **Root Cause**: Manual, asynchronous handoffs between Sales (`Salesforce`) and Billing (`Stripe`) during workspace consolidation.
- **Deterministic Architectural Redline (`HTTP 403 ACTIVE_SELF_SERVE_CARD_DOUBLE_BILLING_OR_UNCREDITED_PRORATION_VETO`)**:
  1. **Atomic Child-Subscription Cancellation at `MSA_Start_Timestamp`**: Execute an atomic transaction that cancels every self-serve card subscription linked to the claimed corporate domain at the exact second the Enterprise `MSA` activates;
  2. **Exact-Second Unused Prepaid Proration Credit Sweep**: Compute `Sum(Unused_Prepaid_Card_Cents)` across all consolidated workspaces and apply it as an automatic `Credit Memo` against the first Enterprise `Net-30` invoice (`HTTP 403` if any child card subscription remains active).

### Q3: How do we stop AEs from flipping a `$60k` self-serve account into a `$60k` invoice just to collect commission, and how do we safely merge workspaces?
- **Root Cause**: Missing pre-touch `ARR` baseline snapshots and merging workspaces by email string without `DNS TXT` verification.
- **Deterministic Architectural Redline (`HTTP 451 SELF_SERVE_ARR_COMMISSION_POACHING_OR_UNVERIFIED_DNS_TXT_CLAIM_BREACH`)**:
  1. **Incremental Expansion `ARR` Commission Carve-Out (`>= 25%` Uplift Floor)**: Snapshot `Baseline_Self_Serve_ARR` when the `PQA` is assigned and pay AE commission strictly on `Net_New_Expansion_ARR = Total_Contract_ARR - Baseline_Self_Serve_ARR`;
  2. **Cryptographic `DNS TXT` Domain Ownership Gate**: Require a verified `DNS TXT` token before claiming or merging existing self-serve workspaces into an enterprise `SAML` organization (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + `PLS & Cutover` Control Plane + Sequence)

### 3.1 B2B SaaS Product-Led Sales (`PLS`) & Billing Migration Selection Decision Tree
```mermaid
flowchart TD
    A[B2B SaaS Product-Led Sales PLS & Cutover Selection] --> B{Primary Architectural Requirement?}
    B -->|Warehouse-Native Multi-Workspace PQA Signal Scoring<br/>Needs DUNS domain roll-up & AE expansion alerts| C["Pocus / Common Room<br/>(Snowflake/BigQuery PQA roll-up + multi-workspace heatmaps)"]
    B -->|Seamless Self-Serve Card to Enterprise Net-30 Cutover<br/>Needs exact-second proration credit notes & CPQ sync| D["Stripe Billing + Salesforce Revenue Cloud<br/>(Atomic card cancellation + prorated credit memo onto PO invoice)"]
    B -->|Complex Multi-Subsidiary Parent-Child Billing<br/>& ASC 606 Contract Modification Accounting| E["Zuora Unified Monetization<br/>(Hierarchical parent-child invoicing + automated ASC 606 reallocations)"]
    B -->|Automated DNS TXT Domain Claim & Enterprise SSO<br/>Needs instant shadow-workspace discovery & SAML/SCIM| F["WorkOS + Chargebee<br/>(Cryptographic DNS TXT domain capture + turnkey SAML/SCIM)"]
```

### 3.2 End-to-End `DUNS PQA` Roll-Up, Prorated Card Sweep & Incremental `ARR` Control Plane
```mermaid
flowchart LR
    subgraph SelfServe["Bottom-Up Self-Serve Workspaces"]
        W1["6 Departmental Card Workspaces (@acme.com)"]
        W2["Enterprise Deal: $120k Net-30 Annual MSA"]
    end

    subgraph ControlPlane["Deterministic PLS & Prorated Migration Control Plane"]
        G1["Gate 1: Freemail Filter & DUNS Domain PQA Roll-Up<br/>Block gmail noise + cluster >=3 workspaces (HTTP 422)"]
        G2["Gate 2: Atomic Card Cancel & Prorated Credit Sweep<br/>Stop all child cards + credit unused days to PO (HTTP 403)"]
        G3["Gate 3: Net-New ARR Commission ROE & DNS TXT Gate<br/>Carve out self-serve baseline + verify DNS TXT (HTTP 451)"]
    end

    subgraph Enterprise["Unified Enterprise Tenant & Ledger"]
        L1[Zero Double-Billing + Net-New ARR Commission + SAML Merged]
    end

    W1 --> G1
    W2 --> G2 --> G3
    G1 & G3 -->|HTTP 409/200 Clean Enterprise Cutover| L1
```

### 3.3 Domain `PQA` Roll-Up, Atomic 6-Card Prorated Sweep & `DNS TXT` Tenant Merge Sequence
```mermaid
sequenceDiagram
    autonumber
    participant PLS as PQA Signal Engine (Pocus / WorkOS)
    participant G as PLS & Migration Control Plane
    participant BIL as Billing Engine (Stripe Billing / Zuora)
    participant CRM as Salesforce CRM & ICM Ledger

    PLS->>G: 1. Detect 6 self-serve card workspaces under @acme.com (28 active users, $28,800 existing self-serve ARR)
    G->>CRM: 2. Filter freemail, cluster by DUNS, create Enterprise PQA & snapshot $28,800 baseline (prevent HTTP 422)
    Note over PLS,CRM: CIO signs $100,000/yr Enterprise Net-30 MSA & completes acme.com DNS TXT challenge
    CRM->>G: 3. Request workspace consolidation & first Net-30 invoice generation
    G->>BIL: 4. Atomically cancel all 6 card subscriptions & apply $1,450 unused prorated credit to PO ($98,550 net billed, prevent HTTP 403)
    G->>CRM: 5. Verify DNS TXT proof & calculate AE commission strictly on Net-New ARR ($100k - $28.8k = $71.2k) (HTTP 409)
```

---

## 4. 📊 4-Platform B2B SaaS `PLS` & Billing Migration Comparison Matrix

| Evaluation Dimension | `Pocus / Common Room` | `Stripe Billing + Salesforce` | `Zuora` | `WorkOS + Chargebee` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Warehouse-native `PQA` scoring & multi-workspace roll-up | Self-serve card to Enterprise `Net-30` proration & `CPQ` sync | Multi-entity parent-child billing & `ASC 606` modifications | `DNS TXT` domain verification, workspace claim & `SAML/SCIM` |
| **`DUNS` Domain Clustering & `PQA` Scoring** | **Best-in-Class** (native product-usage + firmographic roll-ups) | Relies on CRM enrichment plugins | Focused on subscription ledger | Strong (automatic corporate email domain discovery) |
| **Card-to-Invoice Prorated Credit Sweep** | Signal orchestration layer only | **Best-in-Class** (exact-second proration credit notes across subs) | **Best-in-Class** (enterprise subscription consolidation & credit memos) | **Best-in-Class** (Chargebee self-serve to offline invoice proration) |
| **`DNS TXT` Claim & Baseline `ARR` Lock** | **Best-in-Class** (locks pre-touch self-serve `ARR` snapshots) | **Best-in-Class** (Salesforce split-ARR commission tracking) | Tracks original vs. amendment contract lines | **Best-in-Class** (turnkey `DNS TXT` verification & org merge) |
| **Reference Pricing (`official_list_price`)** | Tiered SaaS fee by AE seats & data rows | `0.5%–0.8%` billing volume + CRM licenses | Enterprise platform fee + volume tier | `$125/mo` per SSO connection + Chargebee tier |

---

## 5. 🧪 `DUNS PQA` Roll-Up, Prorated Card Sweep & Commission `ROE` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_b2b_saas_pls_1510th_test_policy` in `lab/webiq_commerce_demo.py` modeling a `$470,000/quarter` card-plus-invoice double-billing refund, freemail `CAC` waste, and self-serve baseline commission poaching exposure pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$470,000/quarter` double-billing chargeback, freemail AE waste, and commission poaching risk pool, enforcing `DUNS PQA` Roll-Up + Atomic Card Proration Sweeps + Incremental `ARR` Locks cuts net loss to `$263,200`, **saving `$206,800/quarter` (`-44.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks routing freemail signups to AEs or missing subsidiary roll-ups (`HTTP 422`), vetoes issuing an enterprise invoice while child credit cards remain active (`HTTP 403`), and halts baseline `ARR` commission poaching or unverified `DNS TXT` merges (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (freemail `PQL` noise or unclustered `DUNS` workspaces), `HTTP 403` (simultaneous self-serve card + enterprise invoice double-billing or uncredited proration), `HTTP 451` (AE commission poaching on pre-existing self-serve `ARR` or unverified `DNS TXT` domain claim), and `HTTP 409` (1,510th Unit Test Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `B2bSaasPls1510thTestPolicyInput` and the atomic card-to-invoice proration sweep. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0` double-billed cards and `0` cent drift across 100 multi-workspace consolidation traces. |
| **Card 6** | `6/7 · LATENCY` | `DUNS` domain roll-up, child-subscription proration sum, and `ROE` baseline check run in `< 0.7ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All B2B SaaS and AI platforms combining self-serve `PLG` with Enterprise Sales; **Not for**: Legacy on-premise software with no self-serve tier. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Freemail Disqualification & `DUNS` Hierarchy Multi-Workspace `PQA` Roll-Up (`>=15 Users / >=3 Workspaces`)**: Ensure Enterprise AEs engage only verified, multi-team corporate accounts (`HTTP 422`).
- [ ] **Atomic Child Credit-Card Cancellation at `MSA_Start_Timestamp` & Exact-Second Unused Proration Credit Memo**: Eliminate simultaneous card + PO double-billing (`HTTP 403`).
- [ ] **Pre-Touch Self-Serve `ARR` Baseline Carve-Out (`Net-New Expansion Commission Only`) & `DNS TXT` Domain Verification**: Prevent commission poaching and unauthorized workspace merges (`HTTP 451`).
