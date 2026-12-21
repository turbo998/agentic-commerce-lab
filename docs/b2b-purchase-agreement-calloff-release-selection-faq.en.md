# B2B replenishment agents: purchase commitments, call-off POs and budgets

**Language**: English | [中文](b2b-purchase-agreement-calloff-release-selection-faq.md)  
**Shift**: December21,2026 · Round15  
[H5](../reports/2026-12-21-commerce-selection/procurement-calloff/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/procurement-calloff/index.en.html)

## ① 📌 Conclusions

**Long-term agreements provide prices/commitments for repeat replenishment; remaining commitment is not a budget reservation or approved PO.** Bind office-supply releases to agreement lines, dates, prices/units, consumption, organizational budget and original PO states.

| ERP | Model | Easily misread boundary |
|---|---|---|
| Dynamics365 SCM | Quantity/value/category commitments | Max is enforced applies to PO lines, not PRs; PRs do not reserve commitment |
| SAP S/4HANA | Quantity/value contracts/release orders | Documented target warnings are not automatically hard budget rejection |
| Oracle Fusion26D | Blanket/contract agreements/automation | Agreement Amount is expected spend; Amount Limit is the corresponding limit |

Existing-agreement call-offs, not e-signing/PunchOut. No real PRs/POs/supplier messages/payments. Outcomes `not_measured`.

## ② 🎯 Q&A

### Q1: Do two PRs reserve separate portions of the agreement?

Dynamics explicitly permits PRs to inherit pricing yet request more than the maximum: unapproved PRs do not reserve agreement quantity/amount. Max is enforced applies to cumulative related PO lines.[S1] Two agents reading one balance do not receive two reservations.

Read current agreement/budget before actual release and rely on ERP enforcement/approved budget mechanisms. Prechecks do not replace server-side execution. Reconcile unknown PO outcomes by business key; do not generate another order or split purchases to evade controls.

A PO can mix agreement-linked and unrelated lines.[S1] Staying within agreement spend does not establish that the whole PO/cost-center budget is approved. All lines follow applicable purchasing authority.

### Q2: Why can changing a fixed price break fulfillment reporting?

With Dynamics Price and discount is fixed, changing PO price away from the commitment breaks linkage, and that line stops contributing to fulfillment.[S1][S2] Do not silently reprice/unlink/disable maxima to submit. Use authorized amendment/repricing with version/impact tracking.

Receipt dates must fall within validity, and an agreement must be Effective. Select the agreement when creating the PO, not retrospectively assume linkage.[S1] Confirmation separately preserves version history: official docs allow PO creation without confirmation. Distinguish native capability from stricter enterprise policy.

Read original price units/commitment types/vendor/organization/address/line relationships. Oracle cumulative versus noncumulative breaks also use different quantity bases; matching SKUs do not justify copying the last price.[S5]

### Q3: Do SAP targets, Oracle limits and auto-created orders mean auto-approved?

No. SAP's course describes quantity/value targets, release consumption and warnings when exceeded. This does not mean stronger SAP controls are impossible, but the target alone does not establish a hard cap. PR approval/automatic approval, sourcing and PO generation are separate steps.[S3]

Oracle26D distinguishes expected amount from Amount Limit and validates cumulative releases/minimum releases. Automation separately configures Automatically generate orders and Automatically submit for approval; submission is not approval. Requisition consolidation can also change when POs are generated/grouped.[S4][S6]

Legitimate repeat buying can automate within preapproved scope and actual ERP approval policy, without redundant clicks. Automatically generated/submitted does not mean supplier accepted, unlimited commitment or paid.

## ③ 🧭 Architecture

Use agreement/native release controls, not a prompt-maintained budget ledger.

```mermaid
flowchart TD
    A["Repeat office-supply buying"] --> B{"Existing ERP"}
    B -->|Dynamics| D["Commitment/Effective/Max/PO line linkage"]
    B -->|SAP| S["Quantity-value target/releases/approval"]
    B -->|Oracle26D| O["Amount Limit/BU-site/generate-submit"]
    D --> V["Current agreement/prices/releases/separate budget"]
    S --> V
    O --> V
    V --> G{"Scope and native checks met?"}
    G -->|Yes| P["Idempotent actual PO workflow"]
    G -->|No/unknown| H["Draft/explicit procurement review"]
```

Replenishment recommendations do not own contract changes or funds approval.

```mermaid
flowchart LR
    R["Approved demand/frequency/scope"] --> L["Agent quantity/date proposal"]
    L --> C["Agreement validity/line/price/unit/organization"]
    C --> B["Purchasing authority/separate budget"]
    B --> E["ERP PR→call-off PO adapter"]
    E --> F["Actual approval/send/supplier response"]
    F --> Q["Receipt/invoice/payment workflows"]
    E --> A["Original consumption/linkage/business key/version"]
```

Reading the same headroom does not create two reservations.

