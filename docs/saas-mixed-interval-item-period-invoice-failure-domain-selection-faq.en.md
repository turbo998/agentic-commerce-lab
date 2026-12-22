# SaaS billing agents: mixed item intervals share a subscription lifecycle, not necessarily an invoice

[中文](saas-mixed-interval-item-period-invoice-failure-domain-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/mixed-interval-lifecycle/index.en.html)

## ① Summary: annual access and monthly usage can share cancellation and dunning exposure

**Choose the subscription's commercial failure domain before combining billing intervals.** Stripe flexible billing supports different recurring intervals on one subscription. It generates combined invoices when item billing periods align and separate invoices when they diverge. However, cancellation applies to all items and dunning behavior is subscription-wide, including when a failed invoice covers only one item. [S1]

**Synthetic case:** a B2B SaaS sells annual base access plus monthly metered usage. An agent must explain each item's service period and invoices, and assess whether the commercial agreement permits a shared cancellation/recovery lifecycle. Fewer subscription objects do not prove simpler customer obligations.

This study is **mixed-interval grouping and shared lifecycle scope**, not the earlier contract-amendment trigger dates, generic retention previews or usage-ingestion topics. No subscription, migration, invoice, payment, cancellation or entitlement was operated.

Official primary bodies accessed **2026-12-23 BJT**. Mixed intervals require **flexible billing mode** and the documented API baseline **2025-06-30.basil or later**. The mixed-interval guide states that Checkout Sessions cannot create them and customer-portal retention coupons are unavailable for them. Billing-mode defaults differ by API version and Dashboard configuration; no release date, universal GA, platform SLA or price was inferred from version labels. Verify actual account, API/SDK, price intervals, collection path and contract.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: item cadence, subscription state and access policy are separate

### Q1: does one mixed-interval subscription produce one invoice on one renewal date?

No. Read each subscription item's `current_period_start` and `current_period_end`, plus actual invoice lines' service periods. Stripe says items track their own periods rather than relying on one shared top-level subscription period. Source examples and older integrations can contain top-level period fields; validate the actual pinned response schema instead of assuming they remain authoritative. [S1]

A monthly usage item can cycle without renewing an annual access item, while aligned boundaries can produce a combined invoice. Do not book the annual base again because a monthly invoice exists, or grant a full annual service period from the monthly line's end date. Preserve item identity, price/version, unit, interval/count, service period and invoice-line relationships.

Intervals are constrained: each item's interval must be a supported multiple of the shortest interval. The guide provides supported/unsupported combinations and equivalences; calendar months/years are not arbitrary fixed numbers of seconds. Do not validate mixed cadences by averaging every month to the same day count. Use supported provider validation and actual periods.

### Q2: can the agent cancel only monthly usage by canceling the subscription at its next end?

No. Canceling the subscription or schedule cancels **all** its items. The older `cancel_at_period_end` behavior defaults to the earliest item end; it cannot express the customer's intended item by itself. S1 documents `cancel_at` values `min_period_end`, `max_period_end`, `max_billed_until` or an explicit timestamp. Select by the authorized commercial outcome and read actual resulting timestamps; a timestamp choice still cancels the subscription, not one item. [S1]

S3 separately describes flexible-mode customer-portal cancellation using the maximum item period end when scheduled, with the explicit date not automatically following later item-period changes. Do not equate that portal path with the legacy earliest-period flag. A support agent must show which products stop and when, instead of hiding the difference behind “end of period.”

Removing a single item is a different authorized update, with proration/unbilled-usage implications. Flexible mode can generate usage invoice items on removal; schedule transition timing and `proration_behavior` affect invoicing. Review the actual update preview, period usage and resulting invoice state rather than treating removal as harmless label cleanup. Commercial approval for one item does not authorize canceling the whole bundle. [S3]

### Q3: how should shared dunning, migration and access policies influence selection?

