# Subscription shopping: a selling plan on a draft is not authority to complete an order

[中文](retail-subscription-draft-selling-plan-checkout-selection-faq.md) · [Seven cards](../reports/2026-12-31-commerce-peer/subscription-draft-checkout/index.en.html) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2026-12-31 BJT. For replenishment subscriptions and assisted subscription sales. Cases are `synthetic`; outcomes are `not_measured`; no merchant, email or payment API was called. This is architecture readiness, not a model benchmark.

## 📌 Executive selection

**Keep Shopify checkout when Shopify already owns the products, selling plans and fulfillment.** Let the agent explain and propose; a subscription draft is not payment authority. API `2027-01` adds `DraftOrderLineItemInput.sellingPlanId`, but `draftOrderComplete` on a draft containing a selling-plan line explicitly returns a user error and creates no order.[S1]

This enables assisted preparation followed by buyer review and checkout, not silent conversion of arbitrary orders into recurring charges. Supported: recurring and prepaid subscriptions. Unsupported in this feature: B2B drafts, custom items, selling-plan line price overrides, and fixed-billing plans such as pre-orders and try-before-you-buy.[S1]

**Year-boundary caution**: the retrieved release notes still say `Release candidate`, with stability dated 2027-01-01. The individual announcement separately lists `effectiveAt=2027-01-01T12:00:00-05:00`. Midnight in Beijing does not establish production availability for every shop. Pin the version and verify actual shop capabilities and errors before rollout.[S1][S2]

## 🎯 Q&A: what may the seller prepare, and what must the buyer confirm?

### Q1: Why does a saved draft not establish delivery or renewal authority?

Saving proves acceptance of that draft request, not buyer agreement to cadence, total, prepaid coverage, address, cancellation terms or actual payment. A proposed application state machine is `PROPOSED → CALCULATED → DRAFT_SAVED → CHECKOUT_SENT → CUSTOMER_CHECKOUT → VERIFIED`; these are not Shopify enum values.

`draftOrderInvoiceSend` sends an invoice email with a secure checkout link. It requires `write_draft_orders` and the relevant user permission. `invoiceSentAt` and `invoiceUrl` establish handoff, not receipt of funds. Repeated sends are themselves business side effects requiring duplicate control.[S3]

### Q2: May the model substitute a subscription or cadence to preserve a discount?

No. Display and bind the variant, selling plan, quantity, currency, initial and subsequent prices/cadence, and prepaid delivery meaning. Recalculate, read back `sellingPlanApplication`, and show the buyer the changed proposal. Business systems, not generated prose, determine prices and availability.

Storefront `price` differs from `perDeliveryPrice`: for a multi-delivery prepaid plan, do not present a per-delivery price as the amount due now. Do not implement an unsupported selling-plan line price override to honor an improvised discount.[S1][S4]

### Q3: Does headless commerce require moving billing to Stripe?

No. Shopify Storefront API retrieves selling-plan allocations and supports subscription lines through the cart workflow.[S4] Stripe Checkout + Billing is an alternative ownership model when the core business is independent SaaS recurring prices and service access rather than Shopify physical fulfillment.[S5]

**Do not dual-write recurring contracts.** A Stripe subscription does not establish a Shopify subscription contract, stock allocation or fulfillment order. A Shopify draft plan does not create a Stripe subscription. Explicitly map systems, deduplicate events and route exceptions; product identifiers and contract semantics are not interchangeable.

## 🧭 Decision, architecture and authorization diagrams

