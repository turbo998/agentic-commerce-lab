# Professional-services procurement agents: time, deliverable acceptance and vendor invoices

**Language**: English | [中文](b2b-services-sow-milestone-invoice-selection-faq.md)  
**Shift**: December21,2026 · Round18  
[H5](../reports/2026-12-21-commerce-selection/service-procurement/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/service-procurement/index.en.html)

## ① 📌 Conclusions

**For CRM implementation/customer-service outsourcing, logged time, supplier-complete and Ready for Payment are not one acceptance.** Choose authorities for SOW, project cost, service receipt, approvals, invoices and funds.

| Core need | Preferred path | Gate |
|---|---|---|
| Project subcontract/resources/cost actuals | Project Operations + applicable Finance | Deployment/type limitations; actual cost is not paid |
| External services SOW/deliverables/workers | SAP Fieldglass Services | Supplier complete→buyer approval→configured invoicing→AP |
| Existing Oracle progress-payment POs | Fusion26D Work Confirmations | Applicable complex-work/schedules; approval→receipt/invoice |

These can compose, not replace each other as equivalent SOW APIs. No real time/acceptance/invoice/payment. Outcomes `not_measured`.

## ② 🎯 Q&A

### Q1: Does a Fixed Price/Milestone concept imply support in every Dynamics deployment?

No. The overview lists Fixed Price/Time and Material but explicitly excludes Fixed Price for resource/non-stocked scenarios and currently excludes work-based subcontract lines.[S1] Validate the target deployment rather than infer universal support.

Approved subcontract time records project cost actuals at purchase prices. Vendor invoices can match actuals, then reach Ready for Payment and transfer to accounting/AP.[S1] Neither proves bank payment or an end client's contractual acceptance.

Project Operations can also aggregate vendor invoice costs from an external subcontract process without referencing its own subcontract.[S2] Integration still needs actual mappings/deployment acceptance; no out-of-box connector was implemented here.

### Q2: May supplier completion or80% reported progress trigger payment directly?

No. Fieldglass buyer review/approval follows supplier completion. Configured auto-invoicing uses fully approved Characteristics/time/expenses, then invoices export to AP.[S3][S4]

Fieldglass Mark as Paid can come from UI/upload/AP integration. Retain origin and corresponding AP funds facts; a manual record is not a new payment instruction or independent bank receipt.[S4]

Oracle26D applies to configured complex-work progress-payment POs: approved work confirmations generate receipts for matching; Pay on Receipt supplier sites can trigger self-billed invoices.[S5] Reported progress, approval, receipt, invoicing and funds remain separate. Do not assume every services PO supports it.

### Q3: Should async missing lines be confirmed now and repaired later?

No. Microsoft's December14 feature for Integrated with ERP requires Finance10.0.51+/Project Operations4.175.X.X+. Enabled scheduled processing runs every five minutes and waits for required actuals/all lines and matching before confirmation.[S6]

**Five minutes is a schedule, not p95/SLA or payment timing.** Missing data stays pending; do not create duplicate invoices as recovery.

Existing vendor-invoice docs separately describe PM verification and Finance/AP origins for Dataverse subcontract flows.[S2] Validate deployment/parameters/approval/feature combinations. The async reliability feature is not permission to remove every PM/deliverable acceptance or create vendor invoices directly in Dataverse.

## ③ 🧭 Architecture

Choose professional-service acceptance authorities, not universal goods receipts.

```mermaid
flowchart TD
    A["CRM implementation/services buying"] --> B{"Business authority"}
    B -->|Project resources/costs| D["Project Operations/Finance"]
    B -->|External SOW/workforce| F["Fieldglass Services"]
    B -->|Oracle progress POs| O["Applicable Work Confirmation"]
    D --> G["Scope/version/time-deliverables/authorized acceptance"]
    F --> G
    O --> G
    G --> I["Complete invoice/matching/AP"]
    I --> P["Original funds/reconciliation"]
```

Time approval, deliverable acceptance and financial matching have distinct owners.

```mermaid
flowchart LR
    C["Approved SOW/subcontract/PO/budget"] --> E["Time/deliverable/progress evidence"]
    E --> A["Authorized PM/buyer acceptance"]
    A --> R["Project actuals/service receipt"]
    R --> V["Vendor invoice/complete lines-actuals/matching"]
    V --> AP["Finance/AP/payment approval"]
    AP --> P["Original funds result"]
    P --> S["Supplier/project-cost/audit reconciliation"]
    Agent["Agent prepares/explains"] --> E
    Agent --> V
```

Incomplete async data is not confirmed or paid.

