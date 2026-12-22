# SaaS retention agents: does a negative preview promise cash back and an immediate entitlement change?

**Language**: English | [中文](saas-retention-change-preview-payment-entitlement-selection-faq.md)

**Shift**: 2026-12-22 · Round 4 · [Seven cards](../reports/2026-12-22-commerce-selection/subscription-previews/index.en.html)

## ① 📌 Executive selection summary

**A preview/estimate is a read operation explaining a proposal, not an invoice, refund, applied subscription change or delivered entitlement.** Explain due-now, next-bill, recurring amount, credit destination and effective date rather than displaying only a lower number.

| Existing platform | Prefer | Retain |
|---|---|---|
| Stripe Billing | Invoice preview and appropriate update/pending update | Matching proration time, unpaid prior invoices and applied-change confirmation |
| Paddle Billing | Immediate/next/recurring preview views | Complete items, proration mode and prevent/apply-on-failure behavior |
| Chargebee Product Catalog 2.0 | Update-subscription-for-items estimate | Immediate/next invoice, credit and unbilled distinctions; list replacement/effective timing |

All three vendors' official texts were readable. No real subscription, refund or entitlement was changed. Comparable verified platform pricing was not established; preview availability does not mean zero platform cost.

## ② 🎯 Business and architect Q&A

### Q1: Is a negative Stripe proration already refunded?

No. Negative prorations are not automatically refunded in cash; positive prorations need not be billed immediately by default. Preview invoices have not been created as payable/editable invoices and do not appear in invoice listings as created invoices.[S1][S2]

Use the same proration time basis and matching change parameters for preview and update. This does not freeze all state: recheck FX, tax details, concurrent changes and existing pending items. An invoice's total can include renewals, prior items and discounts; it is not necessarily the isolated downgrade delta.[S2]

Unpaid prior invoices need particular care. Stripe's default calculation assumes eventual payment and can credit unused higher-priced time not actually paid for. Documentation discusses disabling such proration and appropriately billing new charges, while warning of duplicate payment if the old invoice is later paid. Voiding receivables requires authorized accounting/collections policy, not an agent seeking a better-looking preview.[S1]

### Q2: Does a pending update or active subscription authorize upgraded access?

Not from one state alone. By default Stripe can apply updates even when the new invoice payment fails. Applicable `payment_behavior=pending_if_incomplete` updates can defer payment-requiring changes. This depends on `charge_automatically`, supported methods and invoice-generating updates; non-invoicing configuration changes are not universally held.[S3]

A populated `pending_update` is not always failure: payment may still be processing. Current documentation says Payment Records flows can separate invoice payment from applied changes; confirm `customer.subscription.pending_update_applied` or authoritative applied state before dependent business actions.[S3]

There is an explicit exception: a resume attempt moving a paused subscription to active/past_due can apply a matching pending update despite unsuccessful payment. Entitlement policy must address collections, intentional credit and resumption exceptions, not claim an unconditional pay-before-access guarantee. Schedule phase transitions may discard pending updates and void their invoices.

### Q3: Can identical item-update JSON be reused across vendors?

No. Paddle preview expects the **complete list of recurring items to retain**, not just the changed item. Its `immediate_transaction`, `next_transaction`, `recurring_transaction_details` and `update_summary` explain different amounts. Previewing a past_due subscription is generally prohibited, with the documented exception of removing a scheduled change.[S4]

For applicable immediately billed changes, Paddle defaults `on_payment_failure` to `prevent_change`. Explicit `apply_change` can apply the change despite failure, leave the subscription active and mark the transaction past_due. Active therefore does not prove collection. The official changelog is under 2023, not a new launch tonight.[S5]

Chargebee PC2 estimates separately expose subscription, immediate/next invoice, credit-note and unbilled-charge estimates. Unbilled with `invoice_immediately=false` does not mean free. `replace_items_list=false` is not full replacement; true replaces with the provided list. Effective timing can be immediately, end_of_term or specific_date. The estimate executes none of these changes.[S6]

## ③ 🧭 Visual architecture

**Decision tree: distinguish less due now, cheaper renewal and cash reimbursement.**

```mermaid
flowchart TD
    A["Downgrade/retention request"] --> B["Original subscription/contract/unpaid bills/access"]
    B --> C{"Intended effective and funds outcome?"}
    C -->|Immediately| D["Preview now/next/recurring/credits"]
    C -->|Period end| E["Preview future change and unchanged current period"]
    C -->|Cash refund| F["Separate eligibility/original payment verification"]
    D --> G["Explain delta/date/credit versus refund"]
    E --> G
    F --> G
    G --> H["Customer confirmation and business authority"]
    H --> I["Native update; read invoice/payment/applied facts"]
    I --> J["Synchronize access and CRM from actual outcomes"]
```

**Architecture: separate preview, accounting and product delivery.**

```mermaid
flowchart LR
    Agent["Retention agent explanation/proposal"] --> Request["Tenant/subscription/items/effective date"]
    Original["Contract/paid history/current items/version"] --> Preview["Stripe/Paddle/Chargebee preview"]
    Request --> Preview
    Preview --> Explain["Now/next/recurring/credit/tax/currency"]
    Explain --> Consent["Customer confirmation + discount/refund authority"]
    Consent --> Recheck["Recheck original state and approved scope"]
    Recheck --> Execute["Native change/eligible pending policy"]
    Execute --> Billing["Invoice/payment/credit/unbilled facts"]
    Execute --> Applied["Actually applied subscription state"]
    Billing --> Policy["Payment/credit/collections/resumption access policy"]
    Applied --> Policy
    Policy --> Entitlement["Idempotent access/CRM synchronization"]
```

