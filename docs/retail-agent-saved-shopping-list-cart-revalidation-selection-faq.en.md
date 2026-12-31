# Saved-list shopping agents: enriched wishlist prices are not necessarily the buyer's cart prices

[中文](retail-agent-saved-shopping-list-cart-revalidation-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no wishlist, customer association, cart, shared email or purchase was changed. Commercial metrics remain `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A shopper asks an agent to save a repeat-purchase plan, then later put the chosen products into a cart. Saving interest, associating a list with an account, sharing it and buying its contents are distinct permissions and business outcomes.

The concrete commercetools boundary: Shopping List entries hold product/variant references rather than full cart snapshots. Expanding variant data returns base prices and **does not automatically select the price for customer group, currency or country**.[1][2] An agent cannot quote that enriched list total as the shopper's current checkout amount.

- **commercetools**: Use owner/Store-scoped lists with version-aware updates, then current contextual product/cart evaluation.[1][2][3]
- **Adobe Commerce storefront drop-in**: Guest `wishlistId` can be a local reserved key, while authenticated IDs are server list IDs. `options.scope` is a UI event channel, **not an authorization scope**.[4]
- **Adobe Commerce GraphQL**: Moving wishlist items to cart requires a customer token and can encounter stock, salability or product-not-found errors.[5]

**Update/availability note**: Adobe's wish-list configuration guide is dated October 27, 2026 and marks multiple wishlists/public-search features as Adobe Commerce-only.[6] The cited drop-in and GraphQL paths must be validated against the actual store/edition/configuration; a function reference is not universal availability. No January 1 same-day release was verified.

## 2. Business and architect Q&A

### Q1: What exactly did the agent save?

commercetools lists distinguish catalog-backed `lineItems` from free-text `textLineItems`, such as installation notes. Do not silently turn a note into a priced service or infer SKU/variant choices from prose. Preserve exact selected variant/options, quantity, list owner and business/Store context.[1]

Its list lookup guide emphasizes filtering by the current customer or anonymous session, with Store context where applicable. These query filters are not a replacement for backend authorization; bind them from the authenticated/session context, not arbitrary model-supplied owner IDs.[2]

Updates use current list `version` and can return conflict when another process changed it. Re-read and reconcile rather than overwriting the shopper's latest changes. Guest-to-account association/merge needs an explicit strategy if both lists exist; the guide describes merge, delete or user choice, not a universal automatic merge policy.[3]

### Q2: Does a successful wishlist add mean stock is held and the selected list is visible everywhere?

No such reservation or purchase receipt is established by these save APIs. Adobe's drop-in distinguishes guest browser persistence from authenticated server lists. A local list key is not a transferable authenticated list ID, and a persisted guest list does not prove cross-device account ownership.[4]

The drop-in's `options.scope` controls which matching UI container refreshes. When targeting a specific wishlist, the active-list event is not emitted in the same way as an active-list update.[4] Neither an event-channel string nor a UI success indicator proves that the intended owner/list was changed. Read the actual targeted list.

Public visibility is another choice, not the default implication of “save this.” Adobe documents public wish-list search and that another customer's purchase does **not** remove the item from the original public wishlist.[6] A list's remaining entries are therefore not a reliable paid-order or duplicate-purchase ledger.

### Q3: How should the agent turn the saved plan into a current purchase?

Revalidate current product/variant/options, quantity, availability and contextual price. commercetools' enrichment guide distinguishes base-price expansion from GraphQL/Product Projection approaches with explicit price selection; merchant cart/checkout remains the final commercial context.[2]

Adobe's `addWishlistItemsToCart` is a customer-token operation, not a list-display function. Inspect returned status/errors and the actual cart; documented errors include `INSUFFICIENT_STOCK`, `NOT_SALABLE` and `PRODUCT_NOT_FOUND`.[5] Do not replace unavailable products or silently reduce quantities without the buyer's permitted substitution policy.

Explain current cart versus saved intent, including unknown costs and differences. Obtain current buyer confirmation before merchant checkout/payment. List edit/sharing consent does not authorize payment, and add-to-cart success does not prove an order. After uncertainty, read the original cart/list before retrying or adding duplicates.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Agent handles saved shopping plan] --> B{User intent}
    B -->|Save or edit| C[Verify owner list identity exact variants and version]
    B -->|Share| D[Separate visibility and recipient consent]
    B -->|Buy selected items| E[Read current intended list and selected scope]
    C --> F[List persistence receipt only]
    E --> G[Current product price stock and cart validation]
    G --> H{Differences or unavailable items}
    H -->|Yes| I[Explain and request permitted buyer choices]
    H -->|No or confirmed| J[Current cart confirmation and merchant checkout]
    I --> J
    J --> K[Separate payment and order receipts]
```

```mermaid
flowchart LR
    U[Shopper intent] --> A[Agent save or purchase proposal]
    A --> C[Control plane<br/>Customer or guest Store List Variant Consent]
    C --> T[commercetools<br/>References Version Price selection]
    C --> D[Adobe drop-in<br/>Guest storage or authenticated list]
    T --> L[Data plane<br/>Saved-list state]
    D --> L
    L --> V[Current product and cart evaluation]
    V --> B[Buyer confirms actual cart]
    B --> M[Merchant checkout]
    M --> R[Independent order and payment evidence]
    R --> C
```

```mermaid
sequenceDiagram
    participant U as Shopper
    participant A as Shopping agent
    participant C as Merchant control
    participant L as List service
    participant P as Product and cart
    participant O as Checkout
    U->>A: Buy selected saved items
    A->>C: Exact list and selection
    C->>L: Verify current owner Store and list state
    L-->>C: Variant references options quantities and notes
    C->>P: Revalidate actual product and contextual cart
    P-->>C: Current prices availability or item errors
    C-->>U: Current cart and differences
    U->>C: Confirm current permitted scope
    C->>O: Merchant checkout handoff
    O-->>C: Separate payment/order outcome
    C-->>U: Saved-list and purchase results distinguished
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| commercetools Shopping Lists | Headless saved/repeat-order plans; product references and notes | Owner/Store scope, versions and list cleanup; expanded base prices lack contextual selection | Project/store/business context and existing product/cart APIs | Contracted commerce scope, list/product/cart requests, state and review |
| Adobe storefront Wishlist drop-in | Existing drop-in storefront; guest/local and account experience | Local keys versus server IDs; UI event scope is not authorization | Store configuration, actual edition and multiple-list enablement | Storefront integration, browser/server state, product lookups and support |
| Adobe GraphQL wishlist-to-cart | Authenticated saved-list purchase path | Requires customer token; stock/salability/product errors; cart readback | Cloud Service versus on-prem/cloud reference differences | Commerce contract, cart operations, error handling and checkout |
| Custom agent + merchant list/cart adapters | Multi-channel continuity with explicit saved intent | Team owns principal binding, merge policy, substitutions and uncertain-result recovery | Do not implement an invented LLM price/inventory engine | Models, adapters, state/observability, exception handling and humans |

No numerical vendor fee or uniform `official_list_price` was verified. Saved-list activity, prepared carts and paid orders are different operating/business denominators.

## 5. Measurement plan and visual study

Planned cases: base price differs from customer-group price; guest/local key reused after login; concurrent list edit; note mistaken for product; stock/salability failure; targeted-list UI event mismatch; and public-list purchase without source-list removal.

| Measure | Value | Evidence class |
|---|---|---|
| Correct owner/list/variant and contextual cart | `null` | `not_measured` |
| Paid conversion, duplicate additions, P95 | `null` | `not_measured` |
| Uniform per-saved-list purchase cost | Unverified | Not `official_list_price` |
| Cases and operating budgets | Architectural | `synthetic` |

`C_plan = model/list operation + product enrichment + current cart evaluation + state/merge handling + checkout exceptions`. A wishlist add is neither a stock reservation nor measured purchase conversion.

[Interactive H5](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/saved-shopping-list-cart-revalidation/index.en.html).

## 6. Commercial launch checklist

- [ ] Distinguish save/edit, ownership/merge, share and purchase permissions.
- [ ] Bind actual customer/guest, Store and intended list from trusted context.
- [ ] Preserve exact variant/options and separate free-text notes.
- [ ] Handle list version conflicts without stale overwrites.
- [ ] Verify guest/local versus authenticated/server list semantics.
- [ ] Do not treat UI event channels or successful display as authorization.
- [ ] Treat public sharing as an explicit action and protect unrelated profile data.
- [ ] Recompute contextual product/cart prices rather than summing base expansion.
- [ ] Read actual stock/salability errors and current cart state.
- [ ] Obtain permitted substitutions/quantity changes rather than guessing.
- [ ] Confirm current checkout scope; list consent is not payment authority.
- [ ] Reconcile original list/cart after uncertainty and verify order/payment separately.

### Official evidence

1. [commercetools Shopping List structure and references](https://docs.commercetools.com/learning-implement-carts-and-shopping-lists/implement-shopping-lists/understand-the-shopping-list-api)
2. [commercetools lookup, enrichment and contextual-price boundary](https://docs.commercetools.com/learning-implement-carts-and-shopping-lists/implement-shopping-lists/find-and-manage-existing-shopping-lists)
3. [commercetools version-aware updates and guest transition](https://docs.commercetools.com/learning-implement-carts-and-shopping-lists/implement-shopping-lists/update-shopping-lists)
4. [Adobe drop-in Wishlist Functions](https://experienceleague.adobe.com/en/tools/commerce-storefront/dropins/wishlist/functions/)
5. [Adobe customer-token wishlist-to-cart and item errors](https://developer.adobe.com/commerce/webapi/graphql/schema/wishlist/mutations/add-items-to-cart)
6. [Adobe wish-list edition/configuration and public-list behavior](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/shopper-tools/wish-lists/wishlist-configuration)

AI-assisted synthesis. No real list/customer/cart API was used and no reserved inventory or price was verified. Merchant identity, catalog and checkout owners must review target behavior.
