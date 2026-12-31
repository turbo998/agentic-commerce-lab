# Retail delivery selection: a retrieved rate is neither a selected option nor final charge approval

[中文](retail-agent-delivery-group-rate-selection-confirmation-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Interactive workbench](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/architecture.en.svg)

> Checked 2026-12-31 BJT. Cases are `synthetic`; no live cart, carrier or payment calls. Commercial outcomes and latency are `not_measured`, not model benchmarks.

## 1. Executive selection conclusions

**Business problem**: A shopper wants one item shipped and another picked up. An agent reads only the first delivery group, treats pending rates as free, or assumes retrieving a carrier quote selects shipping. It later reapplies cached choices after checkout, causing incorrect addresses, changed charges and abandonment.

**Conclusion**: Separate discovery, delivery quotations, per-group selection, customer confirmation, checkout/payment and order receipts. Models propose; merchant services own current carts, group/option associations, cost state and approval. Missing results are neither zero nor permission to select the first option.

- **Existing Shopify**: Read every current `Cart.deliveryGroups` item, method, option and selection. Pinning `2026-10` does not preserve the old single-shipping-group assumption; the December change applies across Storefront versions.[S1][S2]
- **D365 Commerce**: Reuse the commerce engine and actual shipping/pickup configuration per cart line. All-pickup and ship-to prerequisites differ. Commerce MCP remains preview; callable tools do not establish production eligibility.[M1]
- **Custom agent + merchant APIs**: Useful across backends/channels, but the application owns delivery state, approval invalidation and checkout recovery. Do not build a parallel LLM shipping-price engine.

**Capability radar**: Shopify's December 2 announcement describes gradual rollout from December 7 across all versions; the current guide states December 9. The dates differ, so no single exact universal rollout date is asserted. Validate the target store.[S1][S2] No December 31 same-day release was verified.

## 2. Business and architect Q&A

### Q1: Why retrieve cart rates when Catalog already has shipping prices?

The December 4 Catalog announcement describes up to two representative options per physical variant. Carrier-quoted rates may be absent and merchant customizations can hide a Catalog option at checkout. Missing `fulfillment` means unknown, not free; checkout owns the final price.[S3]

Catalog supports discovery/filtering, not a combined delivery total for the actual cart. Preserve product/variant, destination context, amount units and retrieval evidence, then enter the merchant cart. Show estimates and unresolved costs rather than inventing tax-inclusive/free-shipping promises.

### Q2: Why did returned carrier rates not update the total?

The official defer guide states **fetching carrier-calculated rates does not select a delivery option or update cart.cost**. Selection requires `cartSelectedDeliveryOptionsUpdate`.[S4] Initial responses can contain merchandise costs while rates remain pending; that subtotal is not final shipping-inclusive approval.

Use the current group ID and one of that group's returned handles. Process `userErrors`/`warnings`, then read all groups and costs again.[S2][S5] Mutations can change groups and IDs. A null selected option is unselected; do not infer selection from titles or array positions.

Unchanged groups can generally be omitted, but the guide qualifies shared-line groups, such as a subscription and its first shipment: an omitted group can be recalculated, so include its current handle to retain the choice.[S2] Do not invent universal patch-or-replacement semantics.

### Q3: Can the agent replay earlier selections when the buyer returns from checkout?

Read fresh server state instead of overwriting checkout choices from a client cache. Check GraphQL errors before interpreting null carts; deletion can be delayed. Neither cart presence nor absence alone proves payment.[S2]

`CartCost` is estimated and can change at checkout; estimation flags are not financial authorization.[S6] Destination, scope or amount changes require refreshed confirmation under merchant policy. That binding is a proposed merchant control, not a native delegation guarantee.

Generating `checkoutUrl` or a D365 payment link only opens the payment path. Read order, payment and fulfillment evidence separately; retain original cart/checkout associations after timeouts rather than starting duplicate payments.[S7][M1]

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Mixed shipping and pickup intent] --> B{Commerce system of record}
    B -->|Shopify| C[Read all groups and current options]
    B -->|D365 Commerce| D[Read line shipping and pickup conditions]
    B -->|Multi-system| E[Pro-code merchant adapters]
    C --> F{Rates complete and selections current}
    D --> F
    E --> F
    F -->|No| G[Show pending and verify]
    F -->|Yes| H[Confirm current scope and cost]
    H --> I[Merchant checkout and separate payment/order receipt]
