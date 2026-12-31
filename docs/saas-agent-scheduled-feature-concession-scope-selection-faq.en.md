# SaaS retention agents: a dated subscription concession is not a customer-wide promotion

[中文](saas-agent-scheduled-feature-concession-scope-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no concession, product, subscription, schedule, access or payment was changed. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: A retention agent proposes a temporary premium-reporting concession for **one** SaaS subscription. It must not turn a narrowly approved benefit into a permanent item-price override or a promotion covering the customer's other subscriptions.

- **Chargebee** supports dated subscription-level overrides for **non-metered** features. Item-price overrides are a different layer with **no start/expiry dates**.[1][2][3]
- **Stigg promotional entitlements** are customer-scoped; the calculation guide explicitly says they affect **all that customer's subscriptions**. A customer-targeted grant is not automatically one-subscription-targeted.[4][5]
- **Recurly** documents recurring plan/item **grantors**, not an equivalent dated private override in the cited guide. Changes to entitlement definitions/assignments are immediately reflected in subsequent API calls; don't treat that catalog operation as a scoped retention concession.[6]

Choose native dated overrides when the contract requires exactly one subscription and period. Customer-wide promotions fit only when their broader reach is approved. A new paid add-on, trial or discount is another commercial action, not an interchangeable way to fulfill the request.

**Availability/update**: Current Recurly documentation, updated **June 9, 2026**, says Entitlements is not included in Starter/Pro; confirm the actual contract. Verify Chargebee/Stigg site/product capabilities rather than assume universal inclusion. No January 1 same-day release or production behavior was verified.

This topic is **concession scope, schedule and override precedence**, not recovery after an already-paid renewal, Stripe entitlement summaries, tenant-seat-RBAC or feature-flag troubleshooting.

## 2. Business and architect Q&A

### Q1: Which Chargebee change actually has an expiry?

For **non-metered** features, a whole-subscription override can be permanent or limited, with scheduled start/end dates. Draft features cannot have scheduled overrides; start must precede expiry and cannot equal it.[1][3]

Item-price overrides can customize a specific subscription's plan/add-on values, but **do not support start or expiry dates**. For metered included usage, the relevant subscription item-price path is used; whole-subscription scheduled overrides are not supported.[2][3]

Therefore an agent cannot promise “temporary” merely because it wrote a value into any object labeled override. It must bind the native override layer, affected subscription, feature kind and actual period before asking for approval.

The cited Chargebee UI changes a schedule by removing and recreating it; it does not document a universal atomic edit. Preserve the old and proposed schedules and obtain approval for the real supported operation rather than claiming an interruption-free replacement.[3]

### Q2: Does expiry restore the catalog value captured when the agent made the offer?

Not when another current override applies. Chargebee gives active subscription-level non-metered overrides precedence over item-price overrides. When the former is removed, an existing **most recent item-price override** becomes effective—not the old global catalog default.[2]

This matters if account management renegotiates the underlying subscription while the concession runs. The agent should commit to removing the specified temporary concession, not to overwriting all later commercial rights with an old snapshot.

Chargebee states non-metered entitlements themselves do not affect invoices; the application's access enforcement remains separate.[1] Concession authority is not discount, collection, refund or subscription-cancellation authority.

At expiry, verify the targeted schedule/override and resulting effective level. Do not blindly write zero, delete the feature globally, or cancel the subscription to end one benefit.

### Q3: Can the agent use the same concession adapter for Stigg or Recurly?

Not without translating scope and business effect. Stigg allows preset/custom-period or lifetime promotional entitlements for a customer, with customer-visible settings. Its calculation guide says the promotion affects all the customer's subscriptions and takes the more generous entitlement across relevant sources.[4][5] A lower promotion does not serve as a restrictive cap.

If the approval covers only one subscription, stop before a customer-wide promotional grant unless the provider's actual scoped model has been verified or the approval legitimately expands. Do not create a new customer identity simply to evade that boundary.

Recurly links entitlements to recurring Plan/Item grantors. Its current guide documents immediate definition/assignment updates and permanent immediate deletion, with a specific Starter/Pro exclusion.[6] The cited model does not establish a dated customer-private promotion equivalent. Choose a separately reviewed supported commercial design; don't invent a date field or use entitlement deletion as a single-concession expiry.

Read the actual native concession receipt and period, then verify the approved benefit and expiry. A successful retention conversation or accepted API request is not a claim that a customer renewed, money was collected or all business obligations changed.

## 3. Decision and concession architecture

```mermaid
flowchart TD
    A[Agent proposes temporary feature benefit] --> B[Bind one subscription feature period and approver]
    B --> C{Native grant model}
    C -->|Chargebee non-metered| D[Dated subscription override]
    C -->|Chargebee item-price| E[No dates; not the same temporary operation]
    C -->|Stigg promotion| F[Customer-wide reach requires broader approval]
    C -->|Recurly grantor| G[Catalog linkage not documented private dated grant]
    D --> H[Approve exact scope and real supported schedule action]
    E --> H
    F --> H
    G --> H
    H --> I[Authorized limited change and native receipt]
    I --> J[Expiry removes target concession then reads current effective level]
```

```mermaid
flowchart LR
    U[Customer and retention staff] --> A[Concession proposal]
    A --> C[Control plane<br/>Customer Subscription Feature Period Approval]
    C --> B[Chargebee<br/>Non-metered schedule and underlying overrides]
    C --> S[Stigg<br/>Customer promotional scope and generous calculation]
    C --> R[Recurly<br/>Plan or Item grantor design]
    B --> D[Concession data plane<br/>Exact native change and effective period]
    S --> D
    R --> D
    D --> P[Approved feature benefit]
    D --> E[Targeted expiry and current-level readback]
    E --> L[Commercial concession audit]
    P --> L
```

```mermaid
sequenceDiagram
    participant U as Customer
    participant A as Retention agent
    participant H as Commercial owner
    participant B as Native concession system
    U->>A: Temporary reporting for this subscription
    A->>B: Read feature kind scope and current override layers
    A->>H: Exact native target start expiry and remaining rights
    H-->>A: Approve limited operation or broader reach explicitly
    A->>B: Supported authorized concession only
    B-->>A: Actual override/promotion and effective dates
    A-->>U: Confirm native scope without claiming renewal/payment
    A->>B: At expiry read target concession and current underlying level
    B-->>A: Remaining effective benefit
    A-->>H: Expiry receipt and unresolved commercial exceptions
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Chargebee non-metered subscription override | One-subscription feature concession with dates | Feature status, schedule replacement and latest underlying override | Approved subscription scope; actual site capability | Contract, approval/scheduling, effective-period and expiry review |
| Chargebee item-price override | Individual subscription item values / metered included usage | No native start/expiry dates; wrong layer for timed whole-subscription benefit | Item-price and subscription configuration | Configuration, recalculation and exception operation |
| Stigg customer promotion | Time-limited or lifetime customer-wide benefit | Reaches all customer subscriptions; generous calculation is not a cap | Dedicated entitlement service, not a substitute billing ledger | Contract, scope approval, promotion and expiry operation |
| Recurly recurring grantors | Product/plan-driven feature packaging | Not equivalent private dated override in cited guide; global deletion immediate | Current Entitlements plan eligibility and approved recurring-product design | Contract, catalog change control and supported concession design |

No uniform `official_list_price`, retention lift or expiry SLA was verified. Budget real concession operations, not just model messages.

## 5. Measurement plan and visual study

Planned cases: scheduled non-metered benefit; item-price override mistaken for a dated grant; Draft feature; schedule replacement; underlying negotiated value changes; promotion requested for one of several subscriptions; lifetime selected accidentally; and concession expiry without subscription cancellation.

| Measure | Value | Evidence class |
|---|---|---|
| Exact subscription/customer reach and approved dates | `null` | `not_measured` |
| Correct expiry/underlying level and P95 | `null` | `not_measured` |
| Universal per-concession charge | Unverified | Not `official_list_price` |
| Offer/schedule cases and budgets | Architectural | `synthetic` |

`C_concession = model/proposal + scope approval + native schedule/promotion + expiry review + exception recovery`. No renewal uplift or actual access restoration was measured.

[Interactive H5](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind customer and intended subscription before proposing a grant.
- [ ] Approve feature kind, native layer, exact period and expiry.
- [ ] Keep Chargebee non-metered schedules separate from item-price values.
- [ ] Verify feature is eligible and schedule dates are valid.
- [ ] Treat schedule removal/recreation as the actual supported operation.
- [ ] Record current underlying overrides, not only catalog defaults.
- [ ] At expiry remove only the approved concession and re-read current level.
- [ ] Do not cancel a subscription to end one feature concession.
- [ ] Validate Stigg all-subscription scope and lifetime selection.
- [ ] A promotion must not be used as an unverified restrictive cap.
- [ ] Verify Recurly plan/grantor model; do not invent a private date field.
- [ ] Keep concession, price, renewal, payment and refund authority separate.

### Official evidence

1. [Chargebee subscription-level non-metered entitlements](https://www.chargebee.com/docs/billing/2.0/entitlements/subscription-entitlements)
2. [Chargebee item-price overrides: precedence and no dates](https://www.chargebee.com/docs/billing/2.0/entitlements/item-price-entitlements-overrides)
3. [Chargebee scheduled override restrictions and replacement](https://www.chargebee.com/docs/billing/2.0/entitlements/scheduling-entitlements-overrides)
4. [Stigg customer promotions, custom periods and lifetime](https://docs.stigg.io/documentation/managing-customers-and-subscriptions/customers/managing-customers-promotional-entitlements.md)
5. [Stigg calculation and all-subscription promotional scope](https://docs.stigg.io/documentation/managing-customers-and-subscriptions/entitlements/entitlement-calculation)
6. [Recurly current grantor model and plan eligibility](https://docs.recurly.com/recurly-subscriptions/docs/entitlements)

AI-assisted synthesis. No real concession, expiry or renewal was executed; product and commercial owners must validate deployed contracts and scopes.
