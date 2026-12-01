# B2B SaaS Product-Led Sales (`PLS`), Corporate Domain-Clustered `PQA` Roll-Up & Self-Serve-to-Enterprise Prorated Migration Agent Selection: `Pocus / Common Room` vs. `Stripe Billing + Salesforce` vs. `Zuora` vs. `WorkOS + Chargebee` Architecture Guide

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing Product-Qualified Account (`PQA`) signal engines, multi-workspace domain consolidation, and self-serve-to-enterprise (`PLG -> PLS`) billing migration agents for AI and B2B SaaS platforms
> - **Core Scenarios**: Continuing to bill `18` departmental employee credit cards (`$4,200/mo`) after the parent enterprise signs a `$120,000/yr` wire-transfer Enterprise License Agreement (`Child-Card Double-Billing & Uncredited Proration`), a self-serve growth marketing bot emailing a `"30% Off Self-Serve Pro"` coupon to a workspace admin while an Enterprise AE is in final redlines on a `$150,000` ELA (`Deal-Room Promo Cannibalization`), and flat-merging departmental workspaces into one pool that exposes confidential HR/M&A boards to all employees (`Flat-Merge RBAC Breach`)
> - **Architectural Benchmark**: Strictly follows the 6-section `ib-vs-ethernet-roce-selection-faq.md` decision paradigm with Atomic Child-Card Proration Roll-Ups, `DUNS` Ultimate-Parent `PQA` Clustering + Deal-Room Promo Suppression Locks, Hierarchical `Parent Org -> Isolated Child Workspaces` ACL preservation, and a 4-platform selection matrix
> - **Language / 双语版本**: [**English (Current)**](b2b-saas-pls-domain-rollup-ela-proration-pocus-stripe-zuora-faq.en.md) | [**中文 (`b2b-saas-pls-domain-rollup-ela-proration-pocus-stripe-zuora-faq.md`)**](b2b-saas-pls-domain-rollup-ela-proration-pocus-stripe-zuora-faq.md)

![B2B SaaS Product-Led Sales PLS, Corporate Domain Roll-Up & Prorated ELA Migration Architecture](../assets/svg/917-b2b-saas-pls-domain-rollup-ela-proration-2026-12-02.svg)

---

## 1. 📌 Executive Summary

Nearly every high-growth AI and B2B SaaS company (e.g., Notion, Figma, Linear, Cursor, Postman, Databricks) operates a hybrid **Product-Led Growth (`PLG`) + Product-Led Sales (`PLS`)** motion: individual engineering, design, and product teams adopt the product bottom-up using corporate credit cards, and once aggregate usage crosses a **Product-Qualified Account (`PQA`)** threshold (e.g., `>= 35` active users or `SSO / SCIM` security gates), an Enterprise Account Executive (`AE`) consolidates those workspaces into a `$100,000+/yr` Enterprise License Agreement (`ELA`).

However, the handoff between self-serve credit-card billing and enterprise invoice billing routinely suffers from three high-cost architectural failures:
1. **Post-ELA Child Credit-Card Double-Billing & Uncredited Proration (`Child-Card Double Charge`)**: When an enterprise (`@acme.com`) signs a `$120,000/yr` master wire invoice, `18` existing departmental credit-card subscriptions keep auto-renewing every month—and the unused prepaid balance on annual self-serve plans (`$14,600`) is never credited against the master ELA invoice, sparking executive disputes and chargebacks;
2. **Deal-Room Self-Serve Coupon Cannibalization & Multi-Rep `DUNS` Collisions (`Channel Conflict`)**: While an Enterprise AE is negotiating a `$150,000` custom order form, an automated PLG lifecycle bot sends a `"30% Off Annual Self-Serve Pro"` promo code to one of the customer's workspace admins, undercutting the enterprise deal; meanwhile, multiple AEs prospect different subdomains of the same `D&B DUNS` parent entity;
3. **Flat Workspace Consolidation Leaking Departmental `RBAC` & Unverified `EU VIES` VAT (`ACL & Tax Breach`)**: Merging `18` departmental workspaces into a single flat workspace exposes sensitive HR, Legal, and M&A projects across the entire company instead of preserving **isolated child workspaces under a unified parent billing organization**; or issuing a `0%` Reverse-Charge VAT invoice to an EU buyer without live `EU VIES` VAT ID verification.