```

```mermaid
flowchart LR
    U[Buyer intent and destination] --> A[Agent discovery and fulfillment proposal]
    A --> C[Control plane<br/>Customer scope Current cart Group choices Cost confirmation]
    subgraph Shopify[Shopify path]
        Q[Catalog shipping estimates] --> G[Cart groups and carrier rates]
        G --> S[Per-group selection and readback]
    end
    subgraph Commerce[D365 path]
        D[Cart lines and address] --> O[Shipping and pickup options]
        O --> L[Line fulfillment and payment link]
    end
    C --> G
    C --> D
    S --> K[Controlled checkout]
    L --> K
    K --> R[Data plane<br/>Orders Payment transactions Fulfillment events Reconciliation]
    R --> C
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Agent
    participant C as Merchant control
    participant M as Commerce API
    participant P as Checkout and payments
    U->>A: Products and shipping/pickup intent
    A->>C: Structured proposal
    C->>M: Current cart and all delivery groups
    M-->>C: Group IDs Options Rates or pending
    C-->>U: Per-group choices and unresolved items
    U->>C: Choose specific methods
    C->>M: Update current group selections
    C->>M: Read groups options and cost
    C-->>U: Confirm current scope and amounts
    U->>P: Enter merchant checkout
    P-->>C: Independent payment and order evidence
    C->>M: Refresh after checkout return
    C-->>U: Definite outcome or verification pending
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Authority/reliability | Ownership/limits | TCO units |
|---|---|---|---|---|
| Shopify Storefront + merchant agent | Existing Shopify; pagination, deferred rates and checkout refresh | Group/handle association; pending is not free; reconfirm cost changes | Native cart/checkout; Catalog estimates cannot authorize payment | Plans/apps, models, merchant APIs, checkout and support separately; universal rate unverified |
| D365 Commerce MCP + Copilot Studio/custom host | Existing engine; preview, cloud CSU, identity and backend validation | Distinguish ship-to/pickup prerequisites; payment links are not paid | Reuse promotions/delivery/order logic, not cross-merchant checkout | Platform licenses/usage, Commerce, hosting/connectors, execution and humans |
| Foundry/pro-code + merchant adapters | Multi-backend/custom preferences and HITL | Application owns cart state, approval, errors and recovery | Team validates platform differences and commercial eligibility | Models/retrieval, APIs, state, observability and exceptions; `not_measured` |

Choose on whether buyers understand which items go where, by which method, and which charges remain uncertain—not tool-call counts. No universal `official_list_price`, savings percentage or performance ranking was verified.

## 5. Outcomes, budgets and seven-card study

For equivalent eligible mixed carts, measure correct group presentation, unknown/unselected-rate handling, post-confirmation price changes, checkout completion, paid orders and support contacts separately. All remain `null / not_measured`; HTTP/tool success is not conversion.

`C_cart = discovery/models + merchant API/platform + rates/checkout + state/observability + human exceptions`.

The interactive budget uses explicit synthetic volumes/per-cart costs, not default vendor rates. Required blanks stay unknown; explicit zero differs from missing data.

| Item | Value | Class |
|---|---|---|
| Conversion lift, payment success, P95 | `null` | `not_measured` |
| Universal cross-platform USD/cart price | Unverified | Not `official_list_price` |
| Architecture/cases/budget | Illustrative | `synthetic`; no production/model evaluation |

[Interactive H5](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/delivery-group-confirmation/index.en.html). No sealed model measurements means no probability/performance bars.

## 6. Commercial launch checklist

- [ ] Separate discovery estimates, carrier rates, chosen methods and checkout amounts.
- [ ] Do not assume one group or shipping-only groups.
- [ ] Page through groups/lines; use current IDs/handles, not positions.
- [ ] Protect full cart IDs; do not publish identifiers containing their keys.[S2]
- [ ] Show deferred rates as pending; absent Catalog fulfillment is not free.
- [ ] Handle errors/warnings and reread groups/cost after changes.
- [ ] Account for shared-line recalculation of omitted groups.
- [ ] Display pickup location separately from shipping address; groupType is not delivery method.
- [ ] Refresh server state after checkout; do not replay stale selections.
- [ ] Apply documented multi-address/no-group limits without assuming zero shipping.
- [ ] Invalidate old approval on cost/destination/scope changes; verify payment/order independently.
- [ ] Verify preview, identity, tenant eligibility and costs in the target environment.

### Official evidence

- [S1 December 2 delivery-group announcement](https://shopify.dev/changelog/posts/cart-delivery-groups-can-include-a-pickup-group)
- [S2 Read delivery information](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/cart/delivery-groups)
- [S3 December 4 Catalog delivery estimates](https://shopify.dev/changelog/posts/catalog-api-returns-shipping-prices-and-delivery)
- [S4 Carrier rates and defer](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/defer)
- [S5 2026-10 selection mutation](https://shopify.dev/docs/api/storefront/2026-10/mutations/cartSelectedDeliveryOptionsUpdate)
- [S6 2026-10 CartCost](https://shopify.dev/docs/api/storefront/2026-10/objects/CartCost)
- [S7 2026-10 Cart](https://shopify.dev/docs/api/storefront/2026-10/objects/Cart)
- [M1 D365 Commerce MCP, preview](https://learn.microsoft.com/en-us/dynamics365/commerce/commerce-mcp)

AI-assisted synthesis. Official documents were read; merchant/payment/fulfillment flows were not executed. Merchant, payment and customer-experience owners must review. Official icons identify actual products, not endorsement.