```mermaid
sequenceDiagram
    participant Supplier
    participant Buyer
    participant ERP
    participant Sync as Sync/matching control
    participant AP
    Supplier->>Buyer: Time/deliverable/progress evidence
    Buyer->>ERP: Authorized work-item approval
    ERP-->>Sync: Async invoice/lines/actuals
    Sync->>Sync: Completeness and actual matching
    alt Missing data/discrepancy
        Sync-->>Buyer: Explicit wait/review, not duplicate invoice
    else Applicable conditions met
        Sync->>ERP: Original confirmation/Ready for Payment
        ERP->>AP: Approved payable workflow
        AP-->>ERP: Actual funds state
        ERP-->>Supplier: Truthful status, not model inference
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Risk/operations | TCO |
|---|---|---|---|---|
| Project Operations/Finance | Resources/subcontracts/project costs | Actuals/AP/dual-write/verification | Deployment/Fixed Price/work-based limits; cost not funds | Apps/integration/sync/PM-finance recovery |
| Fieldglass Services | SOW/external services/workforce | Characteristics/workers/time/expenses/AP | Complete not approved; configurable invoices/paid origins | Platform/connectors/supplier onboarding/acceptance/AP |
| Oracle26D Work Confirmations | Existing progress procurement | Schedules/approvals/receipts/self-billing | Specific POs/features, not generic progress-as-cash | Procurement/AP/implementation/reconciliation |
| Composed systems | Existing responsibility split | Objects/versions/roles/events/payment-ID mapping | Not turnkey; no duplicate invoice/payment per work item | Multiple licenses/integration/completeness/recovery |

Actual contract prices unknown; no universal fee/speed ranking. Internal time approval does not automatically replace separately contracted customer acceptance.

## ⑤ 🧪 Acceptance evidence, cost and seven cards

```text
Plan:unsupported fixed-price deployment/supplier-complete-unapproved/duplicate work
     /missing async lines/wrong project/currency/paid origins/duplicate AP export
TCO = SOW/project/procurement/AP + supplier/identity + mappings/completeness
    + PM/buyer acceptance + financial matching/funds recovery + support
Acceptance/discrepancy/p95/payment time/savings:not_measured
```

Synthetic100 approved hours×50 purchase units=5000 cost units illustrates cost arithmetic only, not client acceptance, invoice payment or profit.

[H5](../reports/2026-12-21-commerce-selection/service-procurement/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/service-procurement/index.en.html) cover unsupported deployment, supplier-complete-unapproved and missing async data. No latency bars.

**Daily watch**: Scheduled auto-matching documentation updated December14 specifies versions, async mode and five-minute completeness checks.[S6] Relevant reliability capability—not a same-day launch, installed feature or measured faster payment.

## ⑥ 🛠️ Launch checklist

- [ ] Assign SOW/subcontract/PO/cost/acceptance/payment authorities.
- [ ] Verify actual Fixed Price/work-based/quantity-based deployment support.
- [ ] Bind time/deliverable/progress to real work-item versions.
- [ ] Separate supplier reporting/buyer approval; models do not accept work.
- [ ] Match project/subcontract/role/rate/unit/currency.
- [ ] Cost actuals are not paid invoices.
- [ ] Respect buyer auto-invoice/AP export configuration.
- [ ] Verify Oracle progress-feature/Pay on Receipt prerequisites.
- [ ] Preserve paid-marker origin/AP references; no duplicate payment.
- [ ] Validate async completeness/idempotent business keys.
- [ ] Test scheduled-version/parameter/PM-verification combinations.
- [ ] Pending data is not success or a duplicate-invoice trigger.
- [ ] Reconcile cost reversal/re-recording/AP/funds separately.
- [ ] Authorize actual time/acceptance/invoice/payment trials separately.

**Official sources, accessed December22 BJT**

- [S1 Subcontract/deployment limits](https://learn.microsoft.com/dynamics365/project-operations/pro/subcontracting/managing-subcontracts-overview)
- [S2 Vendor invoices/verification/costs](https://learn.microsoft.com/dynamics365/project-operations/procurement/vendor-invoicing-concept-and-creation)
- [S3 Fieldglass workflow](https://learning.sap.com/courses/procuring-services-using-sap-fieldglass/exploring-the-services-workflow_e82f0dd0-6342-4555-937f-70b2146f92c1)
- [S4 Fieldglass invoices/AP/paid markers](https://learning.sap.com/courses/procuring-services-using-sap-fieldglass/managing-services-invoices_f910678a-57cc-4b81-809c-1625d23984ba)
- [S5 Oracle26D work confirmation](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/how-you-create-work-confirmations-for-purchase-orders-with-progress-payments-schedule.html)
- [S6 Async scheduled matching](https://learn.microsoft.com/dynamics365/project-operations/pro/subcontracting/automatically-match-confirm-subcontract-vendor-invoices-schedule-async-dual-write-mode)

AI-assisted research, no actual worker/vendor data or financial actions.