```mermaid
sequenceDiagram
    participant Buyer as Procurement owner
    participant Agent
    participant ERP
    participant Supplier
    Buyer->>Agent: Approve policy/organization/budget scope
    Agent->>ERP: Current agreement/prices/releases/budget
    ERP-->>Agent: Facts, not a PR reservation
    Agent->>ERP: Unique-key authorized PR/PO request
    ERP->>ERP: Cumulative/linkage/budget/approval checks
    alt Outside scope or unknown outcome
        ERP-->>Agent: Explicit limit/draft/reconciliation
        Agent-->>Buyer: No evasive splitting or duplicate PO
    else Native process permits
        ERP->>Supplier: Actual approved/sent release
        ERP-->>Agent: PO/linkage/approval/send facts
        Agent-->>Buyer: Truthful receipt, not payment/delivery guarantee
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Risk/operations | TCO |
|---|---|---|---|---|
| Dynamics agreements | Existing SCM procurement | Commitments/create-time selection/line dimensions/budget | No PR reservation; fixed-price unlinking; Effective/receipt dates | License/adapters/versions/recovery/hosting |
| SAP contracts | Existing S/4HANA | Targets/releases/sourcing/group access/jobs | Warning not automatically hard cap; leakage/pricing | ERP/budget/workflow/operations |
| Oracle Fusion26D | Central BUs/repeat buying | Sites/BUs/limits/generate-submit/grouping | Expected amount versus limit; submit not approve | App/implementation/automation/reconciliation |
| Agent-only spreadsheet | Draft research/human assistance | Initially simple, no authoritative ERP transaction semantics | Not budget/cumulative enforcement/formal PO/fulfillment | Apparent savings and recovery/audit costs unmeasured |

Verify actual configuration, organization, budget, communication and changes—not just API availability. Never modify ERP databases directly to skip application validation.

## ⑤ 🧪 Concurrent-headroom illustration and seven cards

Synthetic: enforced quantity maximum1000, linked releases800, two PRs150 each with no PO yet.

```text
Initial headroom=1000-800=200
Neither PR is a native agreement reservation
If PO1 releases150, headroom becomes50; PO2's150 is not guaranteed
Do not solve by splitting/unlinking/disabling controls
Arithmetic is not an ERP concurrency or real-order test
```

```text
TCO = ERP/license + sourcing/agreement/budget adapters + native automation/events
    + price/version/unlinking/expiry recovery + procurement/supplier support
Denominator = authorized correctly linked releases at the intended procurement stage
Savings/pricing gains/duplicate rate/p95/actual fees: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/procurement-calloff/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/procurement-calloff/index.en.html) cover PR non-reservation, fixed-price unlinking and submit-not-approve. Readiness, not a benchmark.

**Daily watch**: This shift verified current Dynamics PR-max clarification and Oracle26D limits/grouping/automation. Do not treat old Oracle EBS docs as Fusion26D or SAP training warnings as universal hard controls.[S1][S3][S4][S6] No verified same-day launch or measured benefit.

## ⑥ 🛠️ Launch checklist

- [ ] Pin actual ERP/version/agreement semantics.
- [ ] Authorize agreement/organization/site/product/category scope.
- [ ] Check Effective/validity/applicable receipt date in source.
- [ ] Verify prices/units/currency/tax/cumulative breaks.
- [ ] Separate target/Max/Amount Limit/independent budget.
- [ ] PRs are not reservations; native server controls cumulative releases.
- [ ] Bind agreements at PO creation; budget all linked/unlinked lines.
- [ ] Surface fixed-price linkage loss; no silent control removal.
- [ ] Separate confirmation history/effectiveness/enterprise policy.
- [ ] Read generate/submit/approve/send/accept separately.
- [ ] Test grouping/automation/minimum-release configuration.
- [ ] Recover unique business keys; no duplicate POs/evasive splitting.
- [ ] Do not trigger receipt/invoice/payment from agreement headroom.
- [ ] Authorize real supplier/PO/payment trials separately; none executed.

**Official sources, accessed December22 BJT**

- [S1 Dynamics agreements](https://learn.microsoft.com/dynamics365/supply-chain/procurement/purchase-agreements)
- [S2 Applying agreements](https://learn.microsoft.com/dynamics365/supply-chain/procurement/tasks/create-purchase-release-order-purchase-agreement)
- [S3 SAP contracts/PR/PO](https://learning.sap.com/courses/detailing-sourcing-and-contract-management/creating-and-using-purchase-contracts_cfd7a50d-679d-4108-940f-7bad63aaaf91)
- [S4 Oracle26D limits](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/considerations-for-creating-supplier-agreements.html); [validation](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/purchasing-document-validation-checks.html)
- [S5 Oracle26D breaks](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/blanket-purchase-agreement-lines.html)
- [S6 Oracle26D automation/grouping](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/supplier-agreement-order-automation-controls.html)

The official H5 icon identifies the actual reference product, Dynamics365 Supply Chain Management, without endorsement. AI-assisted research; no actual procurement.
