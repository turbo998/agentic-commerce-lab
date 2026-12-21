# Supplier bank changes: separate saved proposals, approval and payment release

**Language**: English | [中文](b2b-supplier-bank-change-approval-payment-selection-faq.md)  
**Shift**: December 21, 2026 · Round 25  
[H5](../reports/2026-12-21-commerce-selection/supplier-bank-change/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/supplier-bank-change/index.en.html)

## ① 📌 Conclusions

**Saved, submitted, approved, active/replicated and authorized payment are different states.** Agents organize evidence, not turn emailed bank details into payment destinations. Master-data approval is not account-ownership verification or release of funds.

| Path | Fit | Gate |
|---|---|---|
| Dynamics365 Finance | Existing AP/vendor bank workflow | Create/update/fields/data entities separately; proposals do not auto-submit |
| Oracle Procurement26D | Supplier profile/change requests | Opt-in/rules; UI versus import/REST coverage |
| SAP S/4HANA MDG | Central governance/multiple ERPs | Staging/active/replication versus downstream funds |

Synthetic fields only; no actual bank data/configuration/verification/payments. Loss prevention, savings, p95 and fees unmeasured.

## ② 🎯 Q&A

### Q1: Can an apparently genuine email update the ERP and release an approved invoice?

Not by itself. Bind requester/supplier/entity/site, original/proposed values, evidence, independent trusted-channel confirmation, native approval and payment-bank revision. The confirmation channel must not come from the same change request; minimize/mask logs.

These are reference controls, not claimed automatic bank-ownership checks. Legitimate factoring may use a different payee with appropriate assignment/approval; name similarity proves neither legitimacy nor fraud.

Pending new values must not silently replace approved ones. Continuing legitimate payments to the previous approved account follows explicit organizational policy, not model-imposed blanket freezes or account switching.

### Q2: Why inspect web, import, API and Save/Submit separately?

Finance create approval can cover web/data-entity new records. Web updates cover configured protected fields; entity updates have a separate behavior. Create change proposals updates non-protected fields and stages protected values, **without automatically starting workflow**.[S1]

Oracle26D requires feature choices and at least one configured approval rule, with no default rules. Its implementation guide says supplier import/REST does not raise these change requests. UI approval does not establish every integration endpoint's coverage.[S2]

Oracle Save stores bank changes without submission; Submit routes them, while non-controlled profile fields can take effect immediately. Listed bank changes include primary/factor accounts, supporting documents and configured DFFs.[S3] Validate each field/channel/role rather than route around controls.

### Q3: Does MDG approval or a Finance Approved label release payment?

No. The live SAP page displays **2025 FPS02 (Oct2026)**: change requests stage data before approval/activation; configured validity/required-field errors prevent activation.[S4] Bank ownership, downstream replication and payment policy are not thereby all completed.

Finance distinguishes Approved, changes not submitted and Approved, pending changes. An approved old record can coexist with a new proposal.[S1]

Before payment, bind supplier/entity/site, active approved bank/version, actual destination/currency/amount and separate payment approval. Unknown/mismatched revisions require explicit policy/review, not retries/recreated records. Reconcile actual bank/funds outcomes separately.

## ③ 🧭 Architecture

Select existing master-data authority, then verify channel coverage.

```mermaid
flowchart TD
    A["Supplier bank change"] --> B{"Master authority"}
    B --> F["Finance vendor bank workflow"]
    B --> O["Oracle profile change request"]
    B --> S["SAP MDG staging/active"]
    F --> C["Fields/channels/roles/original-proposed"]
    O --> C
    S --> C
    C --> V["Independent verification/configured approval"]
    V --> R["Actual active/replicated version"]
    R --> P["Separate payment approval/execution"]
```

Separate request evidence, governance and funds.

```mermaid
flowchart LR
    Request["Email/attachment/portal request, not authority"] --> Agent["Candidate/evidence reference"]
    Agent --> Verify["Known independent channel/payee assignment"]
    Verify --> Proposal["Native ERP/MDG proposal"]
    Proposal --> Approval["Appropriate role approval"]
    Approval --> Active["Active bank record/version"]
    Active --> Replication["Downstream entity/site confirmation"]
    Replication --> Pay["Payment target/scope/approval"]
    Pay --> Bank["Original bank/payment outcome"]
    Bank --> Audit["Reconcile with protected evidence"]
```

