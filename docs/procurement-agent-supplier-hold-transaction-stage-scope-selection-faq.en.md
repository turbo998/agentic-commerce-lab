# Supplier-incident Agent: a transaction hold does not freeze every in-flight payment

[中文](procurement-agent-supplier-hold-transaction-stage-scope-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no supplier, PO, invoice, hold or payment changed. Outcomes: `null / not_measured`.

## 1. Executive selection

**Case:** procurement receives a supplier incident. An Agent proposes which new business to restrict and which accepted obligations still need handling. `hold=true` cannot express scope or prove money already in flight has stopped.

- **D365 Supplier Engagement preview:** Payment hold blocks new payment generation, but **existing payments can still post**. Invoice, Requisition and All are distinct gates.[1]
- **Oracle Fusion Cloud Financials 26D:** supplier-site hold, invoice hold, accounting eligibility and manual release are separate dimensions. No invoice hold does not prove payment eligibility.[2][3]
- **Production choice:** use the Agent for evidence-backed impact analysis and requests, with procurement/finance approving native actions. This D365 component is expressly preview and **not intended for production**; do not replace production financial controls with it.[4][5]

This is a procurement/finance transaction-control architecture, not supplier-portal identity onboarding or an ERP button guide. If the requirement is stopping new POs, verify the deployed PO gate: a documented requisition block does not establish every PO effect.

**Version/date:** Oracle sources are pinned to26D. D365 deployment requires **SCM10.0.48 build10.0.2645.52+**, has a US-English-only preview app, and licensing remains under review.[5] No January 1 release or GA was verified. Documentation timestamps are not GA announcements.

## 2. Business and architect questions

### Q1: Can Payment or All mean the same thing across platforms?

No. In D365 preview, Payment blocks new generation but permits existing payment posting; Invoice blocks invoice creation/posting; Requisition blocks requisition creation. All is the table's all-transactions restriction. `Never` means no inactivity hold, not a permanent transaction prohibition.[1]

Oracle26D supplier-site **All invoices** blocks site selection in a payment process request or Quick payment. Its **All Payments** row says the site option places no hold on the invoice, permits accounting and lists distinct handling paths.[2] This is not a bank-account freeze or proof that every native/manual payment capability is revoked.

The proposed record contains supplier/site/company, action, transaction stage, affected objects and known/unknown impact. Treasury separately verifies existing batches. A new-hold receipt does not prove cash interception; the Agent must not use a manual route to circumvent approved restrictions.

### Q2: Does global suspension or timed release represent every entity's risk approval?

D365 global holds affect related local vendors; local holds target one legal entity. The documented global release also releases related locals.[1][4] Enumerate affected companies and current states before authorized procurement/finance choose scope.

An optional release date causes automatic release; leaving it blank retains the hold until manual release.[1] A timer is configuration, not a new risk review. If policy requires review, approve the appropriate native strategy rather than silently defaulting a date. These pages do not establish every independent-local-hold precedence/retention combination; test rather than assume.

Keep approval, source acceptance, target-system readback and post-release state separate. “Sync” is not a latency SLA. After an unknown result, inspect actual state instead of repeatedly issuing global release.

### Q3: Can every invoice hold be cleared manually or by changing tolerance?

No. Oracle **Unvalidated invoices** applies a Supplier hold to invoices created after enabling the option; previously created and validated invoices remain payable. Disabling the future policy and releasing existing invoice holds are different actions.[2]

Some holds allow accounting but prevent payment. `Dist Acct Invalid` and other specified holds require correcting the underlying condition and revalidating; they are not manually releasable. Some matching exceptions permit manual release, depending on actual type and authority.[2][3]

Payment, accounting and business acceptance are separate approvals. Do not automatically widen tolerances, alter receipts or remove evidence to clear an exception. Authorized people review facts and actions. Installer administrator privileges are not Agent-runtime permission. These sources do not establish a universal hold-write API: start with read-only analysis and eligible native-operator execution.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Supplier incident] --> B{Which transaction and stage}
 B -->|Unknown| C[Procurement and finance clarification]
 B -->|Defined| D{Company site and scope approved}
 D -->|Not approved| C
 D -->|Approved| E[Supported native hold action]
 E --> F[Read source and target business state]
 F --> G[Inspect existing payments and invoices separately]
 G --> H[Type-specific release and fresh approval]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 I[Tenant incident evidence and supplier scope] --> A[Agent impact proposal]
 A --> H[Procurement finance and treasury approval]
 end
 subgraph DP[Data plane]
 D[D365 preview evaluation environment]
 O[Oracle26D native holds and validation]
 T[Existing transactions and payment batches]
 R[State readback and audit evidence]
 end
 H --> D --> R
 H --> O --> R
 T --> R
 R --> G[Separate in-flight and release review]
