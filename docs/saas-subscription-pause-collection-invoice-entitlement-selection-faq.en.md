# SaaS pause agents: collection holds, paused subscriptions, invoices and resumed access

**Language**: English | [中文](saas-subscription-pause-collection-invoice-entitlement-selection-faq.md)  
**Shift**: December 21, 2026 · Round 30  
[H5](../reports/2026-12-21-commerce-selection/subscription-pauses/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/subscription-pauses/index.en.html)

## ① 📌 Conclusions

**Pause is not a universal boolean.** Separate collection holds, actual subscription state, old invoices/usage, effective timing, resumption charges and application entitlement. HTTP success does not establish zero charges or restored access.

| Path | Verified meaning | Fit |
|---|---|---|
| Stripe pause_collection | Active/continued invoices with configured behavior | Collection grace while service continues |
| Current Stripe subscription pause | Flexible billing/paused/new invoice generation stops | Actual pause with eligibility/entitlement verification |
| Paddle | Scheduled period-end versus immediate pause | Explicit effective/resume-cycle semantics |
| Chargebee | Site defaults/locks/invoices/unbilled/dunning | Approved configured business policy |

No actual subscriptions/invoices/funds/access changes. Retention/revenue/p95/fees unmeasured.

## ② 🎯 Q&A

### Q1: Is pause_collection Stripe's only pause, and does it stop every invoice or old charge?

No. Current docs provide both real subscription pause and collection pause. Real pause requires flexible billing, takes effect as paused and stops new invoice generation; collection pause remains active and generates invoices.[S1][S2]

keep_as_draft/mark_uncollectible/void have different accounting effects. Earlier invoices can still retry, and customer balance can pay an invoice in the uncollectible behavior.[S2]

Even true pause does not erase existing invoices.[S1] Do not void debt without authorization to manufacture zero collection.

### Q2: Is Paddle active after successful period-end pause a failure? Does Chargebee refund unused time?

Paddle's scheduled change keeps current status until effective time; immediate pause changes it immediately. Pause is not currently a Paddle portal self-service feature; build an app/API/dashboard path.[S3]

Chargebee configures timing, resume, unbilled and dunning, with no automatic unused-period prorated credit. Pause can remove/replace other schedules under its rules. Consolidated invoices with other active subscriptions may continue dunning.[S4]

Review native scope and commitments rather than pause an entire account or assume every other schedule survives.

### Q3: Does resume200 restore all access without collecting anything?

No. Stripe can return200 while paused awaiting an invoice. Inspect actual status/pending_update; payment behaviors differ and failed attempts may leave past_due or paused. Do not mark bad debt or void invoices just to force success.[S1]

Paddle's default new billing period can immediately transact/collect. Continuing an existing period has restrictions.[S3] Chargebee distinguishes in/out-of-term and old/new invoices/unbilled; failed payments can leave paused.[S4]

Preview applicable effects, honor actual contract/payment authority and provision from real subscription/entitlement facts. Preserve valid prior approval without redundant prompts, not model-approved new charges.

## ③ 🧭 Architecture

Select the actual customer objective and native mechanism.

```mermaid
flowchart TD
    A["SaaS pause request"] --> B{"Objective"}
    B --> C["Continue service with collection grace"]
    C --> SC["Stripe collection/invoice behavior"]
    B --> P["Pause subscription/applicable service"]
    P --> ST["Stripe flexible true pause"]
    P --> PD["Paddle immediate/period-end"]
    P --> CB["Chargebee site policy/timing"]
    SC --> V["Old invoices/usage/unbilled/schedules"]
    ST --> V
    PD --> V
    CB --> V
    V --> R["Native authority→actual facts→app access"]
```

HTTP responses do not establish entitlement.

```mermaid
flowchart LR
    Intent["Customer objective/approved scope"] --> Plan["Mechanism/timing/billing proposal"]
    Billing["Original subscription/invoices/balance/usage"] --> Plan
    Plan --> Preview["Supported preview/impact review"]
    Preview --> Native["Native pause/resume"]
    Native --> Status["Actual status/schedule/pending/invoices"]
    Status --> Access["Contract/entitlement-based access"]
    Status --> Funds["Actual payment/balance/reconciliation"]
    Status --> Recovery["Explicit recovery, not invented bad debt"]
```

