# Retail reverse-logistics receipt versus customer credit: which evidence closes which obligation?

[中文](retail-return-receipt-disposition-credit-refund-evidence-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/return-receipt-ledgers/index.en.html)

## ① Summary: a received parcel, restocked item, credit note and refund are different events

**Use separate logistics, inventory, customer-credit and payment evidence.** D365 Sales returns distinguishes return authorization, arrival/inspection, disposition, physical posting and invoicing. Shopify `returnProcess` confirms quantities/dispositions and can optionally issue a refund; `returnClose` changes the return status, not proof of money received. Its `Refund` reference explicitly warns that the object alone does not guarantee returned money: associated transaction statuses matter. [S1–S6]

**Synthetic case:** an apparel retailer receives only part of an authorized return. Inspection finds some resalable items and one damaged item. An agent must explain what arrived, what inventory was posted, what credit was approved and what payment is still unresolved, without closing every obligation from a carrier scan.

This is a **cross-ledger receipt and disposition** study, not a return-fraud score, refund-destination comparison or industrial maintenance workflow. No parcel, warehouse, customer, refund or replacement order was operated. `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics are explicit `null`, not a model benchmark.

Official primary bodies accessed **2026-12-23 BJT**. Shopify API references are pinned to **2026-10**; the current exchanges guide includes examples using `@idempotent` for `returnCreate`/`returnProcess` explicitly qualified **2027-01**. Do not infer this native directive works in 2026-10 or that future documentation establishes a stable release. D365 features depend on licensed product, inventory model, warehouse setup and finance policy.

## ② Q1 / Q2 / Q3: identify physical and financial transitions separately

### Q1: when does a return authorization or parcel scan become stock?

An RMA authorizes a return; D365 says it does not itself require acceptance or a customer credit. Arrival registration, any quarantine/inspection and disposition determine what the merchant accepts. Carrier delivery proves a transport event, not item identity, accepted quantity, condition or sellable stock. Bind evidence to original invoice/fulfillment lines and the actual receiving location. [S1]

D365's **Find sales order** links a return line to an invoiced sales line, brings forward price/discount/cost information and validates return quantity against invoiced quantity. Without the reference, item-master defaults can differ and produce excessive credit or incorrect return valuation. Original-unit cost and customer selling price are different amounts: do not use refund value as recovered inventory value.

Posting a packing slip performs the physical inventory update and disposition effects; invoice posting is the financial transaction update. The guide permits skipping separate packing-slip processing and performing those steps during invoicing, so the control is evidence of actual posted effects, **not an invented mandatory two-API order**. Posting settings influence ledger entries. Partial receipt or differing dispositions can require line splitting before posting; track expected, received, accepted and posted quantities at line/location level. [S1]

### Q2: does disposition force a refund or replacement?

Only the selected, approved disposition and actual processed quantities establish the intended outcome. D365 **Credit**, **Scrap**, **Replace and credit**, **Replace and scrap**, **Return to customer** and **Credit only** have different inventory, credit and replacement effects. Receipt does not imply restocking; physical rejection does not imply customer credit; credit-only can be approved without receiving goods. Charges and original discounts still affect the credit. [S1]

In Shopify, a return records intent. The exchange guide says creating it does not confirm the exchange or create exchange fulfillment orders; `returnProcess` does. Its `financialTransfer` is optional, so successful processing cannot universally mean a refund was submitted. Query processed/unprocessed quantities, disposition evidence, exchange fulfillment orders, financial transfers and refund transactions separately. [S2][S3][S6]

Shopify automatically holds exchange fulfillment only where there is a **net payable balance**; even/refundable exchanges are not automatically held for that reason. An independent merchant policy may still require receipt/inspection before shipping a replacement. Do not treat absence of `AWAITING_PAYMENT` as proof that all physical-return conditions are met, or release unrelated holds after one invoice is paid. [S6]

### Q3: how should closure, replay and delayed refunds be handled?

`returnClose` sets `CLOSED`; the reference advises closing when return work is complete. It does not assert that the close operation independently verifies every warehouse, ERP or payment obligation. Maintain a reconciliation view outside the case-status boolean. Likewise, a Refund record needs associated transaction-status checks; provider completion is not a promised date of customer bank posting. [S4][S5]

Use business uniqueness per original fulfillment/invoice line, accepted quantity, receipt/disposition and financial operation. An incoming duplicate scan must not restock, credit, refund or create a replacement twice. For an unknown result, inspect original resources and generated documents before replaying. In Shopify 2026-10, do not assume the documented **2027-01** native idempotency directive protects the operation; use application serialization and provider-supported recovery appropriate to the pinned version, without claiming atomicity across systems.

Keep physical completion and unresolved finance exceptions independently visible. A closed logistics case may still owe a valid credit/refund; an approved credit-only case may require no physical stock. If a financial action fails after stock is posted, retain the obligation and escalate/retry the authorized original operation rather than restocking again or issuing an unrelated cash transfer.

## ③ Three diagrams: receipt decision, cross-ledger architecture and authorization/order sequence

Text labels describe logical roles; diagrams contain no substitute service icons.

### Receipt and disposition decision tree

```mermaid
flowchart TD
    A["Synthetic return arrives"] --> B["Match RMA and original invoice or fulfillment"]
    B --> C{"Actual quantity and inspection evidence complete?"}
    C -->|No| D["Record partial or quarantine; preserve open obligations"]
    C -->|Yes| E{"Approved disposition?"}
    E -->|Restock| F["Post accepted stock to correct location"]
    E -->|Scrap or return to customer| G["Post distinct non-sellable disposition"]
    E -->|Credit only without goods| H["No receipt or stock invented"]
    F --> I["Calculate approved customer credit separately"]
    G --> I
    H --> I
    I --> J{"Financial operation required?"}
    J -->|Yes| K["Post credit and reconcile actual refund or balance"]
    J -->|No| L["Document justified no-transfer outcome"]
    K --> M["Close only resolved work; keep exceptions visible"]
    L --> M
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Customer and returns owner"] --> A["Agent explanation and proposal"]
        A --> P["Acceptance, disposition, credit and replacement approvals"]
    end
    subgraph DP["Return data plane"]
        T["Carrier and receiving evidence"] --> V["Original-line and quantity validator"]
        P --> V
        V --> L["Cross-ledger reconciliation record"]
        L --> W["Warehouse and inventory posting"]
        L --> E["ERP credit and costing adapter"]
        L --> S["Shopify return and exchange adapter"]
        S --> R["Actual refund transaction reconciliation"]
        W --> L
        E --> L
        R --> L
        L --> O["Separate replacement fulfillment evaluator"]
        L --> X["Unresolved financial obligations"]
    end
