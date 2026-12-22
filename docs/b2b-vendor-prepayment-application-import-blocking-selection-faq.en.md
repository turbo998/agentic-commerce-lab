# B2B supplier prepayments: posted advances, invoice application and new payment authority differ

[中文](b2b-vendor-prepayment-application-import-blocking-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/vendor-prepayment-application/index.en.html)

## ① Summary: an imported final invoice can advance without the prepayment having been applied

**Treat prepayment application as a separately evidenced accounting allocation, not as invoice matching or a new transfer.** Dynamics 365 Finance has distinct PO-linked prepayment-invoice and prepayment-journal-voucher methods. Its imported-invoice automation separately controls whether eligible prepayments are applied and whether a failure blocks follow-up automation. [S1–S3]

**Synthetic case:** a retail business prepays a supplier for seasonal packaging. A smaller first delivery invoice arrives through an integration. The agent must not pay the gross invoice again merely because imported-invoice processing proceeds, or clear a block by changing a control without approval.

This topic is **supplier advance application and import-failure policy**, not early-payment cash discounts, consumer deposits or generic payable funding/export. No PO, journal, payment, invoice, workflow or configuration was created or changed.

Official primary bodies accessed **2026-12-23 BJT**. They describe D365 Finance configuration and different entry paths; their update metadata is not a launch/GA announcement. Verify actual tenant version, enabled features, legal entity, posting profiles and licensed functionality. No universal fee, SLA or production result is established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: do not infer payment or matching from an advance document

### Q1: are a PO prepayment invoice and a prepayment journal voucher equivalent?

No. S1's PO-linked method defines a prepayment value, posts a prepayment invoice, pays/settles it, then applies the settled advance against the standard invoice and pays the approved remainder. A posted prepayment invoice alone is not proof of an already paid deposit.

The journal-voucher method marks a payment as a prepayment and uses configured posting profiles. It does not provide the same PO-level prepayment tracking, although a posted prepayment can be marked for PO settlement. Do not copy PO application fields or tracking guarantees onto the journal method.

S1 says only one prepayment definition can be attached to a PO; use the documented journal approach where multiple prepayments are needed. Do not manufacture multiple PO definitions to represent milestones. Taxes, accounts and financial dimensions follow their own configuration and jurisdiction-specific review; this research is not an accounting opinion.

### Q2: why can the smaller first imported invoice require manual allocation?

S2 says imported-invoice automation finds corresponding advances from PO numbers and adds application lines when eligible. With several invoices per PO, it applies the advance to the **first imported relevant invoice**, not necessarily the invoice with the earliest business date or largest balance. If the prepayment exceeds the invoice amount, automatic application fails and requires manual handling. Do not assume it automatically allocates the maximum possible portion.

For multiple POs on one invoice, the process can apply advances from all relevant POs. Keep legal entity, vendor, PO, advance, standard invoice and application identities; invoice import order is operationally material.

Application lines are **excluded from invoice matching** under S2. They therefore do not prove receipt of packaging, correct product quantities/prices or satisfaction of three-way matching. Match goods/service evidence independently and reconcile the actual remaining payable before a separately approved payment.

S1's `Prepayment application policy` covers manually created final invoices and explicitly says data-entity invoices do not use that policy. S2/S3 describe a **separate imported-invoice automation setting**. These are not one universal “Automatic” switch; verify the actual entry path and applicable configuration rather than declaring the pages interchangeable.

### Q3: is toggling Include in automated processing a harmless retry?

Not necessarily. S2/S3 distinguish **automatic application** from **block follow-up on application failure**. With blocking enabled, a failed application remains pending/blocked until resolved. With blocking disabled, subsequent automation can continue and application can occur later during settlement. Continued workflow is not evidence that the advance was applied or that gross payment is safe.

S2 describes temporarily excluding a blocked invoice to apply the advance manually and then re-including it. It also documents an explicit **manual bypass** path: re-inclusion with confirmation to ignore the existing advance writes a bypass entry in automation history. An agent must not present that choice as a neutral refresh. Require the finance owner to approve any exception and record why the advance remains unapplied.

S1 distinguishes reversing a prepayment's **application** from reversing the original **payment settlement**. After a standard invoice has been applied, payment-settlement reversal is restricted; the documented application-reversal action can make the advance available for another invoice. Neither operation is a supplier cash refund. Read the actual vouchers/application balances and use the supported, separately authorized path; do not generate compensating transfers to repair a label.

## ③ Three diagrams: advance method, accounting architecture and authorized resolution

Logical roles are shown as text without invented product icons.

### Decision tree

```mermaid
flowchart TD
    A["Supplier invoice with possible advance"] --> B{"PO prepayment invoice or journal method?"}
    B --> C["Read actual payment, settlement and remaining application"]
    C --> D{"Manual entry or imported invoice?"}
    D -->|Manual| E["Read manual application policy"]
    D -->|Imported| F["Read separate import-application and failure-block controls"]
    E --> G{"Eligible allocation applies successfully?"}
    F --> G
    G -->|Yes| H["Read actual application and independently match goods"]
    G -->|No or unknown| I["Finance exception; no silent bypass or gross repayment"]
    H --> J["Approve only actual remaining payable"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Procurement and finance control plane"]
        A["Agent allocation proposal"] --> P["Legal entity, supplier, PO and advance authority"]
        P --> F["Finance-approved application or exception"]
    end
    subgraph DP["Accounting data plane"]
        O["PO and prepayment definition"] --> V["Prepayment invoice"]
        V --> S["Actual paid and settled advance"]
        J["Prepayment journal path"] --> S
        I["Standard supplier invoice and import provenance"] --> X["Supported application processing"]
        S --> X
        F --> X
        X --> L["Application ledger and remaining advance"]
        I --> M["Independent goods and invoice matching"]
        L --> R["Remaining payable reconciliation"]
        M --> R
        R --> B["Separately authorized payment and bank evidence"]
    end
```