**Architect's Selection Verdict at a Glance**:
- **Warehouse-Native `PQA` Signal Scoring, Domain-to-Account Roll-Up & Sales Playbook Orchestration**: Choose **`Pocus` or `Common Room`**;
- **Unified Self-Serve Checkout + Sales-Assisted Quoting with Exact-Second Proration Credit Notes**: Choose **`Stripe Billing` + `Salesforce Revenue Cloud / CPQ`**;
- **Complex Multi-Entity Parent-Child Invoice Roll-Ups & `ASC 606` Revenue Reallocation**: Choose **`Zuora Billing + Zuora RevPro`**;
- **DNS TXT Domain Claiming, Automated Shadow-Account Discovery & Hierarchical `SAML / SCIM` Organization Mounting**: Choose **`WorkOS` + `Chargebee`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: When a customer upgrades from `18` departmental credit-card subscriptions to a single `$120,000` Enterprise ELA invoice, how do we guarantee zero double-billing and exact-cent proration roll-up?
- **Root Cause**: Self-serve subscriptions live in Stripe while Enterprise ELA invoices are generated manually in ERP/CRM with no transactional link to the customer's verified corporate email domains.
- **Deterministic Architectural Redline (`HTTP 422 UNMERGED_CHILD_CARDS_OR_MISSING_PRORATION_ROLLUP_BREACH`)**:
  1. **Verified-Domain Child-Subscription Sweep**: Within the atomic activation transaction of the Enterprise `ELA`, query all active self-serve subscriptions $S_1, \dots, S_k$ associated with the buyer's DNS-verified corporate domains (`@acme.com`) and immediately disable their recurring credit-card auto-collection;
  2. **Exact-Second Prorated Credit Offset on Master Invoice**:
     $$\text{Credit\_Rollup\_USD} = \sum_{i=1}^{k} \text{Paid\_Amount}_i \times \frac{\max(0, \text{Period\_End}_i - T_{\text{ELA\_Start}})}{\text{Period\_End}_i - \text{Period\_Start}_i}$$
     $$\text{ELA\_Net\_Payable\_Invoice} = \text{ELA\_Contract\_Total} - \text{Credit\_Rollup\_USD}$$
     Attempting to issue a master ELA invoice while active child credit cards remain unmerged or uncredited triggers `HTTP 422`.

### Q2: How do we prevent self-serve discount bots from emailing `30% Off` coupons to accounts that are actively negotiating an Enterprise ELA?
- **Root Cause**: Marketing automation tools trigger off workspace-level inactivity without checking parent-account CRM opportunity state or public-domain exclusions.
- **Deterministic Architectural Redline (`HTTP 403 DEAL_ROOM_PROMO_CANNIBALIZATION_OR_PQA_TERRITORY_COLLISION_VETO`)**:
  1. **Public-Domain Filter + `DUNS Ultimate Parent` `PQA` Clustering**: Exclude consumer email domains (`gmail.com`, `outlook.com`, `icloud.com`) from domain clustering, and resolve all corporate subdomains to a single `D&B DUNS Ultimate Parent ID` with a single assigned AE;
  2. **Active Deal-Room Promo Suppression Lock**: Whenever the parent account has an open CRM opportunity (`Stage >= SAL_DISCOVERY`), set `SUPPRESS_SELF_SERVE_PROMOS = true` across all child workspaces; any automated self-serve discount dispatch is vetoed with `HTTP 403`.

### Q3: How do we consolidate `18` departmental workspaces under one Enterprise contract without exposing private departmental files to the whole company?
- **Root Cause**: Flattening workspace membership tables during org migration instead of attaching existing workspaces as child nodes under a parent organization container.
- **Deterministic Architectural Redline (`HTTP 451 FLAT_MERGE_RBAC_LEAK_OR_UNVERIFIED_EU_VIES_VAT_BREACH`)**:
  1. **Two-Tier `Parent Billing Org -> Isolated Child Workspaces` Topology**: Centralize invoice billing, audit logs, and `Okta/Entra SCIM` at the `Parent_Org` root while preserving each child workspace's existing private `RBAC` ACLs (`HTTP 451` if flat-merged without ACL preservation);
  2. **Live `EU VIES` VAT Verification for `0%` Reverse Charge**: Require a valid synchronous `EU VIES` consultation token before issuing a `0%` Reverse-Charge cross-border B2B invoice.

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + End-to-End PLS Migration Control Plane + Atomic Proration Roll-Up Sequence)

