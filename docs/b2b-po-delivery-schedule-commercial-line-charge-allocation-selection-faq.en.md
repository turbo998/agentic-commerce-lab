# B2B delivery schedules: splitting a PO line can change both quantities and charge totals

[中文](b2b-po-delivery-schedule-commercial-line-charge-allocation-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/po-delivery-charge-scope/index.en.html)

## ① Summary: the commercial line becomes a header, while delivery lines drive processing

**Dynamics 365 delivery schedules convert the original order line into a commercial header and process receipts/invoices against the delivery lines.** Changing a delivery quantity updates the header total. Separately, copying a fixed gross charge to each delivery can increase aggregate charges, whereas quantity-based allocation divides the original charge. [S1][S2]

**Synthetic case:** a retail business buys seasonal store packaging under one approved quantity, delivered to multiple dates/locations. The agent proposes rescheduling without increasing the purchase. It must not duplicate the header quantity or silently multiply a supplier charge.

This topic is **PO delivery-line identity, quantity conservation and charge-distribution choice**, not quantity-tier eligibility, purchase agreement releases or generic PO revision acknowledgment. No PO, delivery schedule, receipt, invoice or supplier message was operated.

Official primary bodies accessed **2026-12-23 BJT**. S1 is an example procedure using demo data; S2 describes the order model. Neither is evidence of a current license price, rollout date, universal tenant enablement or SLA. Verify actual D365 Supply Chain Management configuration, roles, units, charge codes and applicable PO approval process.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: do not confuse a scheduling edit with a quantity-neutral instruction

### Q1: should the original commercial line and all delivery lines be summed as purchases?

No. S1/S2 say the original becomes an **Order line with multiple deliveries**, acting as the header for its schedule. Delivery lines carry the actual quantities, dates, delivery modes and storage dimensions. They are the objects processed for receipt/invoicing and printed on corresponding documents.

For reconciliation, map each delivery line to its commercial header and approved obligation. Do not count the header and its children as separate purchased quantities or revenue/cost commitments. A document that shows delivery lines rather than the header is consistent with the model, not proof that the original agreement disappeared.

The schedule can vary dates, quantities, delivery modes, sites/warehouses. These are commercial and operational scope, not cosmetic labels. Preserve supplier, legal entity, product, units and current native line identities when proposing a split.

### Q2: why can editing a child quantity increase the approved purchase?

S1/S2 say the commercial line automatically becomes the **sum of delivery-line quantities**. The parent is not an immutable budget cap. A timing-only proposal must validate that the sum remains the approved quantity, in compatible units, before applying and after readback.

If the supplier requests extra goods or a different delivery scope, route the actual quantity/value change through the applicable PO authority. Do not rely on the header's previous value to contain an agent's child edits. A successful native update can still be commercially unauthorized.

S2 says delivery schedules preserve eligibility for an applicable trade agreement's total-order discount despite separate deliveries. That is not a universal discount guarantee: actual agreement, product/quantity/unit/date conditions and native prices still need checking. Do not infer preserved net cost from unchanged total units.

### Q3: how do Copy gross amounts and Allocate to delivery lines differ?

S1 explicitly distinguishes two charge treatments. **Copy gross amounts** copies the original charge amount to each delivery line. **Allocate to delivery lines** divides the original line charge according to delivery-line quantity. The names do not describe the same conservation rule.

For a fixed original gross charge, copying to more deliveries can multiply the aggregate amount. That can be correct if the commercial agreement charges per delivery, but wrong for a one-time order-line charge. The agent must ask the approved supplier charge model, not always choose the lower result or assume a default is fair.

Read the native resulting charge code, category, basis, currency, quantities and totals; include rounding, taxes and other actual adjustments before final approval. A quantity-based split is not automatically a weight-, destination- or carrier-cost allocation. This study verifies no universal freight-pricing algorithm.

Schedule dates are planned requirements, not actual supplier acknowledgment, product receipt or bank settlement. Reconcile received/invoiced quantities by delivery identity and actual documents. Payment, cancellation or quantity compensation remains a separate approved action; do not generate refunds because a scheduled shipment moves.

## ③ Three diagrams: schedule choice, line hierarchy and authorization

