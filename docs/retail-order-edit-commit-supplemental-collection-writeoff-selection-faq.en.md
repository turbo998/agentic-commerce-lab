# Retail order edits versus supplemental collection: when is the changed order actually paid?

[中文](retail-order-edit-commit-supplemental-collection-writeoff-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/order-edit-collection/index.en.html)

## ① Summary: committed edits and zero outstanding do not prove new cash collection

**Treat order changes, buyer consent, collection and waived balances as separate facts.** Shopify `orderEditCommit` applies staged changes; it may leave a balance or refund obligation. Sending an invoice does not collect it. The write-off guide explicitly describes reducing outstanding without a payment transaction, potentially moving a fully waived balance to financial status `PAID`. Therefore neither “edit committed” nor “PAID” alone proves supplemental money was collected. [S1][S2][S7]

**Synthetic case:** a retail buyer asks an assistant to add an accessory after checkout. The merchant must approve the changed commercial scope, calculate the real remaining balance and choose a supported collection route without treating the original payment as unlimited charge authority.

This study is about **post-edit financial deltas and their evidence**, not the existing pre-shipment warehouse-lock/address-change topic. No store, invoice email, mandate, payment or refund was operated. `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain explicit `null`, not a model benchmark.

Official bodies accessed **2026-12-23 BJT**. API references S2–S6 are explicitly **2026-10**. The mixed-version S1/S7 guides include **2027-01-and-later** features; their documentation is not evidence those fields/mutations are stable or production-ready in 2026-10. Merchant Admin capabilities and API availability must not be conflated. No launch, universal plan eligibility, fee or SLA is inferred.

## ② Q1 / Q2 / Q3: commit, collect and reconcile through different authorities

### Q1: what does an edit actually authorize or notify?

`orderEditBegin` creates a calculated order; staging and `orderEditCommit` apply the change. Inspect GraphQL errors and `userErrors`, then re-read the actual order, totals, relevant transactions and outstanding balance. An order-edit webhook describes changes, not a full new order snapshot or proof of payment. Preserve edit identity and reconcile it to the original order. [S1][S2]

With `notifyCustomer=true`, the guide describes an invoice when there is a balance beyond pending PayPal transactions and an email exists, otherwise an edited-order notification. Store/order/channel/source settings may suppress notification; archived/cancelled conditions can suppress the invoice. Do not equate the boolean with delivery, buyer consent or successful collection. `orderInvoiceSend` itself is an email-invoice operation, not a charge API. This research sends none. [S1][S3]

Editing a subscription order does not amend its subscription contract. Currency, unfulfilled-item, protected-data, historical-order access and app-scope restrictions still apply. The guide's staged shipping-address mutation is labelled 2027-01-and-later, so do not import it into a 2026-10 implementation merely because it appears on the same page. [S1]

### Q2: can the agent simply charge the original card for the extra amount?

Not from the edit alone. Shopify's capture guide says collection cannot exceed the originally authorized amount; adding goods can instead require an invoice for the difference or a new order. Multiple captures are provider-dependent and remain bounded by the authorization; Shopify Payments has specific Plus/card eligibility. Do not assume a generic incremental-authorization facility. [S8]

Where there is an actually valid stored **PaymentMandate** covering the action, `orderCreateMandatePayment` is a separate asynchronous operation. S4 requires `write_payment_mandate`, user `pay_orders_by_vaulted_card` permission, and Shopify Plus **to use the amount field**. That is not a claim that the entire mutation is universally Plus-only or that any saved payment reference authorizes any upsell. Verify mandate scope, order/schedule mapping, customer consent and current amount before invoking the supported flow.

The mutation defaults `autoCapture=true`; `false` requests authorization rather than capture. A returned Job/payment reference is not successful collection. Read job-result `done`, `status`, `errors` and the actual resulting order/payment state; `done` means the job ran, not that it succeeded. Retain one idempotency key for retries of the same payment; distinct approved payments need distinct identities. Prevent an invoice checkout and mandate charge from concurrently collecting the same obligation. [S4][S5]

### Q3: how do manual records and write-offs change the interpretation of PAID?

Do not describe `orderMarkAsPaid` as either a universal no-op or a universal card charge. S6 says it can record a sale for the full outstanding amount **or capture an existing authorization**, depending on current payment state. It requires `write_orders` and staff permission. For an offline payment record, reconcile actual external receipt first; for the authorization path, verify capture authority and result. Never use it to fabricate payment for an uncollected add-on.

S7's write-off records a merchant decision not to collect, **not a payment or discount**; order total is unchanged and no payment transaction is added. A full write-off can nevertheless make financial status `PAID`. The guide states write-off APIs are available in **2027-01 and later**, while Admin may already contain waived balances; earlier API sales agreements can show `UnknownSale` / `UNKNOWN`. Thus an older integration may encounter the accounting effect without having the new mutation or typed fields. Verify supported version and read model; do not normalize an unknown sale to zero or to cash.

A later order reduction/refund can interact with prior write-offs. Preserve gross order value, real payment transactions, outstanding, current write-offs and reversals separately; use the supported current preview/read-back rather than blindly refunding the edit delta. Unresolved payments/refunds remain obligations, not automatically successful compensation.

## ③ Three diagrams: monetary decision, architecture and authorization/order sequence

These are text-labelled logical roles, not invented service icons.

### Post-edit financial decision tree

```mermaid
flowchart TD
    A["Synthetic accessory addition"] --> B["Approve scope and stage current priced edit"]
    B --> C["Commit and re-read actual order"]
    C --> D{"Current financial obligation?"}
    D -->|Collectible balance| E{"Valid mandate and capabilities?"}
    E -->|Yes| F["Separate approved async payment"]
    E -->|No| G["Supported buyer invoice or checkout"]
    D -->|Merchant waives| H["Approved supported write-off; not cash"]
    D -->|Refund due| I["Approved refund from actual payment ledger"]
    D -->|No balance| J["Explain real payments and any waivers"]
    F --> K["Reconcile job and payment result"]
    G --> K
    K --> L["Independent fulfillment policy"]
    H --> L
    I --> L
    J --> L
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer"] --> A["Agent proposal"]
        A --> P["Scope, collection or waiver approval"]
    end
    subgraph DP["Order and financial data plane"]
        P --> V["Order version, amount and permission validator"]
        V --> E["Calculated edit and commit adapter"]
        E --> R["Authoritative order read-back"]
        R --> L["Edit and obligation ledger"]
        L --> O["Single collection coordinator"]
        O --> I["Invoice or buyer checkout route"]
        O --> M["Valid mandate payment adapter"]
        I --> Q["Verified transaction reconciliation"]
        M --> Q
        Q --> L
        L --> W["Separate waiver and refund ledger"]
        L --> F["Approved fulfillment evaluator"]
    end
