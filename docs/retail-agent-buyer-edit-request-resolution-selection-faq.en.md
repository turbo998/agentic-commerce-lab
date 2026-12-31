# Retail cancellation agents: resolving a buyer's request does not remove the ordered item

[中文](retail-agent-buyer-edit-request-resolution-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no customer/order/warehouse/refund operation was executed. Commercial outcomes and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A buyer asks an agent to remove one still-unfulfilled item from a mixed order. The support request, merchant decision, actual order quantities, warehouse instruction and refund must remain separate.

The decisive Shopify **2026-10** boundary: `requestedOrderEditResolve` changes the request to **RESOLVED** but **does not change the order or its line items**. An actual `orderEditCommit` that removes every requested quantity already resolves the request. Manual resolution is for a request handled another way—not a shortcut that performs the cancellation.[1][2]

- **Shopify shopper-native request**: Use `orderRequestEdit` and its request lifecycle to capture buyer intent, not promise the item is removed.[3]
- **Shopify merchant/backend**: Apply the authorized actual edit and separately coordinate fulfillment; read the affected order quantities and request state.[1][2]
- **Salesforce Order Management**: Its cancellation preview/submit workflow has different semantics and allocation eligibility. Do not map “Resolve” to “Submit cancellation” as equivalent actions.[4][5]
- **Gorgias or another support agent**: A connected “Cancel order” action is not automatically a one-line request/partial-cancel operation. Validate the actual action and merchant backend.[6]

**Dated development**: Shopify's October 1, 2026 announcement introduced the request resource, customer/admin APIs and three lifecycle webhook topics for `2026-10`. It contrasts the absence of an API-visible request record in `2026-07`.[2] This is a documented earlier development, not a January 1 release.

## 2. Business and architect Q&A

### Q1: What did the buyer actually authorize, and what did the API do?

The buyer's request identifies the original order, removal lines and quantities. A successful Customer Account mutation creates **REQUESTED**, leaving the merchant to resolve or decline.[3] Its pinned reference lists `customer_write_pre_authenticated` and additionally requires `customer_write_orders` access or pre-authentication for the queried order. Preserve the actual authorized order context; an optional email argument is not an identity proof.

For retries, the optional `@idempotent` key returns the original request when arguments match; different arguments with the same key return an error. This protects request creation, not every later warehouse edit or refund. An unavailable order or changed editable quantity requires the documented handling, not a new identity guessed by the model.[3]

Merchant resolution needs `write_orders` and staff `edit_orders` permission. A human or service must establish what actually happened before closing the request. Only an open REQUESTED request can be manually resolved.[1]

### Q2: Does REQUESTED automatically stop the warehouse, and does RESOLVED mean every unit was removed?

Do not assume either. The announcement describes apps using request visibility to hold fulfillment; a hold is a separate authorized operation with its own scope and result.[2][7] Design the WMS/3PL interface explicitly. A request received after allocation or shipment may need merchant review rather than silently pretending the package was stopped.

Keep actual requested versus removed quantities and original order/fulfillment references. The merchant may handle a request through another process, so RESOLVED alone does not establish a particular line edit, warehouse acknowledgment or financial outcome. Read actual order state after `orderEditCommit` or manual handling.[1]

The agent should say “removal requested” until the applicable commercial and operational outcomes are known. A webhook event or successful support ticket update is not a full order snapshot or cash refund receipt.

### Q3: Why can't a common cancel adapter normalize every provider to one boolean?

Salesforce's documented Cancel Items flow applies to items **not allocated or fulfilled**, creates a change order and updates quantities/totals; its guide describes refunding excess captured funds without creating a credit memo. That is a materially different operation from merely closing a Shopify request.[4]

Salesforce's Preview action does not execute cancellation. Its `changeBalances` signs differ from change-order signs, while `totalExcessFundsAmount` and `totalRefundableAmount` cover the **whole order summary**, not just the current cancellation.[5] An agent must not pay that entire displayed amount as this one item's refund.

Use provider-specific preview and submission with the exact buyer/merchant-approved scope. Gorgias documents real connected-app mutations, configurable conditions and shopper confirmation; its default playground can simulate success without executing actions.[6] Test the backend operation deliberately in a permitted test environment rather than reporting simulated chat success as cancellation correctness.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Buyer asks to remove one unfulfilled item] --> B{Operation path}
    B -->|Shopify customer| C[Create buyer edit request]
    C --> D[Merchant validates current editable quantities]
    D --> E[Actual order edit or other authorized handling]
    E --> F[Read order quantities and request status]
    B -->|Salesforce OM| G[Check allocation and preview cancellation]
    G --> H[Approve and submit native cancellation]
    B -->|Support action| I[Verify exact partial or whole-order action]
    I --> D
    F --> J[Separate warehouse and financial receipts]
    H --> J