Do not let unknown bank revisions enter new payments.

```mermaid
sequenceDiagram
    participant Agent
    participant Master
    participant Reviewer
    participant Pay
    Agent->>Master: Original supplier/scope/proposal/evidence
    Master-->>Agent: Proposal/change-request state
    Agent->>Reviewer: Independent verification and differences
    Reviewer->>Master: Approve correct revision under policy
    Pay->>Master: Read actual active/replicated bank version
    alt Version or target or approval mismatched/unknown
        Pay->>Reviewer: Explicit reason and approved risk policy
    else Matched and separately authorized payment
        Pay->>Pay: Original execution/idempotency/reconciliation
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Finance | Existing Dynamics AP | Feature/workflow/fields/entities/roles | Proposal not submitted; old approval versus pending values | ERP/integration/review/payment reconciliation, unmeasured |
| Oracle26D | Fusion supplier governance | Opt-in/rules/supplier-address-site/channels | Save versus Submit; supplier import/REST not this CR | Modules/rules/channel governance/evidence/operations |
| SAP MDG2025 FPS02 | Central/multiple downstream systems | Model/checks/stewards/active/replication | Supplier governance, not bank-ownership or universal cloud API | MDG/ERP/replication/checks/operations |
| Shared control layer | Multi-ERP intake/payment gate | Identity/events/revision/evidence/policy | Does not replace native approval; explicit unknown states | Engineering/audit/events/recovery |

These are governance paths, not a ranking of bank-validation AI. Do not assume undocumented APIs, licenses or verification.

## ⑤ 🧪 Risk plan, TCO and seven cards

```text
Plan:new/update/primary-factor/attachments/unsubmitted import
     /concurrent changes/withdrawal/replication lag/payment-bank mismatch
Bind=supplier+legal entity/site+change version+active bank+payment scope
TCO=governance/integration+independent verification+approval/evidence
   +replication/revision+payments/reconciliation+exceptions
Wrong-payment/fraud-prevention/review savings/p95/fees:not_measured
```

Blocking a synthetic proposal is not measured prevented loss. Valid format/IBAN is not ownership. Policy governs continued use of previous approved accounts; no model-invented freezes.

[H5](../reports/2026-12-21-commerce-selection/supplier-bank-change/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/supplier-bank-change/index.en.html) cover proposals, channel coverage and payment revisions, not real bank trials.

**Current watch**: Current Finance, Oracle26D and live SAP2025 FPS02 contracts were read. They are not claimed December21 launches; the dated launch is Round24.

## ⑥ 🛠️ Launch checklist

- [ ] Treat incoming bank details as candidates.
- [ ] Bind supplier/entity/site/legitimate payee assignments.
- [ ] Confirm through an independently known channel.
- [ ] Configure original/proposed values and maker/checker authority.
- [ ] Test Finance create/update/protected fields/entity behavior.
- [ ] Confirm submission after entity-created proposals.
- [ ] Test Oracle rules and UI/import/REST separately.
- [ ] Distinguish Save/Submit/approved/active.
- [ ] Include primary/factor/documents/applicable DFF changes.
- [ ] Verify MDG staging/checks/active/downstream replication.
- [ ] Match bank revision/target/amount/currency/payment approval.
- [ ] Handle withdrawal/rejection/concurrency/unknown replication explicitly.
- [ ] Do not bypass controls via retries/recreated records.
- [ ] Existing approved-account payments follow explicit policy.
- [ ] Protect evidence/mask logs; approve real ERP/bank tests separately.

**Official sources, accessed December22 BJT**

- [S1 Finance workflow](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/vendor-bank-account-workflow)
- [S2 Oracle26D configuration](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/how-you-configure-internal-changes-on-supplier-profile-approvals.html)
- [S3 Oracle26D bank changes](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/internal-supplier-profile-bank-account-change.html)
- [S4 SAP current change processing](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/6d52de87aa0d4fb6a90924720a5b0549/103bc6366e8b43a2af4a18cc6cbbca40.html?locale=en-US), read live at 2025 FPS02.

AI-assisted research, no actual bank/customer/financial actions or invented service icons; not legal/account-ownership assurance.