Read whether resumption actually became effective.

```mermaid
sequenceDiagram
    participant Customer
    participant Agent
    participant Billing
    participant Access
    Customer->>Agent: Resume original subscription
    Agent->>Billing: Read mechanism/invoices/scope/supported preview
    Agent->>Billing: Resume within actual approved scope
    Billing-->>Agent: HTTP and actual status/pending/invoice
    alt Still paused or payment pending/failed
        Agent-->>Customer: Explicit next step and known billing state
    else Actually resumed
        Billing-->>Access: Verified current entitlement/subscription event
        Access->>Access: Restore applicable contractual access
    end
```

## ④ 📊 Selection matrix

| Mechanism | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Stripe collection hold | Continued service/grace | Behavior/old invoices/balance/custom finalization | Active/new invoices; earlier retries separate | Billing/integration/finance/grace |
| Stripe true pause | Flexible subscriptions | Eligibility/version/usage/preview/events/access | Old invoices continue; resume200 may stay paused | Billing/events/entitlement/reconciliation |
| Paddle | Existing Paddle | Timing/resume-cycle/payments/app self-service | Scheduled active/default new-period charges/portal limit | Platform/app/payments/support |
| Chargebee | Existing site rules | Defaults/locks/invoices/unbilled/dunning | No automatic unused credit/consolidation/schedules | License/configuration/finance/recovery |

All costs unmeasured. Current Stripe documentation does not establish unchanged support for every classic subscription/account/API version. Invoice preview is not a verified Private Preview label.

## ⑤ 🧪 Billing/TCO plan and seven cards

```text
Plan:active collection-only/old retries/customer balance
     /pending period-end/overwritten schedules/consolidated dunning
     /resume200 paused/new-period charge/unbilled/duplicate events
Bind=provider+subscription+mechanism+effective revision/time
    +old-new invoices/usage+approved scope+actual access/payment
TCO=platform/app+events/state+finance/grace/unbilled+support/recovery
Retention/net revenue/wrong charges/p95/fees:not_measured
```

Stripe preview can return404 when no invoice is generated under documented conditions. Distinguish that from authorization/parameter/eligibility failures; never swallow all404s as success or zero cost.[S1]

Resumed collection does not authorize indiscriminate draft back-collection. Enabling old drafts requires the actual commercial decision.[S2] [H5](../reports/2026-12-21-commerce-selection/subscription-pauses/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/subscription-pauses/index.en.html) are synthetic readiness.

**Current watch**: Current Stripe true/collection pause coexistence, Paddle and Chargebee read. No claim that these pages represent December21 first releases or measured retention.

## ⑥ 🛠️ Launch checklist

- [ ] Separate service/new-invoice/collection/cancellation objectives.
- [ ] Distinguish Stripe collection hold from true paused status.
- [ ] Verify billing mode/account/version/limitations.
- [ ] Inspect old invoices/balance/unbilled usage.
- [ ] Approve credit/write-off/void behavior correctly.
- [ ] Verify actual immediate/scheduled effects.
- [ ] Disclose impact on existing schedules.
- [ ] Verify Chargebee locks/consolidated dunning.
- [ ] Portal pause support is provider-specific.
- [ ] Resumption amount/cycle/payment behavior fits approved scope.
- [ ] HTTP200 is not actual status/payment/entitlement.
- [ ] No invoice preview does not suppress other errors or imply zero fees.
- [ ] No unauthorized bulk draft collection to fix state.
- [ ] Reconcile duplicates/order/unknown outcomes.
- [ ] Approve actual billing/funds/access tests separately.

**Official sources, accessed December22 BJT**

- [S1 Stripe true pause](https://docs.stripe.com/billing/subscriptions/pause)
- [S2 Stripe collection pause](https://docs.stripe.com/billing/subscriptions/pause-payment)
- [S3 Paddle pause/resume](https://developer.paddle.com/build/subscriptions/pause-subscriptions)
- [S4 Chargebee pause/resume](https://www.chargebee.com/docs/billing/2.0/subscriptions/pause-subscription)

AI-assisted architecture research, no actual customer/finance/access actions or invented service icons; not contractual/legal assurance.
