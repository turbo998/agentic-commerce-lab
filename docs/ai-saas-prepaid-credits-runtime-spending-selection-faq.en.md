# AI SaaS prepaid credits: can Stripe, Metronome or Orb alone enforce runtime hard caps?

**Language**: English | [中文](ai-saas-prepaid-credits-runtime-spending-selection-faq.md)  
**Shift**: December21,2026 · Round17  
[H5](../reports/2026-12-21-commerce-selection/saas-prepaid/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/saas-prepaid/index.en.html)

## ① 📌 Conclusions

**Billing balance, usable credits, invoice application, cash and runtime admission are different ledgers.** Depletion alerts alone do not establish atomic zero-overspend admission.

| Need | Preferred path | Boundary |
|---|---|---|
| Stripe metered subscriptions | Billing credit grants | Eligible Meters usage, not cash/invoice adjustments/general wallets |
| Complex enterprise commits/products/payment gates | Metronome + applicable payment system | Access versus invoice schedules, gates, scope and priority |
| Custom credit currency/product access | Orb ledger/alerts + application control | Active blocks, out-of-order events, eventual ingestion/admission |
| Strict runtime cost limit | Billing plus validated admission/reservations | Concurrency/in-flight cost/late usage/final reconciliation |

No actual recharge/grants/subscriptions/calls. Fees/overage/latency/conversion `not_measured`.

## ② 🎯 Q&A

### Q1: Do100 billing dollars cover seats, tax and every invoice?

No. Stripe Billing credits differ from invoice balance and cash. Current grants apply to eligible Meters-reported metered subscription items, not licensed prices, listed one-off items/invoices or legacy Usage Records. Currency, invoice period_end/validity and available balance at finalization matter.[S1]

Credits apply at finalization. A shared grant shown in several draft/preview invoices is not separately reserved for each; the first finalization can consume it. Priority/expiry rules mean promotional credits are not unconditionally first.[S1]

Stripe prohibits using these grants as gift cards, general stored value, third-party payments or digital-wallet balances.[S1] A SaaS billing tool is not a payment account.

### Q2: Does a Metronome prepaid commit prove payment? Must it replace Stripe?

No. Access and invoice schedules are independent: scheduled access can precede payment under net terms, while applicable payment-gated flows release after success. Some Checkout/payment-gated subscription paths are explicitly private/public preview.[S2]

Stripe documents Metronome for advanced usage/credits/contracts alongside Stripe collection/tax. Existing Stripe seat/flat subscriptions can coexist with separate Metronome usage invoices on the same Stripe Customer.[S3] This is not a simple mutually exclusive replacement.

Give each usage/rating/credit-application stream an owner; do not deduct twice in two systems. Recharge, successful payment, availability, consumption and refunds differ. Approved net terms/free grants are legitimate when policy permits.

### Q3: Why can depleted alerts still cause incorrect blocks or small overages?

Orb says depleted/recovered webhooks can arrive out of order. Requery current active balances rather than blindly toggling access. Its current balance reflects **ingested** usage; eventual consistency can permit small overages before blocking.[S4]

Stripe evaluates usage alerts after reporting; billing thresholds can invoice slightly above the target. Spend/low-credit alerts currently require preview access. Metronome signals/recharge still require the product to enforce entitlement.[S5–S7]

Strict caps need validated concurrent admission, in-flight reservations and cost bounds before expensive model/tool execution, then actual-cost settlement/reconciliation. Cached balances or asynchronous notifications do not prove zero overspend. Auto-recharge needs valid scoped authorization.

## ③ 🧭 Architecture

Choose commercial credits and runtime guarantees before the engine.

```mermaid
flowchart TD
    A["AI SaaS credits"] --> B{"Billing need"}
    B -->|Stripe metered subscriptions| S["Credit grants"]
    B -->|Enterprise commits/products/gates| M["Metronome/payment provider"]
    B -->|Custom credit currency| O["Orb active balances"]
    S --> C["Scope/currency/validity/usage/payment policy"]
    M --> C
    O --> C
    C --> H{"Strict runtime cap promised?"}
    H -->|Yes| G["Validated concurrency/in-flight cost/reconciliation"]
    H -->|No| E["Explicit tolerated overage/alerts/recovery"]
```

Models do not authorize recharge or interpret balances into permissions.

```mermaid
flowchart LR
    U["Plan/credits/recharge mandate"] --> P["Commercial policy/active entitlement"]
    P --> G["Runtime admission/in-flight budget"]
    G --> R["Model/paid tool execution"]
    R --> V["Actual usage/price version/idempotent events"]
    V --> B["Billing/rating authority"]
    B --> I["Invoice/credit application"]
    I --> C["Original collection/refund"]
    B --> G
    C --> P
    B --> A["Alerts/current balance/reconciliation/review"]
```

Late depletion must not overwrite a successful top-up.