```

### Authorization, edit and collection sequence

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant P as Policy and order service
    participant S as Shopify adapter
    participant L as Obligation ledger
    B->>A: Request an accessory addition
    A->>P: Current scope and priced proposal
    P-->>B: Confirm changed purchase and collection route
    B->>P: Approve permitted scope
    P->>S: Stage and commit approved edit
    S-->>L: Edit result; re-read actual balance and transactions
    alt Buyer checkout required
        P-->>B: Supported payment handoff
        B->>S: Complete supported payment flow
    else Valid mandate and permissions cover action
        P->>S: Separate payment with stable retry identity
        S-->>L: Async reference and actual later result
    else Merchant approves waiver
        P->>S: Version-supported waiver workflow
        S-->>L: Write-off evidence, not payment
    end
    L->>S: Reconcile current obligation and real payments
    L-->>B: Evidence-based paid, waived, pending or failed explanation
```

## ④ Comparison matrix: choose by consent and accounting meaning

| Route | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Edit commit plus invoice/buyer checkout | Buyer must approve/pay an add-on | Calculated order, commit, notification conditions, actual payment result | Commit/email not payment; notification can be suppressed; concurrent-route collection | Merchant order flow, not cross-merchant authority | Applicable processing, integration, messaging, support and reconciliation |
| Existing authorization capture | Amount already covered by valid authorization | Current authorization, amount, supported capture(s) and transactions | Cannot assume collection above original authorization; provider/plan/card restrictions | Holds/capture differ from new add-on consent | Contracted per-operation costs and authorization expiry exposure |
| Valid mandate payment | Approved deferred-payment use case actually covers action | Mandate scope, app/staff permissions, async result, idempotency | Amount field Plus-gated; job completion not success; `autoCapture` matters | Separate payment action, not an automatic consequence of editing | Applicable payment terms, job/event handling and exception operations |
| `orderMarkAsPaid` | Verified offline receipt or supported existing-authorization path | Inspect current payment state and resulting transactions | Can record full outstanding or capture; never use to hide uncollected money | Financial record/control operation with state-dependent effects | Reconciliation, applicable capture costs and audit |
| Approved write-off | Merchant intentionally forgoes collection | Supported version/scopes, waiver approval and distinct ledger | New APIs 2027-01+; older reads can expose unknown sales; PAID can include waivers | Not cash, not discount, not a new order total | Approved waived consideration, accounting and integration |

