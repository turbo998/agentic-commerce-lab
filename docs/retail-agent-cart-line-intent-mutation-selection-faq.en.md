# Shopping agents: the same variant can represent different buyer intents and changing cart-line IDs

[中文](retail-agent-cart-line-intent-mutation-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no cart, customization, uploaded artwork, price, checkout or payment was operated. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: A buyer adds two copies of the same product variant with different personalization, then asks an agent to change only one. Product/variant identity does not uniquely identify the intended cart line.

- **Shopify Ajax** can split the same variant into different lines because of properties/prices. Line keys can change with properties/discounts; variant-ID updates can target the first match.[1]
- **Shopify Checkout UI Cart Lines 2026-10** explicitly says line IDs are unstable and should be looked up immediately before mutation.[2] This is that extension surface's contract, not a blanket claim about every Shopify API.
- **BigCommerce Management Cart v3** changes variant/modifier selections with `product_options` plus `product_id`, not merely a different `variant_id`. It documents a cart `version` conflict guard.[3][4]

Choose a surface-specific agent adapter that preserves the buyer's logical line intent and reads the actual post-change cart. Do not normalize every change into “find SKU, overwrite fields, delete/re-add.”

**Qualification**: Shopify evidence is the current unversioned theme Ajax reference and pinned **Checkout UI Extensions 2026-10**. BigCommerce evidence is **REST Management Carts v3**. Actual store/extension target/plan/write permissions must be qualified; an API page does not establish entitlement for every merchant. No January 1 new release or live mutation was verified.

## 2. Business and architect Q&A

### Q1: Why isn't variant ID enough to change the requested item?

Shopify's Ajax guide allows multiple lines with the same variant when properties, prices or purchase context differ. Its `update.js` behavior updates the **first matching line** if the variant matches several lines. It recommends using the line key to target the intended existing line.[1]

That key is not permanent: properties and discount applications can change it. A numeric line position is also a current cart index, not a stable business reference. Re-read and match the actual current line, including the buyer-approved customization, rather than reusing a stale key or choosing an arbitrary match.

In the pinned Checkout UI API, the `CartLine.id` and bundle-component IDs may change after cart operations. Read current `lines` before `applyCartLinesChange`.[2] Do not confuse `merchandise.id` with the current cart-line ID or transplant this warning into unrelated API surfaces without verification.

The proposed controller keeps a local buyer-intent reference and maps it to current native lines. That reference is application bookkeeping, not a vendor-issued authorization or a substitute product identifier.

### Q2: Can the agent just send the one personalization property it changed?

Not with Ajax `change.js` property semantics: including `properties` **replaces the whole object**. Existing pairs are erased, and an empty object cannot simply clear a previously set object.[1]

Preserve legitimate out-of-scope properties through a controlled adapter, not model-generated guesses. A quantity-only request must not silently erase the approved personalization, upload reference or another app's required metadata.

File evidence is separate too. The current guide says adding a customized item can succeed while its file-property upload fails and returns `null`. Inspect the actual cart/property before retrying; “item added” is not “artwork attached,” and another add can duplicate the item.[1]

After changes, verify exact target, quantity, options/properties and current price. The Checkout UI line total is before order-level discounts, taxes and shipping, so summing it is not the final checkout payable total.[2]

### Q3: Can one generic update/replace operation work unchanged on BigCommerce?

No. Its v3 update reference requires `product_options` with `product_id` to change options/modifiers. Changing `variant_id` or sending creation-style `option_selections` does not change those selections. The documented options update keeps the existing line ID.[3][4]

Use the native `version` field for optimistic concurrency when applicable; conflicts require reading current state and reconciling the buyer's intent, not blindly overwriting another change.[3] Fresh reads alone are not a universal atomicity guarantee across platforms.

Be careful with apparently harmless fields: sending `list_price` is a **price override**, which by default affects V3 product-promotion eligibility. Do not echo a read object's price into a quantity-only write or let the model create a custom priced line to force a desired total.[3]

Deletion also differs. Ajax supports removing a line via zero quantity, while BigCommerce's update quantity must be positive and removing all lines invalidates/deletes the cart. Its supported options path need not delete and re-add the item.[1][3][4] Deleting the last line as a temporary “replace” step can destroy the current cart context.

The buyer/session and merchant tool credential must be scoped separately. Approve only requested cart edits; changed quote, checkout, an already-placed order and payment require their actual supported commercial workflow.

## 3. Decision and cart-integrity architecture

```mermaid
flowchart TD
    A[Agent asked to change only one customized item] --> B[Bind buyer cart and logical line intent]
    B --> C[Read current native lines and version]
    C --> D{Unique intended target}
    D -->|No| E[Clarify do not choose first matching SKU]
    D -->|Yes| F{Actual API surface}
    F -->|Shopify Ajax| G[Current key and whole-property semantics]
    F -->|Checkout UI| H[Current unstable line ID and target permission]
    F -->|BigCommerce v3| I[product_options/version and no accidental price override]
    G --> J[Authorized narrow mutation]
    H --> J
    I --> J
    J --> K[Read target properties asset and current total]
    K --> L[Confirm actual purchase terms before checkout/payment]
```

```mermaid
flowchart LR
    U[Buyer edit intent] --> A[Shopping agent proposal]
    A --> C[Control plane<br/>Buyer Cart Intended line Allowed fields Price authority]
    C --> S[Shopify Ajax<br/>Mutable keys and property replacement]
    C --> X[Checkout UI2026-10<br/>Current lines and allowed changes]
    C --> B[BigCommerce v3<br/>Options version and typed item updates]
    S --> M[Cart data plane<br/>Actual lines Options Properties Asset evidence]
    X --> M
    B --> M
    M --> Q[Current order-level pricing/shipping/tax]
    Q --> P[Separate buyer-approved checkout/payment]
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Shopping agent
    participant G as Surface-specific adapter
    participant C as Native cart
    U->>A: Change only this customized copy
    A->>G: Approved logical target and field change
    G->>C: Read current lines/version
    C-->>G: Current identifiers and actual customizations
    G-->>A: Clarify if target ambiguous
    G->>C: Supported narrow mutation if authorized
    C-->>G: Actual cart result, possibly changed IDs
    G->>C: Verify options/properties/assets and current quote
    A-->>U: Actual edit result and material purchase changes
    U-->>A: Separate checkout approval when needed
```

## 4. Platform/surface selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Shopify theme Ajax | Existing online-store customer session | Duplicate variant lines, mutable keys, property replacement and asset failure | Current Ajax reference; correct locale/session/store | Cart reads/writes, customization verification and recovery |
| Shopify Checkout UI 2026-10 | Qualified embedded checkout experience | Unstable line/component IDs; actual target mutation permissions | Extension version/target and store eligibility separately checked | Extension work, current-state reads and checkout exceptions |
| BigCommerce Management Carts v3 | Authorized server-side cart adapter | Option-write fields, version conflict, price override and last-line deletion | Actual store API account/channel/customer context | Integration, concurrency, pricing and options reconciliation |
| Proposed logical-intent controller | Consistent buyer intent across native mutations | Team owns ambiguity resolution and state mapping, not universal atomicity | Merchant APIs remain authority; no replacement SKU/price invention | Model/state, safe field mapping and cart/quote exception operation |

No uniform `official_list_price`, latency saving or wrong-item reduction was measured. Product identity, cart-line identity and purchase approval are different layers.

## 5. Measurement plan and visual study

Planned cases: same variant/different properties; key changes after discount; stale checkout line ID; omitted properties; item added/artwork missing; ignored variant-only change; version conflict; unintended price override; deleting the last line.

| Measure | Value | Evidence class |
|---|---|---|
| Correct intended line and preserved customization | `null` | `not_measured` |
| Wrong edits, duplicate adds, cart recovery and P95 | `null` | `not_measured` |
| Universal per-customized-cart-change cost | Unverified | Not `official_list_price` |
| Line/mutation cases and budgets | Architectural | `synthetic` |

`C_edit = model/intent + fresh native lookup + allowed-field mutation + asset/options/price verification + exception recovery`. Cart-edit success is not a paid-order receipt.

[Interactive H5](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/cart-line-intent-mutation/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind correct buyer/session/store/cart.
- [ ] Distinguish logical line intent, variant and native line IDs.
- [ ] Re-read mutable IDs/keys before the supported mutation.
- [ ] Clarify duplicate-variant ambiguity rather than choose first.
- [ ] Preserve the full authorized property object when replacement applies.
- [ ] Verify uploaded-asset evidence separately from item addition.
- [ ] Use BigCommerce product_options/version semantics.
- [ ] Do not echo unintended list_price overrides.
- [ ] Respect zero/removal and last-line cart lifecycle differences.
- [ ] Qualify extension target/store/write availability.
- [ ] Read actual options, attributes and full updated quote.
- [ ] Keep cart edits, order changes and payment approval separate.

### Official evidence

1. [Shopify Ajax keys, duplicate variants, properties and artwork outcomes](https://shopify.dev/docs/api/ajax/reference/cart)
2. [Checkout UI Cart Lines 2026-10 identifier/cost contract](https://shopify.dev/docs/api/checkout-ui-extensions/2026-10/target-apis/checkout-apis/cart-lines-api)
3. [BigCommerce v3 typed updates, options, price and version behavior](https://docs.bigcommerce.com/developer/api-reference/rest/admin/management/carts/items/update-cart-line-item)
4. [BigCommerce cart lab and last-line/options lifecycle](https://docs.bigcommerce.com/developer/learn/courses/checkout-orders-rest-api/checkout-labs/lab-cart)

AI-assisted synthesis. No real cart or buyer artwork was accessed; merchant engineering must validate its actual API surface, permissions and pricing behavior.