**Sequence: successful submission does not prematurely grant access.**

```mermaid
sequenceDiagram
    participant Customer
    participant Agent
    participant Billing
    participant Gate as Business controls
    participant Product as Entitlement service
    Customer->>Agent: Downgrade/retention request
    Agent->>Billing: Authorized read-only preview and original-bill checks
    Billing-->>Agent: Now/next/recurring amounts and credit estimates
    Agent-->>Customer: Explain timing, unpaid bills and non-cash credits
    Customer->>Gate: Confirm defined proposal
    Gate->>Billing: Apply native item semantics and approved parameters
    Billing-->>Gate: Invoice/payment/pending/applied facts
    alt Awaiting payment/not applied/conflict
        Gate-->>Customer: Actual pending action, not completed
    else Entitlement policy satisfied
        Gate->>Product: Idempotent approved access delta
        Product-->>Gate: Read back original result
        Gate-->>Customer: Confirm billing and product outcomes separately
    end
```

## ④ 📊 Platform selection matrix

| Route | Fit/ecosystem | Integration effort | Accounting/risk boundary | Costs |
|---|---|---|---|---|
| Stripe preview/native update | Existing Billing and controlled server-side lifecycle | Matching parameters/time, items, mode/version, original bills/events | Preview is not invoice; credit is not cash; unpaid history matters | Billing/Payments/tax/review depend on contract/market; `not_measured` |
| Eligible Stripe pending updates | Defer certain payment-requiring upgrades | Collection/method support, expiry/events and resumption exceptions | Pending is not failure; paid/applied may differ; documented resume exception | Not a free idempotency or entitlement system |
| Paddle preview/update | Existing Paddle with three-amount change UI | Complete items, proration, transactions and failure modes | Active is not collected; prevent/apply differ; past_due restrictions | No invented per-call price or complete commercial comparison |
| Chargebee PC2 estimates | Existing item-price/credit/unbilled accounting | PC2 model, timing, replacement and actual-update correlation | Estimate is not execution; unbilled is not free; estimated credit is not refund | Licensing/integration/finance operations unmeasured |

This is not a full equivalence comparison of the vendors' commercial/tax services. Reuse an existing contracted platform where appropriate; assess market, payment and tax responsibility separately.

## ⑤ 🧪 Retention, cost and seven-card report

**Synthetic illustration:** same currency, paid original period, half remaining, old plan 100.00 and new plan 60.00, excluding tax, discounts and rounding. Unused-time credit -50.00 plus remaining new-plan debit +30.00 yields -20.00 adjustment. **It does not promise 20.00 cash back**; actual credit/invoice treatment follows platform and contract.

```text
Explanation: now_due / next_due / recurring_total / credit_destination / effective_at
Execution: original invoice + payment outcome + change_applied + product result
Retention lift = comparable actual renewal/activity difference, not offer acceptance
Net income effect = collected cash - cash refunds - used credits - platform/service/review costs
TCO = platform + preview/update integration + tax/accounting reconciliation
    + exception/collections + entitlement consistency operations
retention_lift = null; collected_revenue = null; entitlement_latency = null
measurement_status = not_measured; independently_reproduced = false
```

No comparable `official_list_price` was verified; plan values above are synthetic. Planned cases include unpaid history, concurrent changes, omitted items, FX/tax changes, processing payments, expiration and resumption exceptions. The [deck](../reports/2026-12-22-commerce-selection/subscription-previews/index.en.html) does not present plans as an executed benchmark.

## ⑥ 🛠️ Launch and architecture checklist

- [ ] Verify authorized tenant, subscription and item scope.
- [ ] Read contract, unpaid bills, current term and current entitlements.
- [ ] Separate preview, invoice, payment, credit/refund, applied change and access.
- [ ] Explain now/next/recurring amounts, tax/currency, timing and credit destination.
- [ ] Match Stripe preview/update parameters/time and recheck concurrency.
- [ ] Negative proration is not cash; do not void receivables merely to alter preview.
- [ ] Verify pending support, expiry/events and applied readback.
- [ ] Include Stripe resumption/phase-transition exceptions in access/collections policy.
- [ ] Validate Paddle's full retained-items list to avoid unintended removal.
- [ ] Explicitly approve Paddle prevent_change/apply_change policy.
- [ ] Verify Chargebee PC2 replacement and effective-date semantics.
- [ ] Do not label unbilled/credit estimates free or cash-refunded.
- [ ] Reconcile billing/access; duplicate events cannot duplicate grants/refunds.
- [ ] Separate preview/update permission; authorize actual charges/refunds.
- [ ] Report retention, revenue or latency only after real experiments.

**Official sources, accessed 2026-12-22 BJT**

- [S1 Stripe prorations](https://docs.stripe.com/billing/subscriptions/prorations)
- [S2 Stripe invoice preview](https://docs.stripe.com/api/invoices/create_preview)
- [S3 Stripe pending updates](https://docs.stripe.com/billing/subscriptions/pending-updates)
- [S4 Paddle subscription preview](https://developer.paddle.com/api-reference/subscriptions/preview-subscription-update/)
- [S5 Paddle payment-failure behavior](https://developer.paddle.com/changelog/2023/payment-failure-behavior-update-subscription.md)
- [S6 Chargebee PC2 update estimate](https://api-static-site.au.chargebee.com/docs/api/estimates/estimate-for-updating-a-subscription.md)

Original synthetic research; no actual customer, invoice, funds or access operations. Not legal or accounting advice.