```

### Authorization, receipt and customer-credit sequence

```mermaid
sequenceDiagram
    participant C as Customer
    participant A as Agent
    participant P as Return policy service
    participant W as Warehouse
    participant E as Commerce and ERP adapters
    participant L as Obligation ledger
    C->>A: Request return of original order items
    A->>P: Line references and return proposal
    P-->>C: Approved return or credit-only conditions
    opt Physical return required
        W->>L: Actual received quantities and inspection evidence
        P->>W: Approve line-specific disposition
        W-->>L: Actual physical posting references
    end
    P->>E: Approved processed quantities and financial treatment
    E-->>L: Return, credit and optional refund references
    L->>E: Read actual documents and payment states
    alt Financial and physical obligations resolved
        L-->>A: Eligible work can close
    else Stock posted but credit or refund unresolved
        L-->>A: Keep financial exception visible
    end
    A-->>C: Distinct received, credited and refund status
```

## ④ Comparison matrix: select the system of record for each fact

| Route / fact | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Carrier delivery / warehouse arrival | Confirm transport and receiving evidence | RMA, package, location, line and inspection mapping | Scan is not acceptance, identity or sellable inventory | Logistics evidence, not credit or payment authority | Reverse freight, receiving, inspection and exception work |
| D365 disposition and physical posting | ERP inventory/costing and item-level outcomes | Original invoice reference, split lines, disposition, packing slip or invoicing effects | Master defaults, partial quantities and posting setup; not every receipt is restock | Physical update differs from financial credit; replacement is a separate sales order | Licensed ERP/WMS, handling, scrap, valuation and reconciliation |
| Shopify `returnProcess` | Confirm return/exchange quantities and optional finance | Return/line/reverse-line references, disposition, optional transfer and read-back | Exchange fulfillment created at processing; refund optional; version-specific idempotency | Order-return workflow, not an external warehouse's inspection truth | App/platform terms, handling, transfer and exception operations |
| Customer credit / payment refund | Satisfy approved financial obligation | Original sale, charges/discounts, credit documents and actual transactions | Credit note/Refund object not bank receipt; partial/prior refunds need reconciliation | Financial ledger distinct from stock and carrier status | Actual processing/retained fees, finance work and open obligations |
| Return closure / replacement release | Operational completion and next fulfillment | Reconciled obligations and independent replacement approval | CLOSED and missing payment hold are insufficient global completion proofs | Case status and fulfillment policy, not cash transfer | Review, customer support and approved replacement economics |

## ⑤ Cost and benefit: stock recovery and customer credit must not be double-counted

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/return-receipt-ledgers/index.en.html) is synthetic; `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Proposed duplicate/partial-receipt cases are unexecuted.

