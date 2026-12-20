# SaaS retention: offers, pauses and renewal authority selection FAQ

**Language**: English | [中文](saas-retention-renewal-authority-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 5  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/retention/index.en.html)  
**Evidence**: Official sources and `synthetic` subscription cases. Retention lift, net revenue and latency are `not_measured`.

## ① 📌 Selection conclusions

**An offer is not renewal consent, paused collection is not paused service, and a billing update is not applied entitlement.** Agents explain approved options; interest in an offer does not revoke cancellation or extend payment authority.

- **Standard Stripe Billing**: Prefer the customer portal, approved retention rules and a governed price catalog. Preserve a clear cancellation path.[S1][S2]
- **CRM-driven enterprise renewals**: Copilot Studio with Dynamics 365 or Agentforce manages sales/service workflows; the subscription system remains authority for contracts, billing and entitlements.
- **Complex usage and cross-product entitlements**: Custom code owns approval, price versions, changes and reconciliation. Models must not invent pricing commitments.
- **Offer controls**: Define eligibility, budget, redemption count, duration and stacking. Models propose; deterministic services establish availability.

**Recent capability watch**: Stripe's **2026-10-28** changelog documents optional subscription pausing in the redesigned customer portal. Existing integrations are not enabled automatically.[S3] Current pause-subscription documentation requires flexible billing mode; it differs from `pause_collection`.[S4][S5] This is not a claimed same-day release.

## ② 🎯 Business and architect Q&A

### Q1: Does “show me an offer” authorize keeping a subscription?

No. Show the price, duration, next billing and entitlement changes, then obtain explicit acceptance. Without acceptance, or if the flow fails, preserve the original cancellation intent. Questions, surveys and recommendation clicks are not renewal approval.

Stripe retention rules evaluate configured branches in order; specific-price rules take precedence over all-prices rules.[S2] Current documentation prohibits simultaneous retention rules and legacy retention coupons. Review migration to avoid duplicate subsidies.

### Q2: What differs between paused collection, paused subscription and period-end cancellation?

| Behavior | Service and billing meaning | Architecture action |
|---|---|---|
| `pause_collection` | Subscription remains active; invoices continue; collection pauses [S4] | Verify draft/uncollectible/void behavior; old invoices may still retry |
| Pause subscription | Suspend service and new invoices, subject to eligibility [S5] | Apply verified states/entitlement events; handle existing invoices separately |
| `cancel_at_period_end` | Preserve the paid current period; terminate later [S6] | Preserve current entitlement; explicitly approve reversal of cancellation |
| Immediate cancellation | Follow configured cancellation, proration and refund behavior [S6] | Do not assume automatic refund or in-place restoration of a canceled subscription |

These are billing-to-application contracts, not just conversation wording. Verify target-account eligibility, invoice behavior and merchant terms.

### Q3: Why is “invoice paid” not the only evidence for every upgrade?

Pending updates normally associate supported changes with payment on a generated invoice, but not every update creates a pending update. Cancellation flags and configuration changes can apply immediately.[S7]

The current docs also specify that resuming a paused subscription into active or past_due can apply a matching pending update without successful payment.[S7] Do not claim pending updates universally guarantee payment before change. Before granting valuable entitlements, jointly verify the **subscription version, invoice/payment outcome, approved offer and entitlement policy**, rather than one event name.

Negative prorations are not automatically cash refunds, and positive prorations need not be collected immediately.[S8] Preview expected billing, then read back real payment, entitlement and next-billing state.

## ③ 🧭 Visual architecture

Respect cancellation intent before optional retention.

```mermaid
flowchart TD
    A["Cancellation or renewal request"] --> B["Verify account and subscription authority"]
    B --> C{"Willing to view alternatives?"}
    C -->|No| D["Continue original cancellation"]
    C -->|Yes| E["Eligibility and offer-budget checks"]
    E --> F["Show price, duration, entitlement and billing"]
    F --> G{"Explicit acceptance?"}
    G -->|No| D
    G -->|Yes| H["Governed change + billing/entitlement readback"]
```

Marketing models do not own pricing or subscription writes.

```mermaid
flowchart LR
    U["User intent"] --> A["Agent explanation and recommendation"]
    A --> P["Versioned price catalog + offer policy"]
    P --> H["Customer / contract approval"]
    H --> B["Subscription operation ledger"]
    B --> S["Stripe / enterprise billing"]
    S --> E["Entitlement service"]
    S --> R["Payment and invoice reconciliation"]
    E --> C["CRM and customer notification"]
    R --> C
```

A failed offer call must not erase cancellation intent.

