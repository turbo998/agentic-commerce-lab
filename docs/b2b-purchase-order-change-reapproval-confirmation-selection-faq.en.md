# Purchase-order change agents: reapproval, supplier confirmation and active revisions

**Language**: English | [中文](b2b-purchase-order-change-reapproval-confirmation-selection-faq.md)  
**Shift**: December 21, 2026 · Round 27  
[H5](../reports/2026-12-21-commerce-selection/po-changes/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/po-changes/index.en.html)

## ① 📌 Conclusions

**Internally Approved, supplier accepted, ERP Confirmed and implemented changes differ.** Retail replenishment changes affect downstream delivery promises, receipts and invoices. Old PO approval does not cover every new revision.

| Path | Fit | Gate |
|---|---|---|
| Dynamics365 SCM | Existing purchasing/vendor collaboration | Request change/reapproval rules/vendor response/actual journal |
| Oracle26D | Existing change-order flow | Creation/approval/applicable dispatch-ack/implementation revalidation |
| SAP flexible workflow | Existing SAP purchasing configuration | Read version2025 FPS1; backend configuration/change triggers/recipients |

No actual PO/vendor/approval/cancellation/receipt/payment actions. Savings/delivery improvements/p95/fees unmeasured.

## ② 🎯 Q&A

### Q1: Does Approved or supplier acceptance authorize promising a new delivery date?

Not alone. SCM change-managed approved orders return to Draft through Request change, with reapproval policy deciding required changes. Native workflows support legitimate automatic approval; do not force redundant review of every preapproved low-risk action.[S1]

Vendor-collaboration acceptance can auto-confirm when configured, but requires the Confirm accepted purchase orders from vendor collaboration batch job. Rejection can leave In external review. Pro-forma confirmation is a report without confirmation journal.[S1]

Actual confirmation archives that revision and runs configured budget/order checks. Publish downstream promises from actual effective versions and supplier agreement, not a new message or isolated acceptance label.

### Q2: Does Oracle approval immediately update the PO and require supplier re-signing every field?

Not necessarily. Oracle26D separates creation/approval/dispatch/implementation. Implementation validates again, updating the active document only if valid; otherwise it cancels the change order and notifies the initiator.[S2]

Supplier acknowledgment on external changes is configurable. Work area controls proposed scope; procurement agent is a business role, not an automatic AI permission grant.[S2]

Review original/new values, initiator, amount and contract deviations. Read actual communication/ack/implementation history; do not route around native authority.

### Q3: Can zeroing/canceling erase received, invoiced or paid obligations?

No. Confirmed SCM orders cannot be deleted; cancellation is limited to applicable unregistered/unreceived/uninvoiced remainder and requires workflow approval under change management.[S1] Existing receipts/invoices/funds need their own corrections.

Names differ by object: SCM PO Finalized means financially closed/non-editable, while the prior round's BC draft finalization creates an unposted document.[S1]

SAP's read procurement guide shows2025 FPS1 and configurable flexible approval. Its Customizing overview explicitly requires verification of backend details.[S3][S4] Do not infer universal change defaults or mix this version with MDG documentation.

## ③ 🧭 Architecture

Use original procurement authority and typed states.

```mermaid
flowchart TD
    A["Retail/B2B PO change"] --> B{"Original authority"}
    B --> D["SCM Request change/reapproval"]
    B --> O["Oracle change order/implementation"]
    B --> S["SAP actual flexible configuration"]
    D --> V["Old/new revision/scope/receipts/invoices"]
    O --> V
    S --> V
    V --> R["Configured automatic/human approval"]
    R --> C["Applicable supplier confirmation/active revision"]
    C --> P["Supported downstream promise, not automatic refund"]
```

Proposals, internal authority, supplier collaboration and fulfillment are separate.

```mermaid
flowchart LR
    Intent["Procurement change need"] --> Agent["Scoped proposal/difference"]
    PO["Original PO/revision/receipts/invoices"] --> Agent
    Agent --> Native["Native ERP workflow"]
    Policy["Fields/amount/category/roles"] --> Native
    Native --> Supplier["Applicable communication/ack"]
    Supplier --> Active["Actual confirmation/implementation"]
    Active --> Down["Reassess sales/inventory/delivery promises"]
    Active --> Evidence["Original confirmed revision/history/errors"]
    Receipt["Existing receipts/invoices/funds"] --> Separate["Separate corrections/compensation"]
```

