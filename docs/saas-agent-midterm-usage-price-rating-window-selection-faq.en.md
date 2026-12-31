# SaaS expansion agents: “upgrade from today” does not define the usage-rating window

[中文](saas-agent-midterm-usage-price-rating-window-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/architecture.en.svg)

> Sources retrieved 2026-12-31–2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no subscription, usage event, invoice, access or collection was changed. Commercial metrics are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A customer-success agent proposes more seats or included usage halfway through a term. Before the customer accepts, explain whether the change affects **future service**, **already consumed but unbilled usage**, **allowance grants**, **new invoices** or **product access**.

The distinctive comparison:

- **Stripe flexible billing** documents metered charges using the price effective when usage was **reported**. Classic mode's documented price-switch behavior differs; do not silently migrate modes.[1]
- **Chargebee Usage-Based Billing** documents a mid-term metered-addon price change applying the new price to **all unbilled overage in the current term**, including earlier usage. That differs from switching a prepaid plan and its timestamp-scoped grants.[2]
- **Paddle usage beta** meter `rate` changes apply from the change forward without recalculating recorded usage. But that rate converts usage into balance units; it is **not the cash price of an overage invoice**. The beta does not bill overage.[3]

Thus “upgrade” is not a sufficiently precise tool operation or customer approval. Reuse the contracted billing system, with a controlled change proposal identifying the actual money/quota effect.

**Availability/update note**: Paddle usage billing is **early access (beta)**; sandbox is available, live access requires its waitlist, and top-ups have account-level enablement. Chargebee manual-metered and automated-metered migrations have different paths.[3][4] No same-day release on December 31 or January 1 was verified; current documentation and version/mode requirements are not new launch claims.

## 2. Business and architect Q&A

### Q1: Is a new metered price always prospective?

No. Chargebee's cited UBB scenario explicitly warns that changing a postpaid metered item's price mid-term reprices the term's unbilled usage at the new rate. A prepaid plan price change has a different proration/credit treatment and does not by itself reset its entitlement grant period.[2]

The agent should classify the request before choosing an API: change metered money price, switch prepaid plan, change quantity, override an included quota, or add a top-up. Do not select the operation merely because each could make a dashboard allowance larger.

Stripe's flexible-mode comparison describes retaining usage at the price effective when reported, whereas its classic example bills only usage reported since the current price change.[1] Preserve factual occurrence/reporting times and price/item associations. Do not assume one timestamp definition across vendors, or manipulate usage reporting to make an offer match a promise.

### Q2: Does a larger allowance erase old overage or create paid seats?

Not universally. Chargebee distinguishes switching a plan from changing included entitlements. In its plan-switch scenario, the new grant covers usage in the new grant window; backdated usage is attributed by its actual usage timestamp. Its direct entitlement-override scenario instead applies the new quota from the current term's start and creates no invoice or credit note.[2] These differences must be shown before a concession is approved.

Paddle top-ups do **not** clear already recorded overage; they fund new usage. In the beta, remaining balance never goes negative, but additional usage is still recorded as overage and Paddle neither blocks service nor bills it. The application owns the access decision.[3]

Neither a usage allowance nor a billing quantity proves that named licensed seats were assigned or provisioned. The product entitlement service must read the actually applied approved change and synchronize authorized tenant/seat access under the contract.

### Q3: Can payment-gated upgrades guarantee no revenue or access leakage?

No blanket guarantee. Stripe pending-update invoices can include outstanding metered usage; the guide says expiry before payment discards that usage from subsequent invoicing. Removing a metered price has additional usage-loss behavior, with a documented flexible-mode qualification.[5] A safe upgrade design must therefore inspect usage exposure as well as preventing premature access.

Pending update, pending invoice item, paid invoice and applied subscription change are distinct. Stripe documents applied-change confirmation and a paused-subscription resumption exception to the usual payment gate.[5] Do not reduce all this to “paid means grant the upgrade.”

Bind authenticated tenant admin/customer approval to subscription/items, operation type, effective/reporting windows, existing unbilled usage, quota effect, payable amount/currency and intended access. Finance approval is additionally needed for retroactive concessions, write-offs or new collection. The agent proposes; billing and entitlement adapters execute narrowly scoped operations. After an uncertain response, reconcile original subscription, invoice and grant records before repeating changes or charges.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Customer asks to upgrade mid-term] --> B{Actual commercial operation}
    B -->|Money price| C[Verify rating window and existing unbilled usage]
    B -->|Plan or quantity| D[Verify grants proration and current item scope]
    B -->|Quota override| E[Verify retroactive allowance and concession authority]
    B -->|Top-up| F[Verify new-usage grant and payment state]
    C --> G[Explain existing usage and future obligations]
    D --> G
    E --> G
    F --> G
    G --> H[Customer and authorized finance approval]
    H --> I[Apply supported change and reconcile billing/access separately]
```

```mermaid
flowchart LR
    U[Tenant admin and CSM] --> A[Agent expansion proposal]
    A --> C[Control plane<br/>Operation Rating window Unbilled exposure Quota Approval]
    C --> S[Stripe<br/>Mode Reported-price attribution Pending update]
    C --> B[Chargebee UBB<br/>Term repricing versus grant changes]
    C --> P[Paddle usage beta<br/>Unit drawdown and top-up grants]
    S --> L[Data plane<br/>Usage facts Grants Rated amounts Invoices Payments]
    B --> L
    P --> L
    L --> E[Contract-aware product access and licensed seats]
    L --> R[Finance reconciliation and customer explanation]
    E --> R
    R --> C