[Interactive cases and missing-aware budget calculator](../reports/2026-12-31-commerce-peer/study.html#subscription-draft-checkout) · [Standalone text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/subscription-draft-checkout/architecture.svg). Inputs are assumptions, not official prices or measured results.

These are architectural recommendations, not automatic platform routing guarantees.

```mermaid
flowchart TD
    A["Subscription proposal"] --> B{"Authoritative commerce system?"}
    B -->|Shopify physical subscription| C{"Fits native draft restrictions?"}
    C -->|DTC variant + recurring/prepaid| D["Calculate/save draft → buyer checkout"]
    C -->|B2B/custom/unsupported plan| E["Reject this path; choose a supported workflow"]
    B -->|Shopify headless storefront| F["Allocations + cart → Shopify checkout"]
    B -->|Independent SaaS billing| G["Stripe Checkout/Billing → service access projection"]
```

```mermaid
flowchart LR
    U["Buyer / support"] --> M["Agent: explanation and proposal"]
    M --> P["Control plane: identity / eligibility / revision / send authority"]
    P --> D["Shopify Admin: calculation and draft"]
    P --> H["Shopify Storefront: product and cart"]
    D --> C["Shopify checkout: buyer review and payment"]
    H --> C
    C --> R["Authoritative readback + webhook inbox"]
    R --> F["Fulfillment / subscription service / exceptions"]
    S["Alternative: Stripe Checkout / Billing"] --> T["Separate subscription and access ledger"]
```

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant G as Business control plane
    participant S as Shopify
    B->>A: Request replenishment, not yet purchase approval
    A->>G: Variant, plan, quantity and proposal revision
    G->>S: Calculate/create; inspect plan application and userErrors
    S-->>G: Draft and calculation, not payment evidence
    G-->>B: Show initial/renewal terms; confirm email handoff
    G->>S: draftOrderInvoiceSend with application duplicate control
    S-->>B: Checkout link
    B->>S: Review and complete supported checkout
    S-->>G: Commerce event
    G->>S: Read actual order/subscription/financial IDs and results
    G-->>A: Verified status; reconcile unknown outcomes
```

## 📊 Selection matrix

| Path | Fit / ecosystem | Integration and operation | Risk boundary | Fees / API cost |
|---|---|---|---|---|
| Shopify Admin draft → checkout | Assisted DTC recurring/prepaid physical subscriptions | Reuse catalog; add eligibility, handoff, send deduplication and readback | Unsupported B2B/custom/override combinations; no backend complete | Numeric prices unverified, `not_measured`; app and payment contracts separate |
| Shopify Storefront cart → checkout | Custom shopping UI retaining Shopify commercial ownership | Selling-plan scope, allocations, cart lifecycle and context isolation | Discovery prices are not final checkout; disclose cadence and prepaid total | Numeric prices unverified; headless is not assumed cheaper |
| Stripe Checkout + Billing | Independent SaaS / recurring-price services | Products/prices, event processing and access synchronization | Does not automatically own Shopify physical subscriptions/stock; verify real contract and payment events | Payment/Billing/Tax/operations separate; numeric rates unverified |

Do not treat vendor documentation's integration-effort score as measured project effort or imply a universal global processing fee.

## 🧪 Conversion, cost and seven-card report

Measure **correctly understood subscriptions** before optimizing checkout completion. Use deduplicated eligible buyer checkouts as a stated denominator; separately track draft-to-checkout handoff, actual payments, cadence-misunderstanding complaints and cancellations. Backfill refunds/disputes over a defined observation window. Model response success is not payment success.

`C_month = platform/app contract + payment/billing fees + agent usage + amortized draft/cart integration + email/event operations + exception handling`. `cost_per_verified_order = C_month / verified_orders`; missing or zero denominator means no calculation, not zero cost.

| Metric | Result | Provenance |
|---|---|---|
| Conversion lift / payment success / P95 latency | `not_measured` / JSON `null` | No production or sandbox execution |
| Cadence/currency/prepaid misunderstanding rate | `not_measured` | Requires labeled samples and control cohort |
| Capabilities and unsupported combinations | [S1]–[S5] | Official documentation, not business outcomes |
| Fees | `not_measured` | No verified numeric `official_list_price` in this round |

[Seven cards](../reports/2026-12-31-commerce-peer/subscription-draft-checkout/index.en.html) are rendered from neighboring `report.json`. Reversed recommendations, cadence changes, prepaid displays and repeated events are **planned, unexecuted tests**. No invented probability or latency bars.

**Capability watch**: verified the 2026-10-28 draft subscription announcement and the 2027-01 candidate restrictions. No evidence establishes a 2026-12-31 launch or highest daily popularity. Retrieval date is not launch date.

## 🛠️ Production review checklist

- [ ] Pin and verify API version, shop features, app scopes and actual user permissions.
- [ ] Distinguish recurring/prepaid from unsupported fixed-billing, B2B, custom items and overrides.
- [ ] Separately display/version initial total, per-delivery amount, later cadence/prices and cancellation terms.
- [ ] Establish draft, email, checkout, order, subscription and financial evidence separately.
- [ ] Deduplicate email/event effects; read back unknown outcomes before creating another draft or subscription.
- [ ] Keep payment credentials out of the agent; confidence never authorizes contract changes or renewal.
- [ ] Recalculate/reconfirm after changing plan, quantity or address; do not confuse prepaid totals.
- [ ] Execute invalid combinations, repeated callbacks and recovery only in an approved test shop; no unmeasured pass claims.

### Official sources

- [S1 · Selling plans on draft orders, 2026-10-28](https://shopify.dev/changelog/posts/add-selling-plans-to-draft-order-line-items-with-the-admin-graphql-api)
- [S2 · 2027-01 release notes](https://shopify.dev/changelog/release-notes/2027-01)
- [S3 · draftOrderInvoiceSend, pinned 2027-01](https://shopify.dev/docs/api/admin-graphql/2027-01/mutations/draftOrderInvoiceSend)
- [S4 · Storefront subscriptions, allocations and cart](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/products-collections/subscriptions)
- [S5 · Stripe hosted subscription Checkout](https://docs.stripe.com/payments/checkout/build-subscriptions.md?payment-ui=stripe-hosted&platform=web&ui=stripe-hosted)

Original architectural synthesis assisted by AI; accountable teams must review production product, compliance and contract decisions.
