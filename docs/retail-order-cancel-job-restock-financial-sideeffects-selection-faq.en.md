# Retail order cancellation: completed jobs, inventory recovery and financial closure are separate

[中文](retail-order-cancel-job-restock-financial-sideeffects-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/order-cancel-sideeffects/index.en.html)

## ① Summary: an accepted cancellation job is not a successful cancellation or verified restock

**Shopify order cancellation runs asynchronously and is irreversible.** Read the actual cancellation result, status/errors and affected order; then reconcile payment authorization, refund, written-off balance and inventory independently. A returned job ID or `done=true` alone is not every business outcome. [S1][S2][S3]

**Synthetic case:** a retail customer requests cancellation before shipment, but the order's fulfillment location was deactivated after purchase. The agent must distinguish successful cancellation from actual stock recovery and customer-money disposition. No cancellation, refund, stock move, notification or shipping-label action was executed.

This topic is **cancellation eligibility, async result and coupled side effects**, not refund-destination selection or selective fulfillment-hold release. Primary official bodies accessed **2026-12-23 BJT**. API evidence is pinned to **Admin GraphQL `2026-10`**; verify actual schema, store scopes, permissions and fulfillment-service contract. No launch, GA, fee or SLA is established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: authorize the whole cancellation effect, not only a status label

### Q1: what proves cancellation completed successfully?

S1 returns immediate `orderCancelUserErrors` and asynchronous job information. S2 defines `done` as queued-versus-run completion and separately exposes `errors`, `order` and `status`; S3 enumerates `STARTED`, `FAILED`, `SUCCEEDED`. Inspect the actual result and order, not only HTTP success, an empty immediate error list or a completed background job.

Preconditions remain important: already-canceled orders, unresolved payment authorization states, active returns and outstanding fulfillments that cannot be canceled can prevent the action. S4 also describes third-party fulfillment coordination and restrictions after partial fulfillment. Read native eligibility/errors; do not generalize one Admin UI path to every API/channel.

Cancellation cannot restore the original order later. Editing permitted notes/tags after cancellation is not undo. A replacement purchase, return or refund is separately authorized, not a built-in transaction rollback.

### Q2: why does restock=true not guarantee available stock at a deactivated location?

S1 explicitly distinguishes payment state for orders assigned to a now-deactivated location. For **paid** orders, cancellation with restocking enabled fails because the inventory cannot return there. For **unpaid** orders, cancellation can succeed while the inventory is **not restocked anywhere**, even when `restock=true`; committed inventory is not simply returned to availability.

Do not silently turn restocking off to force success if the approved plan included stock recovery. Report the actual location/payment-state exception and obtain the merchant's separate supported inventory-resolution decision. A later manual adjustment requires its own authority and evidence; cancellation does not prove a physical return or warehouse receipt.

Track cancellation state, committed/available stock, location state and any actual inventory repair independently. A successful unpaid cancellation with no stock recovery must remain visible as an inventory exception, not be advertised as complete commercial recovery.

### Q3: how do authorization release, refund, write-off and notification interact?

S1 says authorized-but-not-captured payments are voided when the order is canceled **regardless of refund-method choice**. That is different from refunding captured funds. The same source lists no pending authorizations as an eligibility condition: do not flatten pending/unresolved authorization and a valid captured/authorized payment into one state; rely on native state and errors.

Refund destination/choice must be explicitly approved. S1 marks the legacy `refund` Boolean deprecated and provides `refundMethod`; S4 offers a later-refund path for eligible individual Admin cancellations. **Selecting no immediate refund does not preserve an authorization hold.** Do not reuse the canceled authorization as later payment authority.

Existing non-cash write-offs can be reduced automatically if a cancellation refund reduces the relevant order total below the remaining written-off amount. That is an accounting-balance adjustment, not recovery of previously forgiven cash. Read actual write-off and refund records; do not apply a second compensation from the old balance.

S4 warns that bulk cancellation can omit the refund prompt and trigger duplicate refund processing for already-refunded orders. Its UI guidance says handle such cases individually using the appropriate later-refund choice. This does not establish that every API batch has the same UI semantics; design per-order current-state checks rather than inventing a safe universal bulk default.

The API's `notifyCustomer` default is false, whereas S4's individual Admin flow describes notification selected by default. Keep API/UI contracts separate and bind any message to actual authorization. Staff notes are not customer notifications. Third-party fulfillment and purchased shipping labels may need follow-up; order cancellation is not proof of carrier interception or label void/refund.

## ③ Three diagrams: cancel eligibility, side-effect ledgers and authorization