The mixed-interval guide states there is one dunning behavior: a failed payment on an item-specific invoice can affect the entire subscription under configured cancellation/unpaid/past-due handling. Do not promise item-isolated recovery because invoices are separate. Conversely, do not claim every first payment failure immediately cancels all access; retry settings and current subscription state matter. [S1]

If annual and monthly products require independently managed cancellation, renewal or contractual treatment, evaluate separate subscriptions with deliberate application coordination. That is an architecture choice, not a guarantee of isolated cash, customer balance, tax or collection policies. If grouped, the service's entitlement/grace logic must reflect the actual contract and authoritative events, without fabricating a renewal or silently revoking independently owed service.

Migration from classic to flexible is **one-way**; Stripe says it cannot be migrated back. Defaults for new API-created subscriptions change to flexible for `2025-09-30.clover` and later; Dashboard defaults are configured separately, and changing a default does not migrate existing subscriptions. Use explicit mode and review behavior differences before changing the integration. A successful mode migration is not evidence that a mixed-interval Checkout Session or unsupported portal coupon now works. [S2][S3]

For trials/resumption, use actual item and collection state. S1 documents that resuming with unchanged anchor and no prorations can leave partial resumed periods unbilled, while resetting the anchor can require a resumption invoice. Do not infer a new charge or service-period boundary from the word `active` alone. These are documented behaviors, not tests performed here.

## ③ Three diagrams: grouping decision, lifecycle architecture and authorized sequence

Logical roles are text-labelled; no vendor icons are invented.

### Subscription grouping decision tree

```mermaid
flowchart TD
    A["Annual base plus monthly usage proposal"] --> B{"Shared cancellation and dunning acceptable?"}
    B -->|No| C["Evaluate separate subscriptions and explicit coordination"]
    B -->|Yes| D{"Flexible mode, API and interval combination supported?"}
    D -->|No or unknown| H["Review or supported alternative; no silent migration"]
    D -->|Yes| E{"Creation and self-service path supported?"}
    E -->|No| H
    E -->|Yes| F["Keep each item period and actual invoice lines"]
    F --> G["Preview authorized item or subscription action"]
    G --> I["Verify shared lifecycle and contractual access separately"]
    C --> I
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial control plane"]
        C["Customer agreement and product lifecycle policy"] --> A["Agent grouping or change proposal"]
        A --> V["Scope, mode, cadence and authority validation"]
    end
    subgraph DP["Billing and service data plane"]
        V --> S["Supported subscription adapter"]
        S --> P["Per-item service-period ledger"]
        P --> I["Actual invoice and line ledger"]
        I --> R["Payment and configured shared recovery state"]
        S --> L["Subscription-wide cancellation state"]
        P --> E["Contract-aware access and grace policy"]
        R --> E
        L --> E
        I --> F["Finance reconciliation and customer explanation"]
        E --> F
    end
```

### Authorization, item periods and shared recovery sequence

```mermaid
sequenceDiagram
    participant H as Commercial owner
    participant A as Agent
    participant L as Item and obligation ledger
    participant B as Billing adapter
    participant E as Service policy
    H->>A: Authorize grouping and product-specific lifecycle intent
    A->>B: Read mode, item periods, invoices and supported action path
    B-->>L: Actual item and subscription facts
    A->>H: Preview scope, dates and shared cancellation/recovery exposure
    H->>L: Approve exact supported action
    L->>B: Authorized item update or whole-subscription action
    B-->>L: Result and actual invoice/item/subscription state
    B-->>L: Later invoice-specific payment or retry outcome
    L->>E: Contract scope plus authoritative shared lifecycle facts
    E-->>L: Actual access/grace outcome
    L-->>A: Explain item service, invoice, recovery and access separately
```

## ④ Comparison matrix: grouping is a lifecycle decision, not just invoice formatting