```

```mermaid
flowchart LR
    U[Buyer] --> A[Agent explains bounded removal]
    A --> C[Control plane<br/>Order Line Quantity Identity Consent Merchant authority]
    C --> S[Shopify<br/>Request lifecycle and actual edit are separate]
    C --> F[Salesforce OM<br/>Preview and cancellation submit]
    C --> G[Gorgias<br/>Verified connected-app action]
    G --> S
    S --> O[Data plane<br/>Actual order lines and quantities]
    F --> O
    O --> W[Warehouse or 3PL acknowledgment]
    O --> P[Refund or payment adjustment evidence]
    W --> R[Scoped completion ledger]
    P --> R
    R --> C
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Agent
    participant C as Merchant control
    participant O as Order platform
    participant W as Warehouse
    participant P as Financial records
    U->>A: Remove one selected unfulfilled unit
    A->>C: Exact order line quantity and consent
    C->>O: Create scoped request where supported
    O-->>C: REQUESTED and request ID
    C->>W: Separate authorized stop or review instruction
    C->>O: Apply actual supported order change
    C->>O: Read quantities and request resolution
    C->>W: Verify physical fulfillment outcome
    C->>P: Read actual refund or remaining obligation
    C-->>U: Separate request order warehouse and funds results
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Shopify Customer Account 2026-10 request | Shopper-native item-removal intent | REQUESTED is not removal; optional request idempotency is not end-to-end execution | Customer/pre-auth order context; merchant still decides | App/API/runtime, merchant review and request-state handling |
| Shopify Admin edit/request/fulfillment adapter | Actual order and warehouse coordination | Manual Resolve changes request only; commit/readback and separate hold authority | Merchant staff/app scopes, OMS/WMS/3PL integration | Edit/fulfillment operations, state, refund reconciliation and exceptions |
| Salesforce Order Management | Existing licensed OM with preview/submit flow | Allocation restrictions; aggregate refund values; provider-specific financial effects | OM add-on and supported editions; eligible service identity/actions | Contracted OM/Flow/agent scope, integration and financial review |
| Gorgias AI Agent + Shopify | Support-owned intake and verified connected actions | Whole-order action differs from one-line request; simulated playground differs from execution | AI Agent subscription and connected Shopify app | Helpdesk/AI contract, workflow/API operation and escalations |

No uniform `official_list_price`, processing time or savings percentage was verified. Select by required business state transition, not identical labels.

## 5. Measurement plan and visual study

Planned cases: request manually resolved with unchanged lines; partial versus complete requested removal; allocation/shipment race; duplicate request retry; whole-order action proposed for one unit; and an aggregate refund preview larger than the current action.

| Measure | Value | Evidence class |
|---|---|---|
| Correct removed quantity / unintended whole-order cancel | `null` | `not_measured` |
| Warehouse stop success, refund success, P95 | `null` | `not_measured` |
| Uniform per-cancellation fee | Unverified | Not `official_list_price` |
| Lifecycle cases and H5 budgets | Illustrative | `synthetic` |

`C_case = intake/model + request/order integration + warehouse coordination + financial reconciliation + exceptions`. Refund principal and reverse logistics are separate; marking a request resolved is not a measured successful cancellation.

[Interactive H5](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind original order, selected line/quantity, customer context and consent.
- [ ] Distinguish REQUESTED, manual RESOLVED and actual removed quantities.
- [ ] Use supported request idempotency; keep later operation identities separate.
- [ ] Do not call manual Resolve as a substitute for an order edit.
- [ ] Coordinate warehouse/3PL stop with separate authority and acknowledgment.
- [ ] Re-read eligibility after allocation, fulfillment or quantity changes.
- [ ] Verify request status after actual commit; avoid redundant closure assumptions.
- [ ] Preserve Salesforce preview signs and whole-order refund scope.
- [ ] Do not substitute whole-order support actions for one-line intent.
- [ ] Distinguish simulated agent tests from actual permitted backend tests.
- [ ] Reconcile original attempts before repeating edits or refunds.
- [ ] Report order, physical fulfillment and funds independently.

### Official evidence

1. [Shopify 2026-10 requestedOrderEditResolve](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/requestedOrderEditResolve)
2. [Shopify October 1 buyer-requested edit announcement](https://shopify.dev/changelog/posts/new-apis-for-buyer-requested-order-edits)
3. [Customer API 2026-10 orderRequestEdit](https://shopify.dev/docs/api/customer/2026-10/mutations/orderRequestEdit)
4. [Salesforce Cancel an Order Item](https://help.salesforce.com/s/articleView?id=om_cancel_order_items.htm&language=en_US&type=5)
5. [Salesforce cancellation preview action](https://help.salesforce.com/s/articleView?id=platform.flow_ref_elements_om_actions_cancel_ois_preview.htm&language=en_US&type=5)
6. [Gorgias real action and test behavior](https://helpcenter.gorgias.com/en-US/allow-ai-agent-to-perform-actions-567325)
7. [Shopify 2026-10 separate fulfillment hold](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/fulfillmentOrderHold)

AI-assisted synthesis. Salesforce article bodies were read in isolated headless Edge after static fetch returned Loading; no signed-in service was used. Merchant, warehouse and finance owners must verify the deployed behavior.
