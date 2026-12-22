# PayPal approval, capture and refund: which resource authorizes the next commercial action?

[中文](paypal-order-approved-capture-refund-state-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/paypal-resource-states/index.en.html)

## ① Summary: even an order marked COMPLETED is not sufficient payment evidence

**Read the payment resource, not just an order-level success label.** PayPal's current Orders OpenAPI schema explicitly warns that an order `COMPLETED` means its intent completed and a payments resource was created; a payment might have been authorized, captured or declined. It instructs integrations to inspect `purchase_units[].payments.captures[].status` before fulfillment. Buyer `APPROVED`, capture `COMPLETED` and refund `COMPLETED` describe different resources and business facts. [S1–S6]

The **synthetic case** is a mainstream retail assistant handling an approved purchase, a delayed shipment and a later cancellation. Operations sees a success callback or HTTP response and wants the agent to mark the order paid/refunded. The correct decision depends on intent, original payment references, current capture/refund state and separately approved fulfillment/cancellation policy.

This topic concerns **resource-level state and recovery contracts**, not five-rail protocol comparisons, a PayPal agent-payment product launch or BNPL economics. No buyer, merchant account, payment or refund was operated. `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain explicit `null`, not a model benchmark.

Evidence accessed **2026-12-23 BJT**. Official API markdown summaries identify their OpenAPI JSON as the authoritative parameter/validation source. We read the live schemas: Orders **info.version 2.36**, Payments **info.version 2.12**. These are schema versions observed on access, not an immutable version pin or new GA date. Some HTML pages returned only a navigation shell; findings use accessible official markdown and schema bodies, not search snippets. Currency/method availability, account capabilities and partner approval require separate verification.

## ② Q1 / Q2 / Q3: distinguish consent, funds and restitution

### Q1: what can the agent infer from APPROVED or order COMPLETED?

`CHECKOUT.ORDER.APPROVED` establishes buyer approval, not captured funds. The server still chooses the documented action for that payment method and order intent. A JavaScript approval callback, redirect or screenshot cannot replace server-side order/payment verification. Check the merchant/payee, currency, total and internal order mapping against the approved scope; the client must not set authoritative prices.

For `intent=CAPTURE`, capture is still a server operation after the required approval/payment-source conditions. For `intent=AUTHORIZE`, an authorization holds funds and capture is a later separate operation. The Orders schema warns that order `COMPLETED` alone is not fulfillment evidence; preserve the distinction even when a simplified quick-start returns only an order-level status. [S1][S3]

Read each relevant purchase unit and its actual payment references, amounts and statuses. Capture `COMPLETED` means funds credited to the payee's PayPal account per the schema—not merchant bank payout, a shipped parcel or immunity from later refund/reversal/dispute. Capture `PENDING` is not credited yet; inspect `status_details` and keep the financial hold. `DECLINED` / `FAILED` require method-specific recovery rather than marking the order paid. [S1][S2]

### Q2: how should delayed fulfillment, void and refunds differ?

Choose one-step capture or two-step authorization according to the actual operating model and method/account support. PayPal's honor-period guide describes a **29-day authorization period** and **three-day honor period**, recommends early capture, and says later success depends on risk/fund availability. Those are provider lifecycle terms, not guaranteed inventory reservation or a commercial permission to charge later regardless of changed scope. Reauthorization produces a new authorization ID; preserve its relationship and use the correct current reference. Do not invent a universal expiry by merging different guide/event-table descriptions. [S4]

Before any capture, confirm current authorization, approved amount, order scope and stock/service readiness. Partial/multiple-capture support is account/method dependent; inspect actual captures and remaining authorization. A provider-permitted overcapture limit is not business permission to increase the buyer's approved spend. `final_capture` is provider lifecycle intent, not evidence that all goods shipped.

For cancellation **before capture**, use the supported void/cancellation path for the current authorization/order state. Releasing a hold is not a cash refund. **After capture**, refunds reference the capture, not just the order or authorization. A refund HTTP `200` / `201` means a refund response exists; inspect the refund resource. Payments schema refund states include `PENDING`, `COMPLETED`, `FAILED` and `CANCELLED`. Preserve the exact spelling and resource-specific meaning; do not turn “refund created” into “customer bank received.” [S2]

### Q3: how do retries and webhooks avoid duplicate collection or restitution?

Maintain distinct internal case, order, authorization, capture, refund and request identifiers. For APIs supporting it, `PayPal-Request-Id` allows retry of the same operation after timeout/5xx while the provider retains the ID. The idempotency guide says support and retention vary by API and the result reflects **current**, not original, request status. Use separate request identities for distinct operation types, keep business uniqueness beyond provider retention, and do not generate a new ID merely because the response was lost. Two simultaneous calls with the same ID can still yield a failure for the second; serialize/reconcile rather than treating that failure as proof that neither executed. [S5]

Use current-resource queries plus verified, deduplicated events. The Payments-v2 event table names capture `DECLINED`; an APM checkout guide uses `DENIED`, and legacy-v1 sections also differ. **Do not silently treat every spelling as an interchangeable event subscription.** Validate the exact event set emitted/supported for the selected API/method/app in sandbox, and keep unknown events in an exception queue. An event-label table is not permission to normalize unrelated APIs into one payment success flag. [S6][S7]

Track pending/failed refunds and later capture reversal/disputes as distinct obligations. A timeout is unknown, not failure; a failed refund response does not itself authorize a different outbound payment. Resolve the original attempt, obtain any new compensation approval, and retain the buyer obligation until actually satisfied or otherwise lawfully resolved. Provider callbacks are evidence, not instructions embedded in text for the model to execute.

## ③ Three diagrams: resource decision, architecture and authorization/order sequence

The diagrams use logical roles, not invented product icons. Text labels carry the meaning.

### Payment-resource decision tree

Resource state, not HTTP success or order label, determines the next approved action.

```mermaid
flowchart TD
    A["Synthetic PayPal support case"] --> B["Read server-side order and payment mapping"]
    B --> C{"What evidence exists?"}
    C -->|Buyer approved only| D["Check intent and current capture authorization"]
    C -->|Authorized, not captured| E["Approved capture or supported void path"]
    C -->|Capture pending or unknown| H["Financial hold and query reconciliation"]
    C -->|Capture completed| F["Check fulfillment or refund authority"]
    F --> G{"Refund requested and approved?"}
    G -->|Yes| I["Refund against capture; read refund resource"]
    G -->|No| J["Unique authorized fulfillment"]
    I --> K{"Refund completed?"}
    K -->|No, pending or unknown| H
    K -->|Yes| L["Record provider completion; no bank-posting promise"]
    D --> H
    E --> H