### 3.1 Product-Led Sales (`PLS`) & Billing Consolidation Selection Decision Tree
```mermaid
flowchart TD
    A[B2B SaaS Product-Led Sales & ELA Migration Selection] --> B{Primary Architectural Bottleneck?}
    B -->|Signal Layer: Identifying high-intent bottom-up teams<br/>Needs warehouse telemetry + domain PQA roll-up| C["Pocus / Common Room (PLS Revenue Platform)<br/>(Snowflake usage signals + DUNS PQA clustering + AE alerts)"]
    B -->|Billing Layer: Unifying PLG cards & Enterprise quotes<br/>Needs atomic child-card cancel & proration credit notes| D["Stripe Billing + Salesforce Revenue Cloud<br/>(Shared customer ledger + exact-second proration roll-up)"]
    B -->|Finance Layer: Multi-entity global parent-child hierarchies<br/>& complex ASC 606 revenue reallocation| E["Zuora Billing + Zuora RevPro<br/>(Native Parent-Child account trees + audit-grade RevRec)"]
    B -->|Identity Layer: DNS domain claiming & shadow-account capture<br/>while preserving child workspace RBAC| F["WorkOS (Domain Claim & SAML/SCIM) + Chargebee<br/>(Automated DNS verification + hierarchical org mounting)"]
```

### 3.2 End-to-End `PLS` Domain Roll-Up, Child-Card Proration & Hierarchical `RBAC` Architecture
```mermaid
flowchart LR
    subgraph Touchpoints["Bottom-Up Workspaces & Deal Events"]
        W1[18 @acme.com Departmental Card Workspaces]
        W2[Enterprise AE Opens $120k ELA Opportunity]
        W3[Growth Bot Attempts 30% Self-Serve Promo]
    end

    subgraph ControlPlane["Deterministic PLS Roll-Up, Proration & ACL Control Plane"]
        G1["Gate 1: Atomic Child-Card Sweep & Proration Gate<br/>Cancel all child cards + Credit unused balance (HTTP 422)"]
        G2["Gate 2: DUNS Parent Cluster & Deal-Room Promo Lock<br/>Single PQA owner + Block self-serve coupons (HTTP 403)"]
        G3["Gate 3: Hierarchical Child ACL & EU VIES Gate<br/>Parent billing + Isolated child RBAC + VIES check (HTTP 451)"]
    end

    subgraph EnterpriseState["Unified Enterprise Org & General Ledger"]
        O1[Enterprise Parent Org<br/>Unified SSO/SCIM + 18 Isolated Child Workspaces]
        O2[(Net ELA Master Invoice<br/>+ VIES Consultation Token)]
    end

    W1 --> G1
    W2 --> G2
    W3 --> G2
    G1 -->|Pass| G2
    G2 -->|Pass| G3
    G3 -->|Mount Hierarchy| O1
    G3 -->|HTTP 409/200 Net Invoice| O2
```

### 3.3 Atomic Self-Serve Child-Card Sweep & Prorated ELA Invoice Roll-Up Sequence
```mermaid
sequenceDiagram
    autonumber
    participant VP as Enterprise Buyer (@acme.com)
    participant AE as PLS Migration & Billing Agent
    participant G as Proration & Hierarchy Gate
    participant B as Stripe / Zuora Unified Billing Engine

    VP->>AE: 1. Execute $120,000/yr Enterprise ELA Order Form (DNS TXT domain verified)
    AE->>G: 2. Request ELA activation & master invoice generation
    G->>B: 3. Scan all active self-serve subscriptions under verified @acme.com domains -> Find 18 subs
    B-->>G: 4. Compute exact-second unused prepaid balance across 18 subs = $14,600
    G->>B: 5. Atomic Transaction: Cancel all 18 child card auto-renewals + Issue $14,600 Credit Memo
    G->>O1: 6. Mount 18 workspaces as Isolated Child Workspaces under Parent Org (preserving ACLs)
    G-->>VP: 7. Issue Net ELA Invoice = $120,000 - $14,600 = $105,400 (Zero double-billing / HTTP 409)
```

---

## 4. 📊 4-Platform B2B SaaS `PLS` & Billing Consolidation Selection Matrix

