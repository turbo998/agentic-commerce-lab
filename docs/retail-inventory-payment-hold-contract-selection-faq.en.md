# Retail inventory and payment holds: dual-hold architecture selection FAQ

**Language**: English | [中文](retail-inventory-payment-hold-contract-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 9  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/inventory/index.en.html)  
**Evidence**: Official sources and `synthetic` cases; overselling, payment success, cost and latency are `not_measured`.

## ① 📌 Selection conclusions

**Inventory reservations hold goods; payment authorizations hold funds. Neither proves an accepted or fulfilled order.** Manage stock, money and order states separately.

- **One Shopify merchant**: Keep native checkout. Inventory is checked during checkout and held when payment information is submitted; failed payment releases it.[S1]
- **Enterprise omnichannel**: Inventory Visibility can govern available-for-reservation across participating channels. A soft reservation returns an ID but does not immediately reduce physical SCM stock.[S2]
- **Custom commerce/eligible PSP**: Choose a reservation/authorization/capture Saga only after verifying interface and payment-method support.
- **Ownership**: One reservation authority per merchant/pool and one payment writer per order. Do not independently charge through a PSP when the platform owns payment.

**Capability watch**: Inventory Visibility docs, updated September 1, 2026, warn that sandbox and production defaults can differ.[S2] Stripe exposes actual `capture_before`; do not assume every authorization lasts seven days.[S3] No same-day release is claimed.

## ② 🎯 Business and architect Q&A

### Q1: Why can an “in stock” cart still fail?

Cart availability is not an exclusive hold. Other channels can sell during exploration; let native checkout revalidate rather than claiming a lock.

Omnichannel protection requires **all relevant channels** to use consistent reservation authority. Soft reservation reduces available-to-reserve while SCM on-hand can remain unchanged.[S2] Overselling is an explicit policy, not an agent's ad hoc choice.

### Q2: Why validate variant dimensions after a reservation API succeeds?

Pools can partition by site, location, color and size. Some Inventory Visibility configurations ignore unconfigured dimensions, with particular requirements for SCM integration.[S2]

Map known variants to reviewed dimensions; reject unknown fields, missing variants and incompatible pools. Platform success does not prove the exact buyer-requested variant was reserved.

### Q3: Inventory first or authorization first—and how do failures recover?

It depends on merchant capabilities, payment methods and scarcity. Inventory-first increases abandoned holds; authorization-first can expose funds holds on stockouts. Native platforms follow their contracts; custom Sagas explicitly choose and verify sequencing.

For eligible manual capture, validate approval and quote, reserve/authorize, verify order conditions, then capture. Do not capture against invalid stock. Captured money requires a refund, not a simple void. Use actual expiration with processing margin; payment expiry is not inventory expiry.

Read original reservation, payment and order IDs after timeout. Releasing inventory and repurchasing before establishing money state can duplicate allocation or charges. Releases/refunds can be asynchronous; do not promise instant bank-balance restoration.

## ③ 🧭 Visual architecture

Distinguish native checkout from a supported custom Saga.

```mermaid
flowchart TD
    A["Retail agent purchase"] --> B{"Native merchant checkout?"}
    B -->|Yes| C["Use merchant stock/payment lifecycle"]
    B -->|No| D{"Separate reservation and auth/capture supported?"}
    D -->|No| E["Supported payment or human handoff"]
    D -->|Yes| F["Select sequencing and business costs"]
    F --> G["Approval, current quote and exact dimensions"]
    G --> H["Dual hold / order / capture Saga"]
```

Stock, orders and money are independent domains.

```mermaid
flowchart LR
    U["Buyer approves current item and quote"] --> P["Transaction control"]
    P --> I["Inventory authority"]
    P --> F["Payment authorization"]
    I --> O["Merchant/ERP order"]
    F --> O
    O --> C["Conditional capture"]
    I --> R["Reservation/order/money reconciliation"]
    F --> R
    C --> R
    R --> H["Cancel, release, refund or human"]
```

