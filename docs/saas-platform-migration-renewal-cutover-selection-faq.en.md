# SaaS billing migration: continuity without duplicate renewals

**Language**: English | [中文](saas-platform-migration-renewal-cutover-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 11  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/subscription-migration/index.en.html)  
**Evidence**: Official sources and `synthetic` cases; migration success, retention, cost and latency are `not_measured`.

## ① 📌 Selection conclusions

**Copying a customer is not moving a subscription; stopping source billing is not customer cancellation.** Separate identity mappings, method eligibility, billing takeover and access continuity.

- **Eligible Lemon → Managed Payments**: Prefer the guided process, verify exceptions and avoid independently creating another auto-charging subscription.[S1]
- **Unsupported methods**: Use supported customer-action flows. PayPal cannot transfer to MP; India-issued cards and other cases have extra steps.[S1][S2]
- **Other providers/custom Billing**: Payment-data migration and subscription import are separate. Use authorized secure channels, not model-visible PANs or tokens.[S3]
- **Entitlements/fulfillment**: Preserve licenses, activations and access; verify billing, delivery and refund/dispute rules independently.[S4]

**Capability watch**: The fulfillment guide states that source expired in `subscription_migrated` can mean **source billing stopped and Stripe takes over the next cycle**, not cancellation.[S4] A universal expired-to-license-revocation rule is wrong.

## ② 🎯 Business and architect Q&A

### Q1: Why not copy all customers and immediately create subscriptions?

Map customers, prices, periods, payment sources and tax configuration; source billing can remain active. Subscription creation can be incomplete and is not automatic entitlement evidence.[S3][S5]

The official process provides eligible notices/migration, not arbitrary token copying. Many card subscriptions avoid re-entry, but PayPal, India-issued cards and Cash App Pay differ.[S1] Do not infer eligibility from language or nationality.

### Q2: How do we prevent duplicate billing and broken licenses?

Key the migration ledger to original subscription ID with target IDs, mappings, current billing authority and batch state. Do not compete with official-tool steps. Read both systems before retrying, not a second target subscription after timeout.

Switch billing on **verified takeover**, and access on **entitlement policy and actual events**. Do not cancel every source first or let two unknown authorities renew. Preserve license/activation semantics in governed storage, never public search/model context.

### Q3: Why not revoke service when the source becomes expired?

Interpret the source event. Lemon's migration expired means source charging stopped, with Stripe taking the next cycle.[S4] Actual cancellation, refunds, disputes and licensing changes follow separate rules.

Stripe subscription-created, invoice-paid and entitlement events differ.[S5] Preserve price/payment/access states; duplicated or reordered events cannot issue extra keys, emails or refunds. MP payment-method updates have designated customer-portal restrictions rather than every ordinary Billing API operation.[S6]

## ③ 🧭 Visual architecture

Choose migration by eligibility and customer action.

```mermaid
flowchart TD
    A["Existing SaaS migration"] --> B{"Official migration supported?"}
    B -->|Yes| C["Verify methods, periods, notices and fulfillment"]
    B -->|No| D["Alternative or new customer subscription/authorization"]
    C --> E{"Customer action needed?"}
    E -->|Yes| F["Secure portal/authorization handoff"]
    E -->|No| G["Approve batch and official migration"]
    F --> G
    D --> H["Avoid duplicate billing; preserve valid access"]
    G --> H
```

Billing authority and entitlements have separate ledgers.

```mermaid
flowchart LR
    S["Source customer/subscription/price"] --> M["Mapping and migration ledger"]
    M --> P["Method eligibility and notices"]
    P --> B["Approved batch"]
    B --> O["Source Billing"]
    B --> N["Target Billing"]
    O --> R["Takeover readback"]
    N --> R
    R --> E["Entitlement/license ledger"]
    E --> C["Customer access and support"]
```

Takeover is not cancellation.