## ⑤ Cost and benefit: preserve revenue, collection and waiver denominators

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/order-edit-collection/index.en.html) is synthetic; `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned collection-race cases have not run.

- `Commercial_delta = Current_valid_order_total - Prior_valid_order_total`, in matching currency/context; this is **not automatically the amount to charge**.
- `Collection_instruction = Current_provider_outstanding`, further constrained by pending transactions, existing collection attempts, mandate/consent scope and supported payment schedules. Re-read before action; do not independently charge this amount through multiple routes.
- `Cash_collected = Σ(Confirmed_actual_payment_receipts)`, with refunds/reversals reconciled separately. A waiver or manual fiction is not a receipt.
- `C_total = Integration + Applicable_processing + Notifications + Async_reconciliation + Review + Exceptions + Approved_waivers`. `B_net = Verified_incremental_margin - Incremental_cost - Verified_loss`; no benefits were measured.

**Official price lists:** no numerical Shopify, PSP, invoice, mandate or write-off fee was verified/quoted. Obtain actual plan, provider, country and operation terms. Official prices, synthetic usage and real settlement costs must remain separate; unknown fees are not zero. Job duration and invoice delivery are not measured SLAs here.

## ⑥ Launch checklist and official sources

- [ ] Pin API version and separate current references from 2027-01-forward guide sections.
- [ ] Verify order-edit scopes, protected-data requirements and order/currency eligibility.
- [ ] Obtain buyer/merchant approval for the changed scope and collection route.
- [ ] Read commit errors and re-query the actual order and monetary context.
- [ ] Treat edit webhooks as deltas, not complete state or payment evidence.
- [ ] Handle notification suppression, missing email and pending PayPal conditions.
- [ ] Never exceed original authorization merely because the order total increased.
- [ ] Verify mandate scope, staff/app permissions and Plus eligibility for the amount field.
- [ ] Inspect async result status/errors and actual payments beyond job `done`.
- [ ] Reuse payment identity only for the same retry; coordinate invoice and mandate paths.
- [ ] Understand state-dependent `orderMarkAsPaid` effects before using it.
- [ ] Separate real receipts, discounts, write-offs and reversals in reporting.
- [ ] Handle older-version `UnknownSale` without inventing cash or zero values.
- [ ] Plan duplicate collection, stale edits, failed payments and write-off/refund interactions without claiming unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Edit existing orders](https://shopify.dev/docs/apps/build/orders-fulfillment/order-management-apps/edit-orders): workflow, restrictions, notification conditions, webhook deltas and version-qualified address changes.
- **S2** [2026-10 orderEditCommit](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderEditCommit): commit, balances and existing write-off interaction.
- **S3** [2026-10 orderInvoiceSend](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderInvoiceSend): invoice email operation.
- **S4** [2026-10 orderCreateMandatePayment](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderCreateMandatePayment): mandate, permission, amount-field, capture and retry contract.
- **S5** [2026-10 mandate-payment job result](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/OrderCreateMandatePaymentJobResult): done/status/errors separation.
- **S6** [2026-10 orderMarkAsPaid](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/orderMarkAsPaid): recording versus existing-authorization capture.
- **S7** [Write off order balances](https://shopify.dev/docs/apps/build/orders-fulfillment/order-management-apps/write-off-order-balances): 2027-01+ API qualifier, Admin/older-read distinction and non-cash PAID.
- **S8** [Capture payments](https://help.shopify.com/en/manual/fulfillment/managing-orders/payments/capturing-payments): original-authorization ceiling and provider/plan/card restrictions.

AI-assisted original synthesis. No bulk copying or live transactions. Production financial and customer-communication actions require accountable review.
