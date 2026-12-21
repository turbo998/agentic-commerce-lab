# Enterprise PunchOut agents: returned carts, requisitions and PO authority

**Language**: English | [中文](enterprise-punchout-cart-requisition-po-selection-faq.md)  
**Shift**: December21,2026 · Round1, separate from the previous30 rounds.  
[Interactive workbench](../reports/2026-12-21-commerce-selection/punchout/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/punchout/index.en.html)

## ① 📌 Selection conclusions

**Supplier checkout can mean returning a requisition cart, not placing an order.** Agents help sourcing/preparation; procurement systems issue approved POs.

| Ecosystem | Starting point | Boundary |
|---|---|---|
| Dynamics SCM | External catalogs/requisitions/PO delivery | Expiry/entity/category/confirmation/batches |
| Coupa | Supplier PunchOut/requisition/PO | Cart, approval and PO separate |
| SAP | Validated Ariba–Commerce integration | Cart is not approval; versions/partners verified |
| Custom/multi-ERP | Controlled catalogs/native procurement | Framework access grants no approval |

Business architecture, not cXML byte analysis; no actual purchases/model benchmark. KPIs `not_measured`.

## ② 🎯 Q&A

### Q1: Why is supplier checkout not order success?

Dynamics explicitly uses catalogs for quotes, not external orders. Cart lines enter requisitions and workflow.[S1][S2] Coupa similarly returns cart, approves requisition, then sends a PO.[S3]

Distinguish returned/submitted/approved/PO confirmed-sent/supplier accepted/fulfilled/invoiced/paid. Product-specific states cannot be replaced with model “done.”

### Q2: Can fresh PunchOut prices skip post-approval checks?

No. Current catalog data is not perpetual validity. Dynamics expiration/requester/entity/receiving-unit policies matter.[S1][S2]

Revalidate supplier/SKU/units/quantity/currency/tax/shipping/address/expiry within approval. Material changes follow reapproval policy, not autonomous supplier/payment-term substitution. Catalog access is not budget/payment authority.

### Q3: Does Acknowledged mean shipment or local cancellation guarantee supplier cancellation?

No universal guarantee. Dynamics acknowledgement can use configured response text; Test generates without sending.[S5]

Updates/deletes depend on configuration/supplier support, sometimes manual contact. Keep PO versions/delivery references/supplier IDs. Unknown results require readback/human resolution, not new-ID duplicate orders or assumed refunds.

## ③ 🧭 Architecture

Choose procurement authority, not browser execution.

```mermaid
flowchart TD
    A["Enterprise sourcing"] --> B{"Procurement authority"}
    B -->|Dynamics| C["Catalog/requisition"]
    B -->|Coupa| D["Cart/workflow"]
    B -->|SAP| E["Validated Ariba/Commerce"]
    C --> F["Approved requisition/formal PO"]
    D --> F
    E --> F
    F --> G["Supplier/funds/fulfillment"]
```

Policy/approval control plane and bounded transaction data plane.

```mermaid
flowchart LR
    U["User/agent candidates"] --> P["Identity/entity/category"]
    P --> C["Supplier quote"]
    C --> R["Returned cart/requisition"]
    R --> A["Budget/purchase approval"]
    A --> O["Confirmed PO/outbox"]
    O --> S["Supplier order"]
    S --> L["Fulfillment/invoice/payment"]
```

Out-of-scope changes do not issue POs.

```mermaid
sequenceDiagram
    participant Agent
    participant Supplier
    participant Procure
    participant Reviewer
    Agent->>Supplier: Authorized catalog selection
    Supplier-->>Procure: Cart/quote, not PO
    Procure->>Reviewer: Requisition/complete terms
    Reviewer-->>Procure: Actual decision
    Procure->>Procure: Scope/version/expiry/budget
    alt Changed/unknown
        Procure-->>Agent: Correct/reapprove, no new PO
    else Valid
        Procure->>Supplier: Bounded idempotent PO
        Supplier-->>Procure: Delivery versus supplier acceptance
    end
```

