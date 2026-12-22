# Payment Link quotas: completed checkouts are not units sold, settled payments or fulfilled orders

[中文](commerce-payment-link-completion-quota-session-fulfillment-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/payment-link-quota/index.en.html)

## ① Summary: Payment Links count completed Checkout Sessions, not a financial or inventory unit

**Stripe's `restrictions[completed_sessions][limit]` deactivates a Payment Link after its completed-session limit.** The guide's term “paid for” is explicitly tied to Checkout Session completion. Its fulfillment guide separately requires current payment status and actual line items, including delayed payment outcomes. Do not combine these meanings into one paid/shipped counter. [S1][S2][S3]

**Synthetic case:** a retailer shares a Payment Link for a limited seasonal product pack. Customers can buy configured quantities; some use delayed payment methods. The agent must distinguish link quota, order units, real payment and fulfillment. No link, Session, inventory, subscription, payment, expiration or message was operated.

This topic is **Payment Link quota units and generated-Session fulfillment identity**, not general cart reservations, payment-plan allocation or zero-initial payment setup. Official primary bodies accessed **2026-12-23 BJT**. Verify actual account, payment methods, link configuration and API version. No current fee, universal availability, new launch or SLA is established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: name the object and unit before setting an automation rule

### Q1: what exactly does the link completion limit count?

S1 says the link reaches its limit when Checkout Sessions complete and references `checkout.session.completed`. The counter is **sessions**, not line quantities, product units, distinct people, successful bank settlements or subscription renewal invoices.

A link can generate different Sessions; S2 supports line-item and other checkout configuration, while S3 requires reconciling actual purchased quantities when quantity adjustment is allowed. A completed checkout can therefore contain more than one unit. Do not use a session limit as a universal SKU inventory reservation or customer purchase limit.

S1 presents the limit as useful for limited inventory or one-use links. That does not verify a general atomic stock-reservation contract across other sales channels, adjustable quantities, pending payments and ERP updates. Use the actual inventory/order system and approved release policy. This study did not test concurrent limit behavior and makes no oversell-prevention guarantee.

### Q2: how do completed Session, real payment and fulfillment interact?

S3 explicitly applies Checkout fulfillment guidance to Payment Links. Retrieve the actual Session with full line items, paginate when required, read `payment_status` and record fulfillment by **Session ID**. Webhook and redirect handlers may run more than once or concurrently for the same Session; a link ID alone is the wrong deduplication key for multiple purchases.

Delayed methods can complete Checkout before payment succeeds. S3 describes `checkout.session.async_payment_succeeded` and `checkout.session.async_payment_failed`; a quota-consuming completion therefore is not necessarily collected funds or permission to ship. Treat fulfillment under an explicit cash/credit/service policy, not a browser success page alone.

The link's completed count also cannot be multiplied by a catalog unit price to assert revenue: actual quantities, discounts, tax, shipping, currencies and subscription terms can differ. Read native payment/invoice objects and deduplicate their financial events. Do not invent a payment success rate from quota utilization.

S2 says link metadata is copied to Checkout Sessions created from the link. Treat it as correlation/configuration, not an immutable proof of customer identity or financial settlement. Read the actual generated Session and approved order mapping; this research verifies no retroactive update guarantee for all earlier Sessions.

### Q3: is deactivating the link the same as expiring a Session or canceling an obligation?

No. S2 defines `active=false` as deactivating the link URL so visitors see an inactive page. S1 says a completed-session quota can do this automatically. An inactive message is customer presentation, not evidence that a refund, inventory release or subscription cancellation occurred.

S4 separately provides **Checkout Session expiry**, only while its status is `open`. A successfully expired Session cannot be completed. That is a different object/action from changing the parent link. No blanket guarantee was verified here that deactivating a link retroactively expires every generated Session or cancels already-created subscriptions; inspect native state and use the supported separately authorized lifecycle action where needed.

Likewise, a refund or later asynchronous payment failure is not automatically a verified restoration of the link quota. We did not establish the provider's counter adjustment behavior for every case. Read the current link and related Sessions rather than assuming “refund decrements quota” or reopening sales automatically.

Before any reactivation, quota change or replacement link, review inventory, pending payments, actual obligations and current merchant authority. A link-limit adjustment is not an entitlement to sell extra units, cancel another buyer or retry a settled payment.

## ③ Three diagrams: quota meaning, generated Sessions and authorized fulfillment