| Path | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| One flexible mixed-interval subscription | Products deliberately share lifecycle | Supported cadence, item periods, actual combined/separate invoices | One cancellation/dunning domain; no mixed creation in Checkout Sessions | Subscription grouping, not independent product recovery | Billing, integration, recovery and service-policy work |
| Separate subscriptions | Contract needs separate cancellation/renewal treatment | Cross-subscription customer/product/order coordination | Not automatic cash/tax/credit isolation; manage duplicate provisioning | App coordinates commercial bundles explicitly | More object/workflow/reconciliation operations |
| Classic subscription | Existing same-cadence integration | Explicit classic mode where required | Mixed intervals unsupported; API defaults can change for new objects | Backward-compatible mode, not access to flexible-only features | Existing integration and migration planning |
| Item removal/update | Authorized change to one product | Exact item, preview, usage/proration and invoice readback | Not whole-subscription cancel; can generate unbilled-usage work | Item billing effect, not arbitrary contract waiver | Review, invoice correction and support |
| Portal/whole-subscription cancellation | Approved end of whole bundle | Actual path, explicit cancellation date and customer explanation | Portal and legacy earliest-end behavior differ; retention-coupon limit | All-item lifecycle, not a selective monthly-only action | Self-service integration and exception support |

## ⑤ Cost and benefit: invoices and item events are separate operating volumes

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/mixed-interval-lifecycle/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No subscription, dunning, migration or access case was executed.

- `C_total = Applicable_Billing_and_payment_terms + Item_period_integration + Invoice_reconciliation + Recovery_operations + Contract_aware_access + Migration_and_support`.
- `Invoice_volume = Actual_generated_invoices_in_observation_window`, not subscription count multiplied by an invented universal renewal factor.
- `Access_obligation(item, time) = Contract_and_current_authoritative_state`, not “latest invoice paid” or “all items end at the shortest period.”
- `B_net = Verified_avoided_work_or_errors - Incremental_cost - Verified_loss`; no retention gain, collection lift, model latency or ROI was measured.

**Official list prices:** no numeric Billing/payment/implementation price schedule was verified for this grouping decision. Provider tutorial amounts are examples, not current vendor fees or a customer offer. Synthetic usage/prices and event counts are unspecified; missing costs are not zero.

## ⑥ Launch checklist and official sources

- [ ] Decide whether products may share cancellation and dunning.
- [ ] Verify actual mode, API/SDK and supported interval combination.
- [ ] Preserve calendar intervals rather than fixed-second month approximations.
- [ ] Use per-item period and invoice-line data, not an assumed shared renewal.
- [ ] Support combined and separate invoices without duplicate annual billing.
- [ ] Confirm the real creation path; do not assume Checkout mixed intervals work.
- [ ] Check portal retention-coupon and cancellation-path limitations.
- [ ] Show all affected products and exact dates before whole-subscription cancel.
- [ ] Distinguish item removal from canceling the full subscription/schedule.
- [ ] Preview unbilled usage/prorations and inspect actual invoices after updates.
- [ ] Test intended shared retry/unpaid/past-due/cancellation policy under separate authorization.
- [ ] Bind entitlements/grace to real contracts and authoritative state.
- [ ] Review one-way migration and new-object defaults separately.
- [ ] Do not migrate all existing objects merely because a Dashboard/API default changed.
- [ ] Reconcile trial/resume periods without assuming active means newly charged.
- [ ] Preserve unknown outcomes and retry identities; none of these live tests ran here.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Stripe mixed-interval subscriptions, API variant](https://docs.stripe.com/billing/subscriptions/mixed-interval.md?dashboard-or-api=api): item periods, invoice grouping, shared cancellation/dunning, interval validation, trials and limitations.
- **S2** [Enable flexible billing mode](https://docs.stripe.com/billing/subscriptions/billing-mode): required versions, API/Dashboard defaults, one-way migration and existing-subscription distinctions.
- **S3** [Compare classic and flexible modes](https://docs.stripe.com/billing/subscriptions/billing-mode/compare): original-debit prorations, usage removal, portal cancellation and other integration differences.

AI-assisted original architecture synthesis. Billing, contract and service-access decisions require accountable commercial/finance review.
