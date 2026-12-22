# SaaS zero-initial invoices: payment-method setup is not first-payment collection

[中文](saas-zero-initial-invoice-setup-intent-lifecycle-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/zero-initial-setup/index.en.html)

## ① Summary: pending_setup_intent=null can be normal, while subscription cancellation does not clean up every pending setup

**Stripe automatically uses SetupIntents for subscriptions that need no initial payment; setup can succeed or be unnecessary without creating a charge.** The subscription's `pending_setup_intent` can then be null. Conversely, a pending setup does not automatically cancel just because the subscription ends. These are separate lifecycle facts. [S1][S2]

**Synthetic case:** a retail business starts a SaaS subscription whose first invoice is covered by a coupon or customer invoice balance. The agent must distinguish current zero-due service, future-payment permission, unresolved setup and later actual collection. No subscription, SetupIntent, payment method, charge, cancellation or customer message was operated.

This topic is **zero-initial-invoice setup and residual setup cleanup**, not generic free-trial retention, subscription pending plan updates or installment plans. Official primary bodies accessed **2026-12-23 BJT**. Actual account, payment-method, integration and API-version support require verification. An API example version is not a launch, GA, preview entitlement or pricing commitment.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: do not normalize setup, subscription and invoice states into paid

### Q1: why is a zero initial amount not necessarily a trial or missing payment?

S1 lists trials, usage-based billing, coupons and applied **customer invoice balance** as reasons a new subscription can need no immediate charge. It expressly distinguishes invoice balance from billing credit grants. Classify the actual invoice and applied balance source rather than labeling every zero-due invoice a free trial or a failed payment.

A SetupIntent saves/prepares a payment method for future use; S2 says **no charge is created** by setup. It is not a captured deposit, an amount reservation for the next invoice or proof that the next bill is paid. Current service access can legitimately follow an approved zero-due policy without pretending cash was collected.

`pending_setup_intent=null` under S1 can mean setup succeeded or no authentication/authorization was required. Null does not by itself prove a usable default method exists, a future invoice is collectible or a payment succeeded. Read the actual subscription/customer configuration and invoice/payment facts needed for the action.

### Q2: how should an agent handle unresolved setup without collecting credentials itself?

S1 distinguishes `requires_action` from `requires_payment_method`. The former needs customer participation in the provider's supported frontend flow; the latter generally needs a replacement method and an authorized default-method update. Neither is an instruction for an unattended agent to impersonate the customer or assert setup completed.

Use the established payment frontend to collect/confirm details. Keep card/bank data and setup client secrets out of model context, public reports and ordinary logs. The agent can explain the outstanding task and record native results without performing the sensitive customer step.

S2 requires permission for saving a method, distinguishes future on-session display from off-session payments, and describes agreement terms covering who can initiate payments, frequency and amount determination. `usage` configures the intended setup path; it is **not the customer's commercial consent or unlimited agent authority**.

S2 also says later authentication may still be required even after setup is optimized for future payments. Build a supported customer-return/recovery path instead of promising all later invoices are guaranteed to charge. This study makes no claims about defeating or evaluating authentication protections.

### Q3: what cleanup is appropriate after the subscription ends?

S1 says the pending SetupIntent does not cancel automatically with the subscription and recommends observing `customer.subscription.deleted` and canceling it **if needed**. Resolve the actual subscription-to-setup mapping and current state before proposing cleanup; an event is not blanket authority to cancel every setup or delete a customer's reusable payment method.

S3 permits cancellation only in `requires_payment_method`, `requires_confirmation` or `requires_action`. Cancellation abandons that setup; it is not a refund, subscription cancellation or reversal of a prior collected payment. A no-longer-cancelable state requires current-state handling, not repeated cancellation or a compensating charge.

For a SetupIntent owned by a **Checkout Session**, S3 says direct SetupIntent cancellation is not supported; use the supported Session-expiry path instead. The research did not execute either action. Do not copy the standalone/subscription cleanup route onto all Checkout flows.

Retain the actual final setup result, subscription status, default-method mapping and any current invoice obligation separately. After cancellation or a concurrency race, re-read native state. Future enrollment/charges require their own valid customer agreement and approved obligation; cleanup does not create one.

## ③ Three diagrams: zero-due classification, lifecycle mapping and authorized cleanup

Logical roles are shown without invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Subscription has no initial payment"] --> B["Read actual invoice and coupon/balance/trial cause"]
    B --> C{"Pending SetupIntent present?"}
    C -->|No| D["Setup succeeded or unnecessary; verify needed method/configuration separately"]
    C -->|Yes| E{"Native setup status?"}
    E -->|requires_action| F["Supported customer frontend participation"]
    E -->|requires_payment_method| G["Customer supplies method; approved mapping update"]
    E -->|Other| H["Read actual state, no assumed completion"]
    D --> I["Current zero-due policy versus later actual collection"]
    F --> I
    G --> I
    H --> I
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial enrollment control plane"]
        A["Agent enrollment proposal"] --> P["Approved service policy and future-payment agreement"]
        P --> U["Customer permission and supported payment frontend"]
    end
    subgraph DP["Setup and billing data plane"]
        U --> S["SetupIntent lifecycle"]
        B["Subscription and zero-due invoice"] --> M["Exact subscription/setup/default-method mapping"]
        S --> M
        M --> C["Current service entitlement under policy"]
        M --> I["Later real invoice and payment lifecycle"]
        B --> E["Subscription-ended event"]
        E --> R["Authorized state-aware setup cleanup"]
        M --> R
        R --> L["Native result and audit reconciliation"]
        I --> L
    end