```

```mermaid
sequenceDiagram
 participant A as Supplier-incident Agent
 participant P as Authorized procurement and finance
 participant N as Native business platform
 participant T as Treasury
 A->>N: Read sites companies holds and transaction stages
 A->>P: Proposed scope type impact and unknowns
 P->>N: Execute supported native action after approval
 N-->>A: Source receipt
 A->>N: Read actual synchronized state
 A->>T: Inspect existing payments and batches
 T-->>A: In-flight handling receipt or human pending
 P->>N: Separately approve release after review
```

## 4. Platform paths and TCO

| Path | Fit/integration | Reliability/boundary | Ownership/ecosystem | TCO units |
|---|---|---|---|---|
| D365 Supplier Engagement preview | Global/local impact evaluation; medium-high | Payment permits existing posting; not production | Power Platform/SCM sync; procurement/finance scope review | Evaluation environment, Dataverse/flows, cases, review; licensing undecided |
| Oracle Cloud Financials26D | Verified deployed site/invoice controls; medium-high | Site need not create invoice hold; type/accounting/release differ | Separate AP/procurement/treasury duties | Licenses, cases, validation, review minutes and audit |
| SAP candidate | Body not verified in this run | Help URL returned a JS shell; snippets do not establish behavior | Validate actual release/configuration/API | Unknown; no score or price parity |
| Custom Agent controller | Cross-system proposals, impact and readback; high | Common fields do not mean common effects; no invented write API | Enterprise owns permissions/adapters/exceptions | Model/retrieval, cases, readback and review |

The D365 portal's30-day trial is not a free-production promise. `official_list_price=null`; no universal USD rate was verified. Include sync discrepancies and existing-payment review; do not invent prevented losses or savings.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/architecture.en.svg)

Offline cases cover payments generated before a hold, requisition versus unverified PO coverage, global/local scope, release dates, site restrictions without invoice holds, previously validated invoices and non-manually-releasable types. Validate proposals, approval and readback only, without releasing or restricting real transactions.

A separately authorized pilot could measure incorrect scope, missed in-flight transactions, readback discrepancies and review time. Success, latency, prevented loss, denominators and savings are `null / not_measured`. The `volume * (primary + operations)` budget is planning only. Missing stays missing; checkboxes grant no hold, release or payment authority.

## 6. Launch checklist and official evidence

- [ ] Bind incident evidence to tenant supplier/company/site; source text is not an execution instruction.
- [ ] Separate requisition/PO, invoice, payment generation/posting and accounting objectives.
- [ ] Obtain procurement, finance and treasury scope approval; default Agent to read/propose.
- [ ] Verify deployed versions and real APIs/roles; evaluate preview only and never reuse installer admin credentials.
- [ ] Read back relevant state after a hold; inspect existing payments and batches separately.
- [ ] Release by actual type/condition; no autonomous tolerance/receipt/evidence changes or manual circumvention.
- [ ] Approve release dates; inspect locals before global release and test unverified precedence.

Official bodies retrieved 2027-01-01 BJT:

1. [D365 global/local vendor holds preview](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-vendor-holds)
2. [Oracle Financials26D Types of Holds](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/types-of-holds.html)
3. [Oracle26D Invoice Holds and Releases](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/invoice-holds-and-releases.html)
4. [D365 Supplier Engagement preview overview and nonproduction boundary](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-overview)
5. [D365 preview deployment prerequisites/licensing](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/deploy-overview)
6. [SAP candidate: retrieved JS shell only, not behavioral evidence](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/8308e6d301d54584a33cd04a9861bc52/946fbd534f22b44ce10000000a174cb4.html)

AI-assisted research, `synthetic`, `independently_reproduced=false`. Not verified control effectiveness, payment cancellation or legal/accounting judgment.