```

```mermaid
sequenceDiagram
    participant U as Authorized customer
    participant A as CSM agent
    participant C as Commercial control
    participant B as Billing provider
    participant E as Product entitlement
    U->>A: Upgrade from today
    A->>C: Structured operation proposal
    C->>B: Read mode items unbilled usage grants and invoice state
    B-->>C: Current rating and entitlement facts
    C-->>U: Existing-usage effect future price quota and collection
    U->>C: Approve exact supported change
    C->>C: Check finance concession and collection authority
    C->>B: Execute original bounded operation
    C->>B: Read applied change invoice and grant outcome
    C->>E: Synchronize only contract-authorized applied access
    E-->>C: Actual provisioning evidence
    C-->>U: Billing quota payment and access separately
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Stripe flexible Billing | Existing Stripe usage estate; retain price attribution and mode | Reported-time pricing; pending update can expose usage on expiry; migration cannot be reversed to classic | Billing/Payments, own product access and usage fact ledger | Billing/processing contract, event/rating operations, reconciliation and exceptions |
| Stripe classic existing estate | Keep validated existing behavior where appropriate | Price switching differs; do not assume flexible usage preservation | Explicit mode/version; migration requires review | Existing operation plus migration analysis, not assumed free equivalence |
| Chargebee UBB | Hybrid prepaid plan and postpaid overage with explicit grants | Metered price can reprice whole unbilled term; quota override and plan switch differ | Live enablement/metered migration prerequisites; billing and entitlement configuration | Contracted Billing/UBB, usage processing, support-enabled functions and finance review |
| Paddle usage early access | Prepaid allowances and admitted beta top-ups | No beta overage billing, no automatic service block, no prorated plan changes; meter rate is not money price | Sandbox/live waitlist and account enablement; app enforces access | Platform/transaction contract, balance/event integration and human handling |
| CSM agent + controlled billing/product adapters | Cross-system business explanation | Team owns tenant scope, operation classification, approval and unknown-result recovery | Do not expose broad billing secrets to the model | Models, adapter/state/telemetry, product sync and operations |

No uniform `official_list_price` was verified. Vendor tutorial plan amounts are examples, not current platform fees or an offer to this customer.

## 5. Measurement plan and visual study

Planned cases: pre-change unbilled overage; same phrase mapped to price change versus quota override; late factual usage attribution; a pending upgrade expiring unpaid; Paddle top-up after depletion; and an applied billing change with failed provisioning.

| Measure | Value | Evidence class |
|---|---|---|
| Retroactive pricing surprises / lost billable usage | `null` | `not_measured` |
| Collected expansion revenue, retention, P95 | `null` | `not_measured` |
| Uniform per-change vendor fee | Unverified | Not `official_list_price` |
| Cases and operating budgets | Architectural | `synthetic` |

`C_change = model/proposal + provider/rating integration + usage/grant reconciliation + product sync + authorized exceptions`. Track sold seats, granted quota, rated overage, invoice amount and collected cash independently; an accepted upgrade is not realized revenue.

[Interactive H5](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/index.en.html). Synthetic controls authorize no real quota, invoice, charge or seat assignment.

## 6. Commercial launch checklist

- [ ] Classify price change, plan/quantity change, quota override and top-up separately.
- [ ] Read actual provider, billing mode, tenant/customer and item scope.
- [ ] Preserve factual usage occurrence/reporting times and price attribution.
- [ ] Explain which already consumed unbilled usage will be repriced or offset.
- [ ] Distinguish money price from a Paddle unit drawdown rate.
- [ ] Verify Chargebee grant windows and retroactive override effect.
- [ ] Account for Stripe pending-update expiry/removal usage exposure.
- [ ] Verify beta/live/contract and migration prerequisites without silent mode changes.
- [ ] Do not promise Paddle beta overage collection or automatic runtime blocking.
- [ ] Obtain explicit customer and relevant finance approval.
- [ ] Verify applied billing, grants, invoices/payment and product provisioning separately.
- [ ] Reconcile original outcomes before retrying changes or collection.

### Official evidence

1. [Stripe classic/flexible mode comparison](https://docs.stripe.com/billing/subscriptions/billing-mode/compare)
2. [Chargebee UBB mid-term change scenarios](https://www.chargebee.com/docs/billing/2.0/usage-based-billing/mid-term-subscription-changes-ubb)
3. [Paddle usage billing and early-access boundaries](https://developer.paddle.com/build/usage-based-billing/)
4. [Chargebee UBB enablement and migration FAQ](https://www.chargebee.com/docs/billing/2.0/usage-based-billing/usage-based-billing-faqs)
5. [Stripe pending updates, especially metered items](https://docs.stripe.com/billing/subscriptions/pending-updates)

AI-assisted synthesis. No usage-rating test or commercial API execution. Chargebee's page has illustrative examples; no example amounts or inconsistent example dates are used as contractual rules. Finance, billing and product-access owners must review.
