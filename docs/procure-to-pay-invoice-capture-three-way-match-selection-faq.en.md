# Procure-to-pay agents: invoice extraction, three-way matching and approval

**Language**: English | [中文](procure-to-pay-invoice-capture-three-way-match-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round22  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/invoice-match/index.en.html)  
**Evidence**: Official processes + synthetic office procurement; accuracy/payment/savings/TCO `not_measured`.

## ① 📌 Conclusions

**Extraction is not matching, and matching is not payment authorization.** Three-way uses PO/receipt/invoice; services/prepayments/two-way rules differ.

- Dynamics Capture/Finance separates AI Builder extraction, matching/workflow/posting/payment proposal.[S1][S2]
- Ariba reconciles PO/contract/receipt discrepancies; regional short-pay restrictions matter.[S3]
- Odoo19 Exception is advisory, not a hard block, and can be changed.[S4]
- Document Intelligence extracts fields/lines, not ERP approval or payment.[S5]

**Capability watch**: Finance distinguishes imported-tax override availability in10.0.45/46 versus10.0.47+, still requiring configuration. Old TechTalk roadmaps are not tonight's releases.[S1][S2]

## ② 🎯 Q&A

### Q1: Can high OCR confidence authorize payment?

No. Verify legal entity/vendor/currency/original invoice/PO/receipt/tax. Invoice bank details do not automatically overwrite trusted vendor masters.

Synthetic office procurement: PO10/receipt8/invoice10 under preregistered three-way and zero quantity tolerance produces a2-unit exception, not invented receipt. Legitimate service/prepayment exceptions need approval.

### Q2: Does matching inherently block wrong payments?

No. Dynamics Waiting/Failed/Complete/Not applicable differ. Disabling receipt-status checking can submit Failed invoices to workflow; submission is not approval.[S1] Discrepancy posting depends on required approval/configuration.[S6]

Odoo edited draft bills become Exception without blocking/error; Should Be Paid can be changed manually.[S4] Payment gates validate policy/access/approval without forbidding legitimate automation.

### Q3: Is paying only8 received units always appropriate?

No. SAP notes some jurisdictions require full rejection/payment; short pay can violate rules.[S3]

Choose correction/wait/approved exception/lawful partial handling. Posting simulation does not update accounts; payment proposals do not prove bank transfers.[S1][S2] Preserve original invoices/decisions and money readback.

## ③ 🧭 Architecture

Choose by ERP/control needs.

```mermaid
flowchart TD
    A["Procurement invoice automation"] --> B{"Finance ecosystem"}
    B -->|Dynamics| C["Capture/Finance"]
    B -->|SAP| D["Ariba reconciliation/approval"]
    B -->|Odoo| E["Advisory match/payment gates"]
    B -->|Multiple ERPs| F["Extraction/deterministic matching"]
    C --> G["Match/exception approval/funds authority"]
    D --> G
    E --> G
    F --> G
```

Extraction, business authority and money differ.

```mermaid
flowchart LR
    I["Supplier invoice"] --> O["AI extraction/correction"]
    O --> M["Vendor/entity/currency masters"]
    P["PO/contract"] --> R["Deterministic matching"]
    G["Receipt/acceptance"] --> R
    M --> R
    R --> E["Lawful exception proposal"]
    E --> H["Finance/procurement approval"]
    H --> B["Posting/payment gates"]
    B --> F["Bank/PSP funds readback"]
```

Matching failures and approved exceptions remain explicit.

```mermaid
sequenceDiagram
    participant Capture
    participant ERP
    participant Review
    participant Pay
    Capture->>ERP: Fields/source/confidence
    ERP->>ERP: Masters/PO/receipt/policy checks
    alt Difference or unknown
        ERP->>Review: Evidence/lawful options
        Review-->>ERP: Wait/correct/approved exception
    else Match
        ERP->>Review: Configured workflow/rule approval
    end
    ERP->>Pay: Original invoice/approved scope
    Pay->>Pay: Access/idempotency/funds checks
    Pay-->>ERP: Actual payment/failure, not proposal as receipt
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Dynamics | Enterprise AP | Power Platform/masters/config/workflow | Capture/process/pay; automation not every journal | Licenses/extraction/ERP/review |
| Ariba | Procurement/supplier collaboration | PO/contract/receipt/exceptions | Decisions/regional short-pay restrictions | SAP/integration/operations |
| Odoo19 | Mid-market | Bill policy/journal/roles | Advisory editable Exception | Version/hosting/payment |
| Document Intelligence | Custom extraction | Models/files/validation/ERP | Extraction not approval; version/schema | Pages/hosting/operations |
| Custom/multi-ERP | Heterogeneous policies | Highest; matching/exceptions/gates | Frameworks do not grant finance access | Models/tools/events/storage/review |

All actual costs unmeasured. Detailed Finance automation excludes Invoice journal/register journal; do not equate every capture framework.[S1]

## ⑤ 🧪 Synthetic exception/cost

Office goods10×$100=$1000, receipt8: under declared zero quantity tolerance,2/$200 lacks acceptance. Not measured savings/fraud or mandatory short pay.

```text
Difference = billed - matched accepted quantity, same unit/line/policy
TCO = extraction/license + ERP/integration + review + recovery/payment
Cost per valid approval needs actual approval denominator
Extraction confidence != match != approval != cash
```

[Cards](../reports/2026-12-20-commerce-selection/invoice-match/index.en.html) seal assumptions only. SAP direct body was a skeleton; official index evidence needs implementation/legal verification.[S3]

## ⑥ 🛠️ Checklist

- [ ] Auditable original invoice/identity/extraction errors.
- [ ] Verified vendor/entity/currency/payee masters.
- [ ] Distinct three/two-way/service/prepayment rules.
- [ ] Matching PO/receipt lines/units/versions.
- [ ] Explicit tolerances/workflow/posting overrides.
- [ ] Exception/Complete badges not payment approval.
- [ ] Authorized edits/exception decisions.
- [ ] Lawful contractual partial payment.
- [ ] Version/configured imported-tax override.
- [ ] Simulation/proposal/posting/payment distinct.
- [ ] Duplicate invoice/funds idempotency/readback.
- [ ] No fabricated accuracy/savings/latency ranking.

**Official sources, retrieved December21,2026 BJT**

- [S1 Automation](https://learn.microsoft.com/dynamics365/finance/accounts-payable/auto-vendr-invc-process).
- [S2 Capture TechTalk](https://learn.microsoft.com/dynamics365/guidance/techtalks/finance-invoice-capture-ga-features-functionality), historical GA, not tonight's release.
- [S3 Ariba](https://help.sap.com/docs/ARIBA_PROCUREMENT/3d7b732e8f5a46f58bc6abe3d5f4dbce) and [exceptions](https://help.sap.com/docs/buying-invoicing/reconciling-invoices/invoice-exception-handling-actions?locale=ja-jp), official indexed evidence.
- [S4 Odoo](https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/purchase/manage_deals/control_bills.html).
- [S5 Extraction](https://learn.microsoft.com/azure/ai-services/document-intelligence/prebuilt/invoice?view=doc-intel-4.0.0).
- [S6 Matching](https://learn.microsoft.com/dynamics365/finance/accounts-payable/three-way-matching-policies), general rules only, no industrial example.

**Medium evidence confidence**, no deployed/legal/license acceptance. AI-assisted architecture; verify [Azure costs](https://azure.microsoft.com/pricing/calculator/) and ERP contracts.