```mermaid
sequenceDiagram
    participant Customer
    participant SaaS
    participant Billing
    participant Payment
    Customer->>SaaS: Scoped purchase/recharge mandate
    SaaS->>Billing: Approved contract/credit flow
    Billing->>Payment: Applicable collection
    Payment-->>Billing: Original payment state
    Billing-->>SaaS: Balance/entitlement event
    SaaS->>Billing: Current active balance/scope
    SaaS->>SaaS: Payment policy/runtime admission
    Billing-->>SaaS: Late depleted/recovered
    SaaS->>Billing: Requery, do not overwrite blindly
    SaaS-->>Customer: Usable/payment pending/future/insufficient
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Risk/operations | TCO |
|---|---|---|---|---|
| Stripe credits | Stripe Meters subscriptions | Grants/scope/balance/finalization/reversals | Not licensed/general wallet; previews not reservations; credit notes do not restore grants | Billing/collection/events/entitlement/admission/support |
| Metronome + collection | Enterprise commits/multi-wallet/rates | Schedules/gates/scope/priority/mapping | Access can precede payment; preview/units/recharge scope | Billing/payment/tax/integration/reconciliation |
| Orb | Custom currency/trials/access | Ledger/active blocks/alerts/app state | Order/expiry/future blocks/eventual consistency | Platform/collection/events/low-latency admission/recovery |
| Async alerts only | Explicit bounded-overage tolerance | Simpler initially | Not an untested hard-cap/zero-overage guarantee | Overage/incorrect blocks/support unmeasured |

Stripe credit notes do not refund applied grants; create a separately authorized grant if appropriate. Voided invoices have different reinstatement/expiry behavior.[S1] Credits and cash refunds are not one operation.

## ⑤ 🧪 Concurrent-budget illustration and seven cards

Synthetic:100 usable units, five concurrent requests each bounded at30, no additional credit.

```text
All read100 then run:upper bound150, not a100-unit guarantee
With a validated reservation design:
admit at most3×30=90 initially; fourth/fifth wait or explicit denial
Settle/release actual costs, reconcile late usage and price versions
Design arithmetic—not implemented/measured hard-cap correctness
```

```text
TCO = billing/rating + payment/tax + metering/ledger + admission/runtime
    + expiry/refund/reconciliation + support/overage risk
Event latency, overage/false-block rates, hard-cap correctness, fees:not_measured
```

Orb tutorial credit/Pro prices and Metronome example conversion rates describe **illustrative customer products**, not vendor platform list prices. They are not labeled `official_list_price`.

[H5](../reports/2026-12-21-commerce-selection/saas-prepaid/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/saas-prepaid/index.en.html) cover ineligible seat fees, scheduled access before cash and stale depleted events. No invented throughput/savings.

**Daily watch**: Current docs distinguish scheduled/payment-gated access and preview paths, Stripe spend/low-credit preview and Orb's explicit eventual-consistency overages.[S2][S4][S5] “Real time” is not atomic admission or same-day GA.

## ⑥ 🛠️ Launch checklist

- [ ] Define currency/credit units/price versions/product scopes.
- [ ] Separate billing credits/invoice balance/cash/runtime budget.
- [ ] Meet Stripe Meters/price/period/currency conditions.
- [ ] Draft/preview credits are not separate reservations.
- [ ] Align access/invoice/gating with net-terms policy.
- [ ] Distinguish paid-first/free/scheduled approved access.
- [ ] Assign one usage/rating/application authority; no double deduction.
- [ ] Scope recharge authorization/limits/failure handling.
- [ ] Separate active/future/expired blocks.
- [ ] Requery current state for late/duplicate/out-of-order events.
- [ ] Validate strict-cap concurrency/in-flight/cost bounds.
- [ ] Separate credit notes/voids/grant restoration/cash refunds.
- [ ] Disclose tolerated overage/incorrect-block recovery ownership.
- [ ] Authorize actual grants/recharges/paid runtime trials separately.

**Official sources, accessed December22 BJT**

- [S1 Stripe credits](https://docs.stripe.com/billing/subscriptions/usage-based/billing-credits.md?locale=en-US)
- [S2 Metronome schedules/commits](https://docs.metronome.com/guides/pricing-packaging/apply-credits-and-commits/create-a-pre-paid-commit)
- [S3 Stripe/Metronome](https://docs.stripe.com/billing/how-metronome-works-with-stripe.md?locale=en-US)
- [S4 Orb access/consistency](https://docs.withorb.com/self-serve/product-access)
- [S5 Stripe alerts](https://docs.stripe.com/billing/subscriptions/usage-based/monitor.md?locale=en-US)
- [S6 Metronome prepaid](https://docs.metronome.com/guides/pricing-packaging/billing-model-guides/prepaid-credits)
- [S7 Metronome thresholds](https://docs.metronome.com/guides/customers-billing/optimize-customer-experience/prepaid-balance-thresholds)

AI-assisted research, no actual customers/credits/payments or invented service icons.