Logical roles are shown without invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Customer requests full order cancellation"] --> B["Read payment, returns, fulfillment and location state"]
    B --> C{"Eligible and irreversible effect approved?"}
    C -->|No or unknown| H["Review or supported return/refund alternative"]
    C -->|Yes| D{"Deactivated location and restock required?"}
    D -->|Paid| I["Native restock/cancel failure needs owner decision"]
    D -->|Unpaid| J["Cancellation can succeed without recovered stock"]
    D -->|No| E["Supported explicit cancellation request"]
    J --> E
    E --> F["Track native job status, errors and actual order"]
    F --> G["Reconcile stock, authorization, refunds and write-offs separately"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial cancellation control plane"]
        A["Agent cancellation proposal"] --> P["Exact order, irreversible effect and side-effect approval"]
        P --> O["Merchant owner decision"]
    end
    subgraph DP["Order and recovery data plane"]
        O --> C["Supported cancellation adapter"]
        C --> J["Async job result and actual order"]
        J --> I["Actual stock and location state"]
        J --> V["Authorization void state"]
        J --> R["Captured-payment refund state"]
        J --> W["Write-off adjustment"]
        I --> E["Multi-ledger reconciliation and exceptions"]
        V --> E
        R --> E
        W --> E
        E --> F["Separate fulfillment/carrier follow-up and approved notification"]
    end
```

### Authorization and async cancellation sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant M as Merchant approver
    participant S as Shopify adapter
    participant L as Recovery ledger
    A->>S: Read actual order eligibility, funds, fulfillment, location and stock
    A->>M: Exact cancellation, restock, refund and notification effects
    M->>S: Approve supported irreversible cancellation
    S-->>L: Immediate errors and async job identity
    L->>S: Read result until done; inspect status and errors
    S-->>L: Native success or failure and affected order
    L->>S: Read actual stock, authorization, refund and write-off state
    alt Successful cancellation but stock unrecovered
        L-->>M: Visible inventory exception; do not claim all recovery complete
    else Native cancellation fails
        L-->>M: Actual restriction; no silent change of approved effects
    end
    Note over A,M: Carrier follow-up, stock repair and further money actions need separate authority
```

## ④ Comparison matrix: cancel, restock, refund and archive are not interchangeable

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Full order cancellation | Eligible irreversible stop | Native eligibility, immediate errors, job/result and order readback | Not reversible; fulfilled/return/payment restrictions | Order lifecycle | App/platform terms and review |
| Async result tracking | Know actual cancellation outcome | `done`, native status/errors and affected order | Done is not success; accepted is not finished | GraphQL job/result contract | Monitoring and exceptions |
| Restock request | Approved committed-stock disposition | Actual location, payment state and inventory readback | Paid/inactive can fail; unpaid/inactive can cancel without restock | Inventory versus order lifecycle | Inventory repair and loss exposure |
| Authorization void | Release uncaptured authorized amount on cancel | Original payment authorization state | Occurs regardless of refund-method choice; not cash refund | Payment gateway lifecycle | Actual provider terms and reconciliation |
| Captured refund/write-off adjustment | Supported approved financial consequences | Native refund and actual forgiven-balance records | Existing credits/bulk UI can create duplicate-credit risk | Funds versus non-cash accounting | Fees, support and actual exposure |
| Archive/notification/carrier follow-up | Separate administrative and operational tasks | Explicit operation-specific authority/results | Archive not cancel; note not email; cancel not carrier intercept | Admin, messaging and fulfillment provider | Operations and external terms |

## ⑤ Cost and benefit: cancel success is not a recovered-stock or cash-refund metric

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/order-cancel-sideeffects/index.en.html) retains `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No cancellation completion time, stock recovery, refund success or avoided losses were measured.

- `Cancellation_outcome = Actual_job_status_and_errors + Current_order_state`.
- `Recovered_stock = Actual_inventory_readback`, not requested restock flag or canceled status.
- `Customer_cash_return = Actual_successful_refund_evidence`, not an authorization void or reduced write-off.
- `C_total = Applicable_platform_and_payment_terms + Cancellation_tracking + Inventory_reconciliation + Financial_reconciliation + Fulfillment_followup + Exceptions`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no invented ROI.

**Official prices:** no numeric Shopify, processor, carrier or app fee schedule was verified. S4 notes card transaction fees are not returned on refunds, but actual applicable pricing needs a separate contract/price check. Amounts, usage and operating time stay unspecified, not zero.

## ⑥ Launch checklist and official sources

- [ ] Confirm actual API schema, scopes and staff cancellation/refund permissions.
- [ ] Obtain explicit irreversible-cancellation authority.
- [ ] Read current returns, fulfillment and payment eligibility.
- [ ] Coordinate third-party fulfillment before assuming cancellation.
- [ ] Inspect immediate native errors and preserve job/result identity.
- [ ] Read done, status, errors and actual order separately.
- [ ] Check paid/unpaid behavior at deactivated fulfillment locations.
- [ ] Do not promise stock recovery from restock=true.
- [ ] Do not silently disable approved restocking to force success.
- [ ] Separate authorization void from captured-payment refund.
- [ ] Verify explicit refundMethod rather than deprecated refund assumptions.
- [ ] Re-read actual refunds and write-off changes.
- [ ] Avoid already-refunded bulk UI cancellation without the documented review.
- [ ] Distinguish API notification defaults from Admin UI defaults.
- [ ] Track carrier/label/stock-repair follow-up independently.
- [ ] Report partial recovery honestly; no orders or messages operated.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [orderCancel, 2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderCancel): eligibility, irreversibility, async result, authorization/refund/write-off and location-dependent stock behavior.
- **S2** [OrderCancelJobResult, 2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/OrderCancelJobResult): done, errors, status and affected order.
- **S3** [OrderCancelStatus, 2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/enums/OrderCancelStatus): STARTED/FAILED/SUCCEEDED.
- **S4** [Canceling orders](https://help.shopify.com/en/manual/fulfillment/managing-orders/canceling-orders.md): Admin-specific later-refund/bulk warnings, notifications and fulfillment/label follow-up.
- **S5** [OrderCancelRefundMethodInput, 2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/OrderCancelRefundMethodInput): current original-method/store-credit input distinction, not a universal cash outcome.

AI-assisted original architecture synthesis. Merchant finance, inventory and fulfillment owners approve actual cancellations and recovery actions; none executed.