```

### Authorization, setup and residual cleanup sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant U as Authorized customer
    participant S as Subscription adapter
    participant P as Provider frontend and setup adapter
    participant O as Commercial owner
    A->>S: Read zero-due cause, subscription and pending setup mapping
    alt Setup requires customer action or another method
        A-->>U: Explain supported customer task without exposing credentials
        U->>P: Complete approved provider setup flow
        P-->>S: Native setup result and actual mapping
    else Setup unnecessary or completed
        S-->>A: No pending setup; no charge inferred
    end
    opt Subscription ends with mapped unresolved setup
        S-->>A: Actual deleted event and current setup state
        A->>O: Exact cleanup scope and ownership
        O->>P: Supported state-appropriate cancel or Session-expiry authority
        P-->>S: Actual cleanup result
    end
    Note over A,S: Later invoice collection remains a separate authorized lifecycle
```

## ④ Comparison matrix: select a setup contract, not a paid flag

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Zero-due first invoice | Approved coupon, balance, trial or usage model | Actual invoice/balance source and subscription | Zero is not always trial; invoice balance not credit grant | Billing obligation | Applicable Billing and service terms |
| Subscription pending setup | Prepare later collection when no initial payment | Exact SetupIntent mapping and native status | Null can be normal; setup creates no charge | Subscription plus payment setup | Integration and setup recovery |
| Customer frontend remediation | Resolve action/method requirements | Hosted/established provider flow and authorized mapping | Agent does not impersonate user or handle secrets | Customer participation | Support and frontend operations |
| Future-use agreement | Valid on/off-session permission | Intended usage, consent, frequency and amount basis | Usage setting not consent; later action can still be required | Commercial permission plus provider setup | Governance and recovery |
| State-aware setup cancellation | Clean up an eligible abandoned setup | Exact ownership and supported cancelable status | Subscription end not automatic cleanup; not refund or method deletion | Setup lifecycle | Monitoring and exception handling |
| Checkout-owned setup cleanup | Abandon an eligible Session flow | Supported Session expiry rather than direct setup cancel | Not interchangeable with standalone cancellation | Checkout ownership boundary | Session management and review |

## ⑤ Cost and benefit: successful setup is not collected revenue

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/zero-initial-setup/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. We measured no first-charge success, conversion, recovery or setup latency.

- `Current_amount_due = Actual_native_invoice_balance_after_approved_adjustments`.
- `Collected_cash = Actual_payment_events`, excluding SetupIntent completion and zero-due invoice status as cash.
- `Cleanup_candidates = Mapped_pending_setups_with_actual_ended_subscription_and_supported_action`, subject to current ownership/state and authority.
- `C_total = Applicable_Billing_and_payment_terms + Consent_and_frontend_integration + Setup_monitoring + Cleanup_review + Later_collection_recovery`.
- `B_net = Verified_avoided_work_and_setup_errors - Incremental_cost - Verified_loss`; no invented ROI.

**Official prices:** no numeric SetupIntent, Billing or processing price list was verified. Zero initial invoice does not imply zero platform/operating cost. Synthetic amount, volume and task time remain unspecified, not zero.

## ⑥ Launch checklist and official sources

- [ ] Classify the actual zero-due invoice cause.
- [ ] Separate invoice balance from billing credit grants.
- [ ] Do not report setup completion as collected cash.
- [ ] Interpret null pending setup without inventing success/failure.
- [ ] Read actual default-method and customer/subscription mapping.
- [ ] Distinguish requires_action from requires_payment_method.
- [ ] Use supported customer frontend remediation.
- [ ] Keep credentials and client secrets out of model/public logs.
- [ ] Verify explicit on/off-session consent and amount/frequency agreement.
- [ ] Treat usage as configuration, not unlimited authority.
- [ ] Plan legitimate later customer authentication/recovery.
- [ ] Observe actual subscription end without assuming setup auto-cancellation.
- [ ] Identify the exact mapped setup and current cancelable status.
- [ ] Separate Checkout-owned Session expiry from direct setup cancellation.
- [ ] Preserve state after races; do not cancel unrelated reusable methods.
- [ ] Keep service access, setup, invoices and later payments separate; none operated.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Subscriptions with no initial payment](https://docs.stripe.com/billing/subscriptions/deferred-payment): zero-invoice causes, automatic setup, null pending state, action/method remediation and residual setup after subscription end.
- **S2** [Setup Intents API guide](https://docs.stripe.com/payments/setup-intents): no charge, future-use consent, usage configuration and possible later authentication.
- **S3** [Cancel SetupIntent API](https://docs.stripe.com/api/setup_intents/cancel): supported states, abandoned setup and Checkout Session ownership exception. Example version is not a release claim.

AI-assisted original architecture synthesis. Commercial, payments and service owners approve actual enrollment, setup cleanup and collection; none executed.