```mermaid
sequenceDiagram
    participant Gate as Migration service
    participant Old as Source Billing
    participant New as Target Billing
    participant Access
    Gate->>Old: Read source and supported migration state
    Gate->>New: Official flow or authorized import
    New-->>Gate: Target IDs / processing
    alt Unknown outcome
        Gate->>Old: Read source subscription
        Gate->>New: Read target correlation
        Gate-->>Access: Preserve known valid access per policy
    else Verified takeover
        Old-->>Gate: subscription_migrated / source billing stopped
        Gate->>Access: Change billing source, not expired-as-cancel
        New-->>Gate: Actual future billing/entitlement events
        Gate->>Access: Apply payment/refund/cancellation policy
    end
```

## ④ 📊 Migration selection matrix

| Path | Fit | Integration effort | Continuity boundary | Eligibility/ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Official Lemon → MP | Eligible merchants/subscriptions | Qualification, notices, mappings and fulfillment | Method exceptions and official takeover; no duplicate custom flow | Actual account/product/customer eligibility | Qualified promotion/processing, not permanent universal rate |
| Stripe Billing API import | Authorized subscription/data migration | Prices, periods, payment data and tax | Ordinary Billing versus MP constraints; payment/state readback | Supported imports and Billing | Processing/Billing/migration/operations, `not_measured` |
| Customer resubscription | Nonautomatic cohorts | Notices, portal and support | Explicit acceptance, no dual billing/access gap | Method/region-specific | Purchase/support/churn cost, unmeasured |
| Other provider/MoR | Eligibility or feature gap | Highest; systems and contracts | New responsibility, portable data and customer action | Target agreement and secure migration | Transactions, migration, fulfillment and support |
| Copilot Studio / Foundry | Staff orchestration/explanation | Platform/connectors/business services | No card data; not batch approval or billing authority | Configured Billing/CRM/portals | Platform + models + tools, unmeasured |

Public tools do not establish automatic migration of every method in an account.

## ⑤ 🧪 Continuity, cost and seven cards

```text
Migration TCO = mappings + notices/actions + parallel operation
              + fulfillment/license replacements + reconciliation/refunds/disputes
              + review and operations
Safe takeover = verified, correct-access, non-duplicate-billed takeovers
                / eligible subscriptions
Count notices, actions, target creation, takeover and access separately
Missing evidence/denominator: not_measured; copied customers are not migrations
```

Pilot by method, period and product. Include actions, failures, duplicates and humans. Official notice windows are process requirements, not API latency or universal legal windows.

The [seven cards](../reports/2026-12-20-commerce-selection/subscription-migration/index.en.html) define takeover/access acceptance. No merchant data, hub or actual subscription operation was accessed.

## ⑥ 🛠️ Launch checklist

- [ ] Validate identity, subscription, price and period mappings separately.
- [ ] Verify method exceptions, not language-based assumptions.
- [ ] Keep payment data out of public search/models.
- [ ] Record notices and enterprise/merchant batch approval.
- [ ] Use stable source-target migration correlation.
- [ ] No blind source cancellation or duplicate target creation.
- [ ] Distinguish migrated-expired from customer cancellation.
- [ ] Preserve licenses, activations and historical access.
- [ ] Duplicate/reordered events cannot duplicate keys, emails or refunds.
- [ ] Replace historical access/support before shutdown and review full TCO.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Migration guide](https://docs.lemonsqueezy.com/migration).
- [S2 Wind-down FAQ](https://docs.lemonsqueezy.com/migration/faq).
- [S3 Billing import](https://docs.stripe.com/billing/subscriptions/import-subscriptions?locale=en-US).
- [S4 Fulfillment migration](https://docs.lemonsqueezy.com/migration/digital-fulfillment).
- [S5 Subscription events](https://docs.stripe.com/billing/subscriptions/webhooks?locale=en-US).
- [S6 Managed Payments constraints](https://docs.stripe.com/payments/managed-payments/how-it-works?locale=en-US).

AI-assisted research; verify customer actions, migration authorization, contract and region requirements.