Logical roles are shown without invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Configure a limited Payment Link"] --> B{"What must be limited?"}
    B -->|Completed checkouts| C["Supported completed_sessions quota"]
    B -->|SKU units or customer entitlement| D["Native inventory/order/eligibility controls"]
    C --> E["Read actual generated Session and line quantities"]
    D --> E
    E --> F{"Payment/service policy permits fulfillment?"}
    F -->|Pending or unknown| H["Wait for actual result or explicit approved credit policy"]
    F -->|Yes| G["Deduplicated fulfillment by Session and actual order"]
    G --> I["Reconcile quota, units, funds and fulfillment separately"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial sales control plane"]
        A["Agent link proposal"] --> P["Approved products, quantities, quota and inventory policy"]
        P --> L["Payment Link configuration and active state"]
    end
    subgraph DP["Checkout and fulfillment data plane"]
        L --> S["Distinct generated Checkout Sessions"]
        S --> Q["Completed-session quota counter"]
        Q --> L
        S --> O["Actual line items and order mapping"]
        S --> M["Immediate or delayed payment lifecycle"]
        O --> F["Idempotent fulfillment gate"]
        M --> F
        I["Actual inventory and merchant policy"] --> F
        F --> R["Units, funds and actual fulfillment reconciliation"]
        Q --> R
    end
```

### Authorization and generated-Session sequence

```mermaid
sequenceDiagram
    participant M as Merchant owner
    participant A as Agent and policy service
    participant P as Payment Link and Checkout adapter
    participant L as Order and fulfillment ledger
    M->>A: Approve products, quantity rules and session quota
    A->>P: Supported approved link configuration
    P-->>L: Generated Session completes; quota event
    L->>P: Retrieve actual Session, complete lines and payment state
    alt Delayed payment remains unresolved
        L->>L: Record completion separately; no assumed cash or shipment
        P-->>L: Later actual payment succeeded or failed event
    end
    L->>L: Deduplicate concurrent handlers by Session and order
    L->>L: Apply actual inventory and approved fulfillment policy
    L-->>M: Separate quota, units, financial outcome and fulfillment
    Note over A,M: Reactivation, expiry, refund or subscription change needs separate authority
```

## ④ Comparison matrix: select the correct unit of control

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Completed-session quota | Limit configured checkout completions | Actual `completed_sessions` limit and link state | Not SKU units, people or settled payment count | Payment Link availability control | Platform/payment terms and configuration |
| Per-Session line items | Know purchased products and quantities | Retrieve all lines and actual order mapping | Multiple units/adjustable quantities invalidate one-session-one-unit assumptions | Checkout order content | Line reconciliation and inventory integration |
| Payment status/events | Determine actual payment outcome | Current Session/payment object and delayed-result events | Completion can precede success; redirect not reliable proof | Funds lifecycle | Processing, monitoring and recovery |
| Idempotent fulfillment | Provide each approved purchase once | Session-ID deduplication, order and fulfillment record | Link-ID dedup would merge separate purchases; concurrent callbacks possible | Service/WMS fulfillment | State, operations and exceptions |
| Link deactivation | Stop active URL use under supported link contract | `active=false` and accurate inactive message | Not a refund, stock release or blanket subscription cancellation | Link object | Review and support |
| Open Session expiry | Abandon an eligible individual checkout | Actual Session identity/status and native expiry result | Only open; not the same as parent-link change | Checkout lifecycle | Session management and reconciliation |

## ⑤ Cost and benefit: quota utilization is not conversion or collected revenue

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/payment-link-quota/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No concurrency, stock guarantee, conversion or fulfillment performance was measured.

- `Completed_checkouts = Distinct_native_completed_Checkout_Sessions_for_link`.
- `Units_committed = Sum(actual_order_line_quantities_under_merchant_policy)`, not the completed-session count.
- `Collected_cash = Actual_successful_financial_events`, not link count multiplied by list price.
- `C_total = Applicable_platform_and_payment_terms + Link_governance + Session_and_line_reconciliation + Inventory_integration + Fulfillment + Delayed_payment_exceptions`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no invented ROI.

**Official prices:** no numeric Payment Links, processing, tax or app fee schedule was verified. Documentation's one-session example is a configuration illustration, not a price, workload or measured outcome. Synthetic quantity, volume and operating time stay unspecified, not zero.

## ⑥ Launch checklist and official sources

- [ ] Identify whether the business limit concerns Sessions, units, people or money.
- [ ] Set the documented completed-session quota only for its actual meaning.
- [ ] Read current link configuration and native active state.
- [ ] Do not claim cross-channel inventory reservation from the quota.
- [ ] Retrieve all actual generated Session line items and quantities.
- [ ] Correlate each Session to the approved order.
- [ ] Deduplicate fulfillment by Session/order, not parent link alone.
- [ ] Handle repeated/concurrent redirect and webhook callbacks.
- [ ] Read payment_status and delayed success/failure events.
- [ ] Avoid browser-page-only fulfillment.
- [ ] Separate quota utilization from financial success and conversion.
- [ ] Treat metadata as correlation, not identity or payment proof.
- [ ] Separate parent-link deactivation from open-Session expiry.
- [ ] Do not infer refund/failure automatically restores quota.
- [ ] Review pending obligations and inventory before reopening sales.
- [ ] Authorize expiry, refund, reactivation and subscription actions separately; none executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Customize Payment Links](https://docs.stripe.com/payment-links/customize.md?dashboard-or-api=api): completed-session quota, automatic deactivation, fields and applicable link configuration.
- **S2** [Update Payment Link API](https://docs.stripe.com/api/payment-link/update): active URL semantics, metadata copying, line/configuration fields and restrictions.
- **S3** [Checkout/Payment Links fulfillment](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page): actual Session/line/payment checks, repeated concurrent calls, delayed results and webhook requirements.
- **S4** [Expire Checkout Session API](https://docs.stripe.com/api/checkout/sessions/expire): open-only expiry and actual Session outcome, distinct from link state.

AI-assisted original architecture synthesis. Merchant, inventory and payments owners approve actual link limits and lifecycle actions; none executed.