Read effective results after submission and approval.

```mermaid
sequenceDiagram
    participant Agent
    participant ERP
    participant Approver
    participant Supplier
    participant Downstream
    Agent->>ERP: Original revision/scoped proposal
    ERP->>Approver: Configured reapproval/rules
    Approver-->>ERP: Correct revision/scope approval
    ERP->>Supplier: Applicable change/ack requirement
    Supplier-->>ERP: Acceptance/rejection/new proposal
    ERP->>ERP: Current checks/confirm or implement
    alt Not effective or invalid revision/check
        ERP-->>Agent: Explicit pending/failure
    else Actual active revision
        ERP-->>Downstream: Verified revision/promise facts
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| SCM | Existing purchasing/portal | Change policy/roles/confirmation batch/events | Approved/accepted/Confirmed; pro-forma no journal | ERP/portal/rules/batch/exceptions |
| Oracle26D | Existing change orders | Work areas/approval/dispatch/optional ack/implementation | Approval not implementation; revalidate/archive | Modules/collaboration/history/recovery |
| SAP read2025 FPS1 | Native flexible approval | Backend tasks/recipients/change tests | Overview not every default or Cloud-edition promise | ERP/configuration/integration/operations |
| Multi-ERP control | Shared intake/customer promises | Provider/object/status/revision mapping | Not substitute approval/supplier obligations | Tools/state/events/reconciliation/review |

All costs unmeasured. Use preapproved native automation, with appropriate review beyond scope or on unknown facts; models do not self-authorize changes.

## ⑤ 🧪 Delivery/TCO plan and seven cards

```text
Plan:approved not confirmed/accepted before batch/pro-forma
     /invalid implementation/internal fields/partial receipts/invoices
     /duplicates/out-of-order acknowledgments
Bind=provider+object+PO+old/new revisions+approval scope+effective result
TCO=ERP/portal/configuration+approval/collaboration+events/state
   +downstream reassessment/exceptions
Delivery improvement/savings/duplicate rate/p95/fees:not_measured
```

Reconcile unknown submissions before duplicate changes. New PO dates do not authorize customer-order cancellations/refunds.

[H5](../reports/2026-12-21-commerce-selection/po-changes/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/po-changes/index.en.html) are synthetic readiness. The official icon represents the SCM product actually compared, not every platform.

**Current watch**: SCM rules, Oracle26D lifecycle and live SAP2025 FPS1 overview/configuration read. No same-day launch inferred from page/version dates.

## ⑥ 🛠️ Launch checklist

- [ ] Bind original PO/object/revision/approval scope.
- [ ] Separate inquiry from formal change.
- [ ] Verify SCM change/reapproval policy.
- [ ] Preserve legitimate automatic versus human approval scopes.
- [ ] Read supplier acceptance/batch/actual confirmation separately.
- [ ] Pro-forma is not journal confirmation.
- [ ] Separate Oracle approval/dispatch/optional ack/implementation.
- [ ] Failed implementation is not an active new version.
- [ ] Business work-area roles do not automatically belong to AI.
- [ ] Verify SAP edition/version/backend/change triggers.
- [ ] Cancellation does not erase registered/received/invoiced history.
- [ ] Do not unify same-named states across objects/providers.
- [ ] Reconcile duplicates/order/unknown results.
- [ ] Downstream promises/refunds need separate facts/authority.
- [ ] Authorize actual vendor/change/approval/receipt/funds trials separately.

**Official sources, accessed December22 BJT**

- [S1 SCM approval/confirmation/change/cancellation](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-order-approval-confirmation)
- [S2 Oracle26D lifecycle](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/change-order-life-cycle.html)
- [S3 SAP configuration overview](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE_UPA/864aed6a14ab4ef4af3c5c3b4110c6ad/c1acc9fa4c2041be952bb7c1c8f902ae.html?locale=en-US)
- [S4 SAP Customizing overview](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE_UPA/864aed6a14ab4ef4af3c5c3b4110c6ad/7921e8c7ef4b4722b54b997639a6a0ad.html?locale=en-US), read live at2025 FPS1.

AI-assisted architecture research, no actual procurement/finance; verify deployment controls and commercial obligations.