This illustrates inventory-first only where interfaces support it.

```mermaid
sequenceDiagram
    actor Buyer
    participant Gate as Transaction control
    participant Stock
    participant PSP
    participant Order
    Buyer->>Gate: Approve current quote
    Gate->>Stock: Reserve exact variant and quantity
    Stock-->>Gate: Reservation ID and state
    Gate->>PSP: Authorize without capture
    PSP-->>Gate: Original payment ID and expiry
    Gate->>Order: Create for the same intent
    alt Conditions verified
        Gate->>PSP: Idempotent capture
    else Inventory/order invalid
        Gate->>PSP: Cancel authorization or handle actual money state
        Gate->>Stock: Ledger-governed release
    else Any outcome unknown
        Gate->>Order: Original-object readback/reconciliation
        Gate-->>Buyer: Processing, no duplicate purchase
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration effort | Risk boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Shopify checkout | Single merchant | Relatively lower | Cart is not exclusive reservation; native failure rules | Supported merchant channels/methods | Merchant/PSP agreement, unverified |
| Inventory Visibility | Omnichannel enterprise | Configuration, dimensions and adapters | Participating channels; soft/hard/physical distinctions | SCM and adapted channels | License + integration/operations, `not_measured` |
| Stripe manual capture | Eligible custom payments | Payment/order/cancellation mapping | Actual expiry; authorization is not fulfillment | Method/account eligibility | Acquiring and operations, unverified |
| Custom dual-hold Saga | Heterogeneous/multi-merchant | Highest; ledgers and recovery | Independent merchant ownership, readback and exceptions | Actual API support | Services, review, occupation and compensation |
| Copilot Studio / Foundry entry | Shopping/staff assistance | Licensing/models/tools | Models cannot extend stock or fund authority | Merchant/ERP/PSP adapters | Platform + models + connectors, `not_measured` |

No atomic multi-merchant reservation or universal auth/capture support is claimed.

## ⑤ 🧪 Cost and seven cards

```text
Complete order cost = retrieval/models + stock/order APIs + payment
                    + abandoned holds + review + cancellation/refund/reconciliation
Qualifying fulfillment = fulfilled orders meeting stock/money/approval conditions
                         / eligible purchase requests
Record reservation, authorization, acceptance, capture and fulfillment separately
Missing real data or denominator: not_measured, not zero inventory
```

Preregister suitable sequencing cohorts and retain stockouts, abandonment, challenges, timeouts and cancellations. Match merchants, scarcity, methods and regions; one API's success is not the full experience.

The [seven cards](../reports/2026-12-20-commerce-selection/inventory/index.en.html) define planned dimension, dual-hold and recovery checks without measured latency or overselling benefits.

## ⑥ 🛠️ Launch checklist

- [ ] Separate cart display from exclusive reservation.
- [ ] All relevant channels use consistent reservation authority.
- [ ] Review variant/dimension mappings.
- [ ] Verify unconfigured-dimension and sandbox/production behavior.
- [ ] Bind approval to current item, quantity, currency and amount.
- [ ] Verify payment-method support for chosen capture sequencing.
- [ ] Read actual expiry, not a universal seven-day assumption.
- [ ] Unknown stock/money/order outcomes require readback.
- [ ] Separate void, release, refund and fulfilled-order servicing.
- [ ] Include occupation, failures and review in TCO.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Shopify Checkout](https://help.shopify.com/en/manual/checkout-settings.md), official public Markdown.
- [S2 Inventory Visibility reservations](https://learn.microsoft.com/en-us/dynamics365/supply-chain/inventory/inventory-visibility-reservations), updated September 1.
- [S3 Stripe authorization/capture](https://docs.stripe.com/payments/place-a-hold-on-a-payment-method?locale=en-US).

AI-assisted research; verify target merchants, stock configuration, methods, eligibility and fund processing.