## ④ 📊 Platform matrix

| Path | Fit/coverage | Integration | Controls/operations | TCO |
|---|---|---|---|---|
| Dynamics | Existing SCM entities/categories | Supplier/units/currency/catalog/workflow | Cart not PO; test/live/batch/expiry | License/integration/operations/review |
| Coupa | Existing procurement network | Supplier onboarding/PO contracts | Requisition then approval/PO; eligibility checked | Contract/integration/support |
| SAP | Existing SAP/Commerce | Product/version/partner validation | Cart not approval; no universal certification | SAP/adapters/governance |
| Custom/native APIs | Multiple catalogs/ERPs | Higher; identity/state/outbox/ledger | No invented approvals; budget/payments separate | Models/tools/hosting/DB/review |
| Manual assistance | Unclear APIs/terms | Less code/more review | Drafts not actual orders | Review/delay/errors |

All actual prices/costs unmeasured. Coupa direct fetch hit browser compatibility; SAP returned a skeleton. Official indexed workflow evidence is not end-to-end testing.

## ⑤ 🧪 Acceptance/cost/cards

**Synthetic**10 office items×100=1000, cart returned but requisition unapproved: show pending approval, no PO/payment. Amount is synthetic, not list pricing.

```text
Plan: unapproved/expired/changed entity/duplicate/unknown delivery/cancel unsupported
TCO = licenses + integration/operations + approvals/exceptions + evidenced recovery
Valid-PO denominator is not catalog checkout count
Conversion/savings/p95/payments: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/punchout/workbench.html) switches three declared scenarios; [cards](../reports/2026-12-21-commerce-selection/punchout/index.en.html) are architecture, not model benchmarks.

**Daily capability watch, December21**: No same-day launch/popularity evidence established. Public Coupa2026 release-note index updated December9; most product notes require login. Do not invent a new PunchOut release.[S6]

## ⑥ 🛠️ Checklist

- [ ] Cart/requisition/PO/supplier/payment separate.
- [ ] Trusted requester/entity/category/supplier mapping.
- [ ] No catalog-to-real-order approval bypass.
- [ ] Expiry/units/currency/fees/addresses.
- [ ] Versioned purchase-scope approval.
- [ ] Budget/purchase/payment authority separate.
- [ ] Test not delivery; acknowledgement not fulfillment.
- [ ] Idempotent originals/unknown readback.
- [ ] Contracted changes/cancel/human closure.
- [ ] Callable tools not production certification.
- [ ] Auditable denominators; unknown not zero.
- [ ] No credentials in models/logs/packages.

**Official sources, accessed December21,2026 BJT**

- [S1 Setup](https://learn.microsoft.com/dynamics365/supply-chain/procurement/set-up-external-catalog-for-punchout)
- [S2 Use](https://learn.microsoft.com/dynamics365/supply-chain/procurement/use-external-catalogs-for-punchout)
- [S3 Coupa](https://docs.coupa.com/en/supplier-documentation/coupa-for-suppliers/supplier-integration-resources/cxml-examples/purchase-orders-and-punchouts/punchout-ordering), indexed/direct compatibility gate.
- [S4 SAP](https://help.sap.com/docs/SAP_COMMERCE_COMPOSABLE_STOREFRONT/d1ca9a1517f847a5b57b4e08400807c1/5313a1c045424e5497a98067b38059f2.html), indexed/direct skeleton.
- [S5 Enhancements](https://learn.microsoft.com/dynamics365/supply-chain/procurement/purchasing-cxml-enhancements)
- [S6 Release notes](https://docs.coupa.com/en-us/supplier-documentation/coupa-for-suppliers/announcements-and-general-information/coupa-supplier-portal-release-notes), indexed/not same-day launch.

AI-assisted architecture, not legal/procurement/license acceptance.