### Authorization and application sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant D as D365 adapter
    participant F as Finance owner
    participant L as Application ledger
    A->>D: Read invoice source, PO, advance payment/settlement and controls
    D-->>A: First relevant imported invoice and actual eligible advance
    alt Automatic application succeeds
        D-->>L: Native application lines and balances
    else Advance exceeds first invoice or another failure
        D-->>A: Native failure and actual block/continue state
        A->>F: Allocation exception with unpaid remainder and evidence
        F->>D: Approve supported manual application or explicit documented exception
        D-->>L: Actual application or recorded bypass, not assumed success
    end
    A->>D: Read independent receipt/matching and current remaining payable
    A-->>F: Advance application, goods evidence and payable separately
    Note over A,F: New payment or supplier refund requires separate authority
```

## ④ Comparison matrix: select the actual advance and invoice-entry path

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| PO-linked prepayment invoice | Supplier deposit requiring PO-level tracking | PO definition, prepayment invoice, actual payment settlement and final application | Posted is not paid; one PO definition; reversal restrictions | D365 procurement/AP accounts and dimensions | License, configuration and finance operations |
| Prepayment journal voucher | Advance without the same PO-invoice tracking or multiple-payment needs | Prepayment flag, posting profile and supported settlement | Not the PO-invoice tracking contract; tax treatment separate | AP/AR journal framework | Posting controls and reconciliation |
| Manual final-invoice application | Finance-created invoice under configured application policy | Settled advance and manual-entry policy | Do not assume that policy drives data-entity imports | AP invoice-entry workflow | Review and allocation |
| Imported-invoice automatic application | Eligible PO-linked advances on imported invoices | Separate import switch, PO lookup and first-relevant-invoice handling | Excess advance can fail; application lines do not count as matching | Invoice import plus AP automation | Integration and exception workload |
| Failure blocking / explicit bypass | Govern unresolved application exceptions | Failure-block setting, actual history and owner approval | Continue/bypass is not applied; avoid duplicate gross payment | Workflow governance, not money movement | Finance review and audit |

## ⑤ Cost and benefit: applying an existing advance is not a new saving or cash payment

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/vendor-prepayment-application/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Import ordering, excess advances and reversals are planned cases, not executed tests.

- `Remaining_applicable_advance = Native_settled_advance - Net_valid_applications`, using supported voucher/application balances and reversals; do not subtract a reversed application twice.
- `Remaining_payable = Native_standard_invoice_balance_after_valid_applications_and_other_settlements`; do not use the imported gross amount by default.
- `Application_cash_movement = No_new_transfer_from_allocation_itself`; actual bank payment/refund evidence remains separate.
- `C_total = Applicable_D365_terms + Posting_and_import_configuration + Matching_integration + Application_reconciliation + Exception_review + Audit`.
- `B_net = Verified_avoided_work_and_duplicate_payments - Incremental_cost - Verified_loss`; no automation rate or financial benefit was measured.

**Official prices:** no numeric D365, integration or payment fee list was verified. Synthetic invoice amounts, operating volumes and task times are unspecified. No inferred zero costs, deposit percentages or commercial guarantees.

## ⑥ Launch checklist and official sources

- [ ] Identify actual legal entity, vendor, PO and standard invoice.
- [ ] Distinguish PO prepayment invoices from journal vouchers.
- [ ] Verify actual payment settlement, not only posted advance invoices.
- [ ] Read native remaining application balances and prior applications.
- [ ] Check one-definition-per-PO constraints before modeling milestones.
- [ ] Preserve invoice creation/import provenance and processing order.
- [ ] Separate manual application policy from imported-invoice switches.
- [ ] Detect excess advances on the first relevant imported invoice.
- [ ] Match receipt, price and quantity independently of application lines.
- [ ] Read failure-block controls and actual automation history.
- [ ] Never toggle processing to conceal or silently bypass an exception.
- [ ] Require owner approval and visible history for an explicit bypass.
- [ ] Re-read remaining payable before any separately approved payment.
- [ ] Distinguish application reversal from payment-settlement reversal.
- [ ] Do not treat either reversal as a supplier cash refund.
- [ ] Verify actual version, feature configuration, posting profiles and commercial terms.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Prepayment invoices versus prepayments](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/prepayments-invoices-vs-prepayments): method differences, actual settlement, manual policy, single PO definition and distinct reversals.
- **S2** [Automatically apply prepayments to vendor invoices](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/apply-prepymnts-overview): import-order allocation, excess failures, matching exclusion and explicit bypass.
- **S3** [Set up vendor invoice automation options](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/vnd-invoice-set-up-options): separate application/block controls, workflow prerequisites and inclusion state.

AI-assisted original architecture synthesis. Procurement, finance and accounting owners approve real allocations, exceptions and payments; none executed.
