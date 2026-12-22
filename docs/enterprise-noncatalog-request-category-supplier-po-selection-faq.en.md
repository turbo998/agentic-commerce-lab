# Non-catalog procurement agents: does a complete, approved request authorize a new supplier order?

**Language**: English | [中文](enterprise-noncatalog-request-category-supplier-po-selection-faq.md)

**Shift**: 2026-12-22 · Round 2 · [Seven cards](../reports/2026-12-22-commerce-selection/noncatalog-buying/index.en.html)

## ① 📌 Executive selection summary

**Free text describes demand; category/vendor policy authorizes the buying path; the procurement system determines actual PO creation.** Completing an office-supply, software-service or training request does not authorize an agent to onboard suppliers, override contractual prices or spend on a corporate card.

| Existing system | Prefer | Retain |
|---|---|---|
| Dynamics 365 Supply Chain Management | Category-based non-catalog requests and purchasing policies | Requester organization policy, RFQ, approval, tolerance and manual/batch PO generation |
| SAP Ariba Guided Buying | Configured non-catalog forms; separately qualify the ad hoc vendor path | The reviewed ad hoc path is goods-only, not services |
| Coupa | Controlled drafts/approval submission through Requisitions API | Free description differs from catalog item semantics; submission is not approval or ordering |

**Evidence levels:** both D365 official articles were read in full. SAP/Coupa findings use official indexed excerpts: SAP fetching returned an application shell; current Coupa fetching returned unsupported-browser and the legacy URL returned 403. Claims are limited to those excerpts. Verify full tenant/API contracts before launch; this is not end-to-end product testing.

## ② 🎯 Business and architect Q&A

### Q1: Why can D365 say Approved without a PO? Should the agent create another?

A requisition is internal buying authority; a PO is an external vendor document. D365 accepts non-catalog demand through a procurement category and product details. Approval can route by document or line; a reviewed line cannot establish whole-document completion.[S1]

`Approved` does not mean PO creation was accidentally skipped. Policies can hold non-catalog lines, categories, vendors or prepayment requests for manual handling. Consolidation and batch processing affect timing. **Always allow demand consolidation** combined with automatic PO creation holds requests for manual processing. Explain the original request's state; do not generate a second order to “unstick” it.[S2]

Separate requester from preparer. Buying for an employee in another entity uses that requester's organization policy. Without a category-access rule, the documentation says users may add all procurement categories: absence is **not default deny**. Configure authorized categories and inheritance explicitly rather than relying on prompt instructions.[S2]

Microsoft also warns that budget control plus automatic PO generation needs the documented automatic-creation batch setting to avoid release-time budget checks repeatedly retriggering processing. This is a configuration review point, not an experiment to run against production.

### Q2: Does SAP ad hoc vendor mean “find any supplier and pay by card”?

No. Official excerpts describe available ad hoc suppliers in the Buying solution and required Guided Buying/Buying configuration and applicable VCard Manager roles. A webpage contact is not automatically an enterprise-approved supplier.[S3][S4]

The excerpts explicitly limit this ad hoc non-catalog route to **goods, not services**. All lines in a multi-line request must use ad hoc vendors. Approvers can change the supplier/contact before approval. Ordinary Guided Buying supplier-selection policies do not apply to this path, so catalog supplier-eligibility assumptions cannot be inherited.[S3][S4]

Identify company, category, path and payment arrangement before submission. Supplier/contact changes require native records and company change policy, not an old screenshot or chat approval. Missing feature enablement means an authorized alternative/manual path, not browser-based corporate-card spending.

### Q3: Is posting description, price and supplier to Coupa simpler than catalog buying?

Less code does not remove master-data responsibility. Official API excerpts distinguish free-form description from existing catalog item. If item and description are both supplied, the item description wins. Explicit `unit-price` overrides available default item pricing: a model must not casually populate an estimated price.[S5]

`submit_for_approval` creates a request and **attempts approval/buyer-action submission**, not approval and ordering. Currency, requested-by users and suppliers must meet active-system requirements. Read actual responses, errors and subsequent native states.[S5]

The agent clarifies specifications, quantities, units, budget proposals and evidence. A business service verifies authoritative master data, price basis and accounting before draft/submission. Reconcile unknown submission outcomes using original correlation before another POST.

## ③ 🧭 Visual architecture

**Decision tree: non-catalog demand retains native governance.**

```mermaid
flowchart TD
    A["Employee non-catalog demand"] --> B["Requester/company/category/purpose"]
    B --> C{"Existing system?"}
    C -->|D365| D["Category + purchasing policies"]
    C -->|SAP Ariba| E{"Eligible ad hoc goods path enabled?"}
    E -->|Yes| F["Specific vendor/card/approval configuration"]
    E -->|No or services| G["Other authorized buying/manual route"]
    C -->|Coupa| H["Controlled description/item; no arbitrary price override"]
    D --> I["Native approval and buyer processing"]
    F --> I
    G --> I
    H --> I
    I --> J["Original PO and dispatch readback; payment separately authorized"]
```

**Architecture: conversation is an experience layer above procurement authority.**

```mermaid
flowchart LR
    Employee["Employee/delegated identity"] --> Agent["Clarify specification/quantity/unit/purpose"]
    Agent --> Draft["Structured proposal, not payment instruction"]
    Policy["Organization/category/vendor/budget/price authority"] --> Gate["Deterministic checks and routing"]
    Draft --> Gate
    Gate --> D["D365 category requisition"]
    Gate --> S["Authorized SAP non-catalog path"]
    Gate --> C["Coupa requisition"]
    D --> Native["Native approval/buyer/RFQ"]
    S --> Native
    C --> Native
    Native --> PO["Original PO creation/release/dispatch"]
    PO --> Pay["Authorized payment/receipt/invoice workflow"]
    PO --> Audit["Requester/preparer/version/line/PO correlation"]
```