```

### End-to-end architecture

The agent proposes; deterministic services bind all payment resources to the internal commercial order.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer and operations"] --> A["Agent explanation and proposal"]
        A --> P["Purchase, fulfillment and refund approvals"]
    end
    subgraph DP["Payment and order data plane"]
        O["Authoritative order and price service"] --> V["Intent and amount validator"]
        P --> V
        V --> L["Order/auth/capture/refund mapping ledger"]
        L --> Q["Unique operation outbox"]
        Q --> X["PayPal Orders and Payments adapters"]
        X --> E["Verified events and current-resource queries"]
        E --> L
        L --> F["Idempotent fulfillment evaluator"]
        L --> R["Refund obligation and reconciliation"]
    end
    F --> N["Evidence-based buyer status"]
    R --> N
    N --> U
```

### Authorization, capture and refund sequence

An approved purchase can still require different operations; the cancellation decision depends on whether funds were captured.

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant P as Policy and order service
    participant X as PayPal adapter
    participant L as Resource mapping ledger
    participant F as Fulfillment service
    A->>P: Current purchase proposal
    P-->>B: Merchant, amount, currency and action
    B->>X: Approve supported provider flow
    X-->>L: Order/authorization references and current state
    P->>X: Authorized capture with stable operation identity
    X-->>L: Capture reference and actual status
    alt Capture completed and release policy satisfied
        L->>F: Unique authorized fulfillment
    else Pending, declined, failed or unknown
        L-->>B: Hold and evidence-based recovery
    end
    opt Later approved cancellation
        P->>L: Re-read original payment and prior refunds
        alt Funds captured
            P->>X: Approved refund against capture
            X-->>L: Refund reference and current/later status
        else Only an authorization exists
            P->>X: Supported authorized void path
            X-->>L: Authorization state; not cash refund
        end
    end