```mermaid
sequenceDiagram
    actor User as Customer
    participant Agent as Retention agent
    participant Policy as Offer/approval service
    participant Billing
    participant Access as Entitlement service
    User->>Agent: Cancel; willing to view options
    Agent->>Policy: Request eligible catalog offer
    Policy-->>User: Price, period, entitlements and effective time
    User->>Policy: Explicitly accept current version
    Policy->>Billing: Idempotent change
    alt Outcome unknown or not applied
        Policy->>Billing: Read original subscription and invoice
        Policy-->>User: Explicit state; no unauthorized cancellation reversal
    else Verified applied change
        Billing->>Access: Verifiable subscription/entitlement events
        Access->>Access: Apply payment and entitlement policy
        Policy-->>User: Actual plan and next billing
    end
```

## ④ 📊 Selection matrix

| Option | Best fit | Integration effort | Risk controls | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Stripe portal + retention rules | Standard Billing retention | Relatively lower; configuration and entitlement mapping | Explicit acceptance, governed offers, intact cancellation and migration review | Supported subscriptions and portal | Billing and merchant agreement, amounts unverified |
| Copilot Studio + Dynamics 365 | Internal sales/service and contract renewal | Connectors, licensing and governance | Customer access, contract signature and billing authority are separate | Microsoft and supported connectors | License + actions + review, `not_measured` |
| Salesforce Agentforce | Existing Salesforce lifecycle | Reuse CRM; billing adapter remains | Service-agent human escalation; verify action and identity boundaries [S9] | Configured Salesforce service actions | Agreement and action costs, unverified |
| Foundry + LangGraph / Semantic Kernel | Cross-billing usage and entitlements | Higher; own rules, state and operations | Independent offer budget, versioned acceptance, idempotency and readback | Custom billing / CRM | Models + tools + operations, `not_measured` |
| Shopify subscription ecosystem | Merchant subscription goods | Merchant and subscription-app integration | Merchant contract authority; applicable BFS self-service identity requirements | Not every enterprise SaaS billing capability | Merchant and app agreement, unverified |

No platform retention rates were measured. There is no established universal price per agent action; distinguish tokens, connectors, platform licenses and human operations.

## ⑤ 🧪 Retention, cost and seven cards

```text
Net retention contribution = comparable after-discount treatment contribution
                           - comparable after-discount control contribution
                           - incremental agent/review/operations cost
Valid acceptance = explicitly accepted, applied offers / eligible offer exposures
Cancellation completion = terminations meeting user intent / eligible cancel requests
Unfinished observation window or unknown denominator: not_measured, never prefilled zero
```

Discounts are already reflected in after-discount contribution; do not subtract incentive cost again. Use matching cost definitions and observation periods.

Randomize by customer account to avoid contamination across subscriptions. Preregister an observation period and report contribution after discounts, cancellation friction, later recancellation, payment failure and escalation—not only “keep” clicks. Measure customer waiting separately from billing service latency.

The [seven-card report](../reports/2026-12-20-commerce-selection/retention/index.en.html) defines cancellation, pause, offer and entitlement acceptance. No real-customer A/B, Billing credential or production-renewal trial was used.

## ⑥ 🛠️ Launch checklist

- [ ] Viewing, accepting and renewing are distinct user intents.
- [ ] Cancellation remains available if recommendations or data fail.
- [ ] Clearly show price, duration, next billing and entitlement changes.
- [ ] Deterministically enforce offer eligibility, budget, count and stacking.
- [ ] Review migration between retention rules and legacy coupons.
- [ ] Distinguish collection pause, subscription pause and both cancellation modes.
- [ ] Handle pending-update scope and resumption exceptions.
- [ ] Separately read invoice, payment, subscription version and entitlements.
- [ ] Negative proration is not reported as a cash refund.
- [ ] Audit cancellation, marketing preferences, access and human escalation.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Stripe cancellation page](https://docs.stripe.com/customer-management/cancellation-page?locale=en-US).
- [S2 Stripe retention rules](https://docs.stripe.com/billing/retention/rules?locale=en-US).
- [S3 Portal subscription-pausing changelog, October 28, 2026](https://docs.stripe.com/changelog/endive/2026-10-28/customer-portal-subscription-pausing); official indexed evidence.
- [S4 Pause collection](https://docs.stripe.com/billing/subscriptions/pause-payment?locale=en-US).
- [S5 Pause subscriptions](https://docs.stripe.com/billing/subscriptions/pause?locale=en-US).
- [S6 Cancel subscriptions](https://docs.stripe.com/billing/subscriptions/cancel?locale=en-US).
- [S7 Pending updates](https://docs.stripe.com/billing/subscriptions/pending-updates?locale=en-US).
- [S8 Prorations](https://docs.stripe.com/billing/subscriptions/prorations?locale=en-US).
- [S9 Salesforce Agentforce Service Agent](https://help.salesforce.com/s/articleView?id=service.service_agent_overview.htm&language=en_US&type=5); official indexed evidence.

AI-assisted research; not a marketing-performance guarantee, legal advice or production validation.