- `C_return = Reverse_freight + Receiving + Inspection + Disposition + System_operations + Finance_reconciliation + Exceptions + Applicable_payment_costs`.
- `Recovered_inventory_value = Σ(Accepted_sellable_quantity × Valid_return_unit_cost)` under the inventory model, not quantity authorized or customer refund price.
- `Open_customer_obligation = Approved_credit_or_restitution - Confirmed_applied_satisfaction - Approved_lawful_adjustments`. Track credit-note application and cash satisfaction without double-counting the same obligation.
- `B_net = Verified_recovery + Verified_avoided_work - Incremental_cost - Verified_loss`; no recovery rate, savings or refund latency was measured.

**Official price lists:** no numeric Shopify, ERP, warehouse, carrier or refund fee was verified/quoted. Obtain contract/entity/location-specific rates. Keep official prices, synthetic quantities and actual invoices separate; unknown fees are not zero. Return deadlines and status changes are not payment or warehouse SLAs.

## ⑥ Launch checklist and official sources

- [ ] Bind every return to original invoiced/fulfilled lines and legal entity.
- [ ] Separate transport delivery, arrival, acceptance and physical posting evidence.
- [ ] Track partial quantities and mixed dispositions by line/location.
- [ ] Approve credit-only without inventing returned stock.
- [ ] Use original price/discount/cost references rather than item-master guesses.
- [ ] Verify D365 posting setup and permitted combined invoice/physical workflows.
- [ ] Preserve independent restock, scrap, reject and replacement effects.
- [ ] Query Shopify processed/unprocessed quantities and optional financial transfers.
- [ ] Pin API version; do not assume 2027-01 directives exist in 2026-10.
- [ ] Prevent duplicate stock, credit, refund and replacement operations.
- [ ] Inspect real refund transactions, not just Refund or CLOSED records.
- [ ] Review exchange payment holds and independent receipt/inspection policy.
- [ ] Keep unresolved finance obligations visible after logistics closure.
- [ ] Plan duplicate scans, partial receipts, mixed conditions and unknown payment results without reporting unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [D365 Supply Chain Management: Sales returns](https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/sales-returns): RMA, arrival, original invoice, disposition, physical posting and credit invoicing.
- **S2** [Shopify 2026-10 returnProcess](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/returnProcess): processed quantities, disposition, exchanges and optional refund; forward-version idempotency warning.
- **S3** [Shopify 2026-10 ReturnProcessInput](https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/ReturnProcessInput): separate return/exchange and optional financial-transfer inputs.
- **S4** [Shopify 2026-10 returnClose](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/returnClose): operational CLOSED status.
- **S5** [Shopify 2026-10 Refund](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/Refund): explicit object-versus-actual-transaction warning.
- **S6** [Shopify exchanges guide](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps/manage-exchanges): creation versus processing, net-payable holds and explicit 2027-01 example qualifier.

AI-assisted original synthesis. No bulk copying, live transactions or production warehouse actions. Financial, inventory and customer decisions require accountable review.