Logical roles are shown without invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Split an approved PO line into deliveries"] --> B["Read original quantity, units, charge contract and authority"]
    B --> C{"Timing only with total quantity and scope preserved?"}
    C -->|No or unknown| H["Obtain actual quantity/value/scope approval"]
    C -->|Yes| D{"Fixed charge applies once or per delivery?"}
    D -->|Once with quantity allocation approved| E["Supported allocation to delivery lines"]
    D -->|Per delivery explicitly agreed| F["Review copied gross charges on each delivery"]
    D -->|Unknown| H
    E --> G["Read native header, children, charges and totals"]
    F --> G
    G --> I["Confirm approved sum and actual receipt/invoice mappings"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Procurement control plane"]
        A["Agent schedule proposal"] --> P["Approved total quantity, delivery scope and charge model"]
        P --> O["PO owner authorization"]
    end
    subgraph DP["Order-line data plane"]
        O --> H["Commercial header and aggregate quantity"]
        H --> D["Native delivery lines, dates and destinations"]
        C["Copy-gross or quantity-allocation choice"] --> D
        D --> R["Actual product receipts"]
        D --> I["Actual supplier invoice lines"]
        D --> Q["Readback quantity and charge checks"]
        H --> Q
        R --> E["Receipt/invoice/obligation reconciliation"]
        I --> E
        Q --> E
        E --> F["Separately approved payable and exceptions"]
    end
```

### Authorization and schedule sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant P as PO owner
    participant D as D365 adapter
    participant E as Procurement ledger
    A->>D: Read original commercial line, units, charges and actual state
    A->>P: Proposed delivery split with unchanged quantity and explicit charge model
    P->>D: Approve exact supported schedule and charge treatment
    D->>D: Create/update native delivery schedule
    D-->>E: Commercial header and resulting delivery-line identities
    A->>D: Read actual child sum, charges and total obligation
    alt Quantity or cost exceeds approval
        A-->>P: Exception with actual delta; no silent expanded purchase
    else Scope and totals satisfy approval
        A-->>E: Validated schedule, not proof of receipt
    end
    D-->>E: Later actual receipts and invoices by delivery identity
    Note over A,E: Payments and further commercial changes require their own authority
```

## ④ Comparison matrix: select a charge contract, not just a delivery layout

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Commercial header | Represent one purchase across a schedule | Parent-child mapping and approved obligation | Header plus children must not be double-counted | Order commercial identity | Mapping and audit |
| Delivery lines | Different dates/quantities/modes/storage dimensions | Native line IDs, units, sites and actual documents | Child edits update total; schedule not receipt | Procurement, receiving and AP | Delivery and reconciliation operations |
| Copy gross amounts | Explicitly agreed per-delivery fixed charge | Native copied charges on every delivery | Aggregate can increase with more lines | Charge distribution, not cost optimization | Actual copied charges and taxes |
| Allocate to delivery lines | Approved quantity-based division of original charge | Original charge, child quantities and native rounding | Not automatically weight/destination/carrier cost | Quantity allocation contract | Original charge plus actual adjustments |
| Timing-only change gate | Reschedule within existing commitment | Pre/post sum, unit, scope and cost comparisons | Native successful edit not commercial authority | Agent policy plus PO approval | Validation and owner review |
| Actual receipt/invoice matching | Confirm fulfillment and payable | Delivery-line documents and quantities | Planned dates/printed lines not settled payment | Receiving/AP/bank boundaries | Matching and exception handling |

## ⑤ Cost and benefit: fewer purchase headers do not prove lower procurement cost

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/po-delivery-charge-scope/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No schedule, invoice, cost-saving or delivery performance was measured.

- `Commercial_quantity = Sum(native_delivery_quantities_in_compatible_units)`, not header plus children.
- For the scoped simple fixed-charge case, `Copied_charge_total_before_other_adjustments = Number_of_delivery_lines × Original_fixed_gross_charge`.
- For approved quantity allocation, `Delivery_charge_basis_i = Original_charge × Delivery_quantity_i / Total_delivery_quantity`, subject to native rounding and actual charge rules; use returned amounts as the accounting evidence.
- `C_total = Goods_under_actual_terms + Resulting_delivery_charges + Actual_tax_and_adjustments + Integration + Reconciliation + Exceptions`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no invented saving from the split itself.

**Official prices:** no numeric D365, supplier or freight price list was verified. Documentation's demo quantities/dates are not commercial prices or this case's workload. Usage, amount and operating time stay unspecified, not zero.

## ⑥ Launch checklist and official sources

- [ ] Confirm legal entity, supplier, product and current PO authority.
- [ ] Read native commercial-header and child-line identities.
- [ ] Avoid counting the header and delivery quantities twice.
- [ ] Preserve compatible units in quantity comparisons.
- [ ] Validate that a timing-only split conserves approved total quantity.
- [ ] Treat extra quantity or changed destination as an actual scope change.
- [ ] Verify applicable trade-agreement and discount eligibility.
- [ ] Read the supplier's once-per-order versus per-delivery charge contract.
- [ ] Choose copy-gross or allocation explicitly, not by convenience.
- [ ] Re-read resulting charge codes, categories, bases and currencies.
- [ ] Include actual rounding, tax and other adjustments.
- [ ] Do not assume quantity allocation equals freight cost allocation.
- [ ] Match real receipts and invoices by delivery-line identity.
- [ ] Keep planned dates separate from actual delivery/acknowledgment.
- [ ] Escalate unauthorized quantity/cost deltas instead of silently committing them.
- [ ] Authorize payments, cancellations or refunds separately; none executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Create a PO with a delivery schedule](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/tasks/create-purchase-order-delivery-schedule): purchase-specific line hierarchy, child quantity effects, charge-copy/allocation choices and receipt processing.
- **S2** [Delivery schedules](https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/delivery-schedules): commercial/delivery-line model, varying delivery dimensions, processing and conditional trade-agreement discount behavior.

AI-assisted original architecture synthesis. Procurement, finance and receiving owners approve actual schedules and charges; none executed.