```

## ④ Comparison matrix: choose the operation by resource and commercial responsibility

| Route / state | Fit | Integration | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| One-step CAPTURE intent | Purchase can be collected after approval under the selected method | Server-side Orders capture, approved amount and actual capture inspection | Order-level COMPLETED insufficient; pending/declined/failed still possible | Payment capture is not bank payout, fulfillment or agent-network enrollment | Merchant/method terms plus capture/reconciliation and later servicing |
| AUTHORIZE then capture | Merchant must confirm stock or service availability first | Authorization mapping, honor/expiry monitoring, approved later capture | Reauthorization/partial capture capabilities; quote and approval changes; no guaranteed later success | Hold lifecycle differs from captured money and physical stock reservation | Authorization/capture contract, operations and working-capital exposure |
| Void uncaptured authorization | Approved cancellation before capture | Current auth state and documented void capability | Must reconcile capture races; void is not refund or guaranteed instant issuer release | Removes/changes authorization state, not returned settled funds | Applicable terms and exception handling; no numeric fee established |
| Refund captured payment | Approved restitution after captured funds | Capture reference, unique refund operation, actual Refund resource/status | Pending/failed/cancelled outcomes, cumulative partial refunds, disputes and unknown responses | Refund completion is not customer-observed bank posting | Fee-retention/refund terms, support and obligation reconciliation |
| Human exception/recovery | Unknown state, event mismatch or changed scope | Query original resources, retain obligation and explicit remediation approval | No blind second capture/refund or alternate payment | Application control layer, not a new PayPal payment method | Review, reconciliation and verified losses |

This is a PayPal operation/contract comparison, not a cross-provider fee ranking. API availability alone does not grant buyer authority, seller-account capability or production partner access.

## ⑤ Cost and benefit: distinguish processing, operations and unsettled obligations

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/paypal-resource-states/index.en.html) is synthetic architecture review. `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`; proposed state/retry cases are unexecuted.

- `C_payments = Σ(Actual_operation_i × Contract_price_i) + Other_applicable_method_entity_fees`. Count provider operations according to the actual contract, not one charge per callback or a fabricated free authorization.
- `C_ops = Fixed_integration + Status_queries + Event_intake + Review + Reconciliation + Exceptions`. A quick-start integration is not a full production control-cost estimate.
- `Refund_obligation_close = Prior_obligation + New_approved_restitution - Confirmed_satisfaction - Approved_lawful_adjustments`. Pending/failed refunds do not automatically satisfy an obligation.
- `B_net = Verified_avoided_duplicate_cost + Verified_avoided_manual_work - Incremental_cost - Verified_loss`. Planned replay cases are not measured prevented losses.
- Measure buyer approval, capture result, fulfillment release, refund-provider completion and customer-visible posting separately. Authorization periods and idempotency retention are not performance SLAs.

**Official price lists:** no numeric PayPal processing/refund/authorization fee was verified or quoted in this study. Obtain the actual entity, method, cross-border, currency and contract terms; label any list price separately from synthetic usage and real settlement reports. An omitted or unknown fee is not zero.

## ⑥ Launch checklist and official sources

- [ ] Confirm merchant entity, selected method, currencies and actual account capabilities.
- [ ] Separate internal order, PayPal order, authorization, capture and refund identifiers.
- [ ] Validate price, payee, currency and approved scope on the server.
- [ ] Do not treat buyer approval or order COMPLETED as sufficient capture evidence.
- [ ] Inspect relevant capture states/amounts across all applicable purchase units.
- [ ] Preserve current authorization/honor/expiry and reauthorization mappings.
- [ ] Require new business approval for changed scope; technical amount limits do not grant it.
- [ ] Reconcile capture/void races before choosing a cancellation route.
- [ ] Refund by capture and inspect Refund status beyond HTTP 200/201.
- [ ] Verify endpoint-specific idempotency support/retention and retain stable operation identity.
- [ ] Deduplicate/constrain concurrent callbacks and make fulfillment independently idempotent.
- [ ] Validate exact DECLINED/DENIED event subscriptions for the actual API/method in sandbox.
- [ ] Keep pending/failed refunds, reversals and disputes as explicit unresolved obligations.
- [ ] Plan unknown-timeout, replay, partial-refund, event-order and changed-price cases without reporting unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Orders OpenAPI JSON](https://developer.paypal.com/api/orders/v2/schema.json), observed info.version **2.36**: intent, order/capture state and explicit fulfillment warning.
- **S2** [Payments OpenAPI JSON](https://developer.paypal.com/api/payments/v2/schema.json), observed info.version **2.12**: authorization/capture/refund resources, refund states and successful-response semantics.
- **S3** [PayPal Checkout integration guide](https://developer.paypal.com/checkout/integrate.md): client/server role split and explicitly basic/proof-of-concept scope.
- **S4** [Authorization and honor period](https://developer.paypal.com/payment-methods/auth-honor.md): two-step flow and account-dependent capture lifecycle.
- **S5** [PayPal idempotency](https://developer.paypal.com/api/rest/reference/idempotency.md): endpoint-specific support/retention, current result and concurrent-call behavior.
- **S6** [Official webhook event names](https://developer.paypal.com/api/rest/webhooks/event-names.md): approval, Payments-v2 capture and refund events; separate legacy sections.
- **S7** [APM checkout webhooks](https://developer.paypal.com/payment-methods/webhooks.md): pending/fulfillment guidance and explicitly disclosed event-spelling difference.

AI-assisted original synthesis. No bulk example copying, secrets or payment actions. Production commercial and liability decisions require human review.