**Sequence: approved-but-manual is not a reason to duplicate an order.**

```mermaid
sequenceDiagram
    participant User as Employee
    participant Agent
    participant Gate as Policy service
    participant ERP as Procurement system
    participant Buyer as Buyer/approver
    User->>Agent: Non-catalog demand and budget proposal
    Agent->>Gate: Requester/company/category/vendor/price evidence
    Gate->>ERP: Verify original master data and policy
    ERP-->>Gate: Eligible route and missing fields
    Gate->>ERP: Controlled draft/authorized submission
    ERP->>Buyer: Native review or buyer action
    Buyer-->>ERP: Approval/RFQ/manual release
    Agent->>ERP: Query original lines and linked PO
    alt Approved but awaiting manual/consolidation/budget processing
        ERP-->>Agent: Actual pending reason, not ordered
    else Original PO generated
        ERP-->>Agent: Original PO identity and confirmed state
        Agent-->>User: Distinguish generated, dispatched and fulfilled
    end
```

## ④ 📊 Platform selection matrix

| Route | Fit/ecosystem | Integration effort | Risk boundary | Fees/API costs |
|---|---|---|---|---|
| D365 category requisition | Existing SCM, organizational buying and budgets | Category/organization/workflow/RFQ/price/PO policies | Delegation retains requester policy; approved differs from PO generation; explicitly configure default category access | Licensing, integration, batch and buyer operations; no verified list price, `not_measured` |
| SAP ordinary non-catalog | Existing Ariba and structured request forms | Forms/master data/approval/native workflow | Do not generalize ad hoc limitations to all non-catalog features | Tenant/contract unverified, `not_measured` |
| SAP ad hoc goods | Configured infrequent goods purchases and applicable virtual-card flow | Specific parameters/roles/imported vendors/contacts | Goods-only; ordinary supplier-selection policy exception; not arbitrary unreviewed onboarding | Commercial/issuer costs unverified; virtual card does not mean free |
| Coupa Requisitions API | Existing Coupa requiring structured intake | Active master data/pricing/distributions/native state readback | Explicit unit-price can override defaults; submit is not approved/ordered | Platform/integration/exception TCO unmeasured |

Retain an existing ERP's business authority when it already meets requirements. A natural-language front end alone rarely justifies procurement-platform migration. Cross-platform orchestration should unify experience and evidence, not invent a parallel approval ledger.

## ⑤ 🧪 Efficiency, cost and seven-card report

```text
Planned cases: cross-entity delegation / missing category-access rule / ambiguous units
 / service routed into goods-only / estimated price overriding contract price
 / one line reviewed / approved but manual / budget batch / submission timeout
Valid automation = compliant POs needing no human correction / eligible accepted requests
Actual duplicate-PO reduction requires a real baseline, not API success counts
TCO = platform licenses + master data/policies + agent/API
    + buyer exception work + audit/reconciliation + operations
actual_cost = null; approval_to_po_latency = null; duplicate_po_rate = null
measurement_status = not_measured
```

Keep `official_list_price`, negotiated pricing and synthetic budgets separate. Comparable verified price lists were not established; no invented per-order costs or savings. The [deck](../reports/2026-12-22-commerce-selection/noncatalog-buying/index.en.html) describes planned acceptance/readiness, not an executed ERP/API benchmark.

**Capability tracking:** native policy and API boundaries were investigated; document updates, crawl dates and application shells are not feature-launch evidence.

## ⑥ 🛠️ Launch and architecture checklist

- [ ] Verify requester, preparer, legal entity and operating unit separately.
- [ ] Configure category access, inheritance and defaults explicitly.
- [ ] Use authoritative units, quantities, purpose, budget and distributions.
- [ ] Supplier candidates do not automatically become approved master data.
- [ ] Distinguish estimates from catalog/contract price; authorize overrides.
- [ ] Recheck SAP ad hoc goods-only and multi-line restrictions in the tenant.
- [ ] Cover the ad hoc exception to ordinary supplier-selection policies.
- [ ] Display native review, buyer-action and RFQ states separately.
- [ ] Separate D365 approved, manual release, batch and consolidation.
- [ ] Review the documented budget-control/automatic-generation batch requirement.
- [ ] Reconcile unknown submission outcomes before repeating POSTs.
- [ ] Record PO generation, vendor dispatch, vendor acceptance and payment separately.
- [ ] Supplier/contact changes follow native approval and company change policy.
- [ ] Verify full SAP/Coupa documents, versions, enablement and response contracts.
- [ ] Obtain separate approval for production APIs, corporate cards and real orders.

**Official sources, accessed 2026-12-22 BJT**

- [S1 D365 requisitions, full text read](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-requisitions-overview)
- [S2 D365 purchasing policies, full text read](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-policies)
- [S3 SAP ad hoc non-catalog request, official indexed excerpt](https://help.sap.com/docs/buying-invoicing/guided-buying-finding-items-and-making-purchases/requesting-non-catalog-item-using-ad-hoc-vendor)
- [S4 SAP ad hoc configuration, official indexed excerpt](https://help.sap.com/docs/buying-invoicing/guided-buying-administration/configuring-support-for-ad-hoc-vendors-on-non-catalog-requests)
- [S5 Coupa Requisitions API, official indexed excerpt](https://docs.coupa.com/en/developer-documentation/the-coupa-core-api/resources/transactional-resources/requisitions-api-requisitions)

Original synthetic architecture; no actual supplier, employee, order or payment data. Not vendor certification, legal advice or a procurement-compliance guarantee.