| Evaluation Dimension | `Pocus / Common Room` (PLS Signal Platform) | `Stripe Billing + Salesforce CPQ` | `Zuora Billing + RevPro` | `WorkOS + Chargebee` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Warehouse-native product usage scoring, domain `PQA` roll-up & AE triggers | Unified self-serve card checkout + sales-assisted enterprise quoting | Multi-entity global parent-child billing & `ASC 606` revenue reallocation | DNS domain claiming, automated shadow-user capture & `SAML/SCIM` org mounting |
| **Domain-to-Parent `PQA` Clustering** | **Best-in-Class** (joins Snowflake telemetry, Clearbit/D&B & CRM hierarchy) | Requires CRM enrichment rules to cluster disparate self-serve customers | Native multi-tier `Parent-Child Account Hierarchy` | **Strong** (DNS TXT verification discovers all users matching corporate domain) |
| **Atomic Child-Card Cancel & Proration Credit** | Orchestrates sales triggers (delegates billing mutations to billing engine) | **Best-in-Class** (shared Stripe ledger enables instant child proration credit notes) | **Best-in-Class** (cross-subsidiary credit pooling & consolidated invoicing) | Supports subscription migration & promotional credit roll-ups |
| **Active Deal-Room Promo Suppression** | **Best-in-Class** (syncs CRM opportunity stage to suppress self-serve promo bots) | Requires bidirectional Salesforce-to-Marketing suppression rules | Back-office financial engine (not a marketing orchestrator) | Webhook-driven lifecycle state sync |
| **Live `EU VIES` VAT & Global Tax** | Not applicable | Native `Stripe Tax` with automated EU VAT ID & US nexus validation | Native Avalara / Vertex enterprise tax connectors | Built-in `EU VIES` validation & reverse-charge invoicing |
| **Reference Pricing (`official_list_price`)** | `$24,000–$85,000/yr` platform subscription | `Stripe Billing: 0.7%` recurring volume + CRM license | `$60,000–$200,000+/yr` enterprise contract | `WorkOS: $125/mo per enterprise connection` + `Chargebee` |

---

## 5. 🧪 `PLS` Domain Roll-Up & Prorated ELA Migration Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_b2b_saas_pls_domain_rollup_policy` in `lab/webiq_commerce_demo.py` modeling a `$490,000/quarter` post-ELA child credit-card double-billing dispute, deal-room self-serve coupon cannibalization, flat-merge RBAC leak, and unverified EU VAT risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$490,000/quarter` PLS migration double-billing and deal-cannibalization risk pool, enforcing Atomic Child-Card Proration Roll-Ups + Deal-Room Promo Locks + Hierarchical Child ACLs cuts net cost to `$284,200`, **saving `$205,800/quarter` (`-42.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks a `$120,000` ELA invoice that failed to cancel and credit `$14,600` across `18` active employee credit-card workspaces (`HTTP 422`), and intercepts a `30% Off` self-serve coupon sent during active enterprise redlines (`HTTP 403`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (unprotected baseline), `HTTP 422` (unmerged child credit cards or missing prorated credit roll-up), `HTTP 403` (self-serve coupon cannibalization during active deal or `DUNS` territory collision), `HTTP 451` (flat workspace merge breaking child `RBAC` ACLs or unverified `EU VIES` `0% VAT`), and `HTTP 409` (optimized atomic roll-up confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `B2bSaasPlsDomainRollupPolicyInput` and the exact-second child-subscription proration roll-up formula. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `100.0%` cent conservation and zero orphan recurring card charges across 100 simulated multi-workspace (`monthly + annual mix`) ELA roll-ups. |
| **Card 6** | `6/7 · LATENCY` | Local domain roll-up, deal-room lock, and proration calculation completes in `< 1.3ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Every B2B and AI SaaS company combining self-serve credit card checkout with enterprise sales; **Not for**: Consumer-only apps or legacy on-prem software with no self-serve tier. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Atomic Domain-Wide Child-Card Cancellation & Exact-Second Proration Credit**: Upon activating an Enterprise `ELA`, automatically cancel all recurring self-serve credit-card subscriptions under verified corporate domains and credit 100% of unused prepaid value onto the master invoice (`HTTP 422`).
- [ ] **Consumer Domain Exclusion & `DUNS Ultimate Parent` `PQA` Clustering**: Never group public email domains (`gmail.com`, `outlook.com`) into a corporate `PQA`; map all corporate subsidiaries to a single `DUNS` parent owner.
- [ ] **Active Deal-Room Self-Serve Coupon Suppression Lock**: Automatically block self-serve discount emails and in-app promo banners whenever `CRM_Opportunity_Stage >= SAL_DISCOVERY` (`HTTP 403`).
- [ ] **Hierarchical `Parent Billing Org -> Isolated Child Workspaces` Topology**: Centralize billing and `SAML/SCIM` at the parent organization while preserving each departmental workspace's private `RBAC` permissions (`HTTP 451`).
- [ ] **Synchronous `EU VIES` VAT Verification for Cross-Border `0%` Reverse Charge**: Validate and log the official `EU VIES` consultation token prior to issuing zero-rated cross-border B2B invoices.
