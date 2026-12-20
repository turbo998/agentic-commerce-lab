# Cross-border digital checkout: Stripe Managed Payments versus Paddle MoR selection

**Language**: English | [中文](cross-border-digital-mor-managed-payments-paddle-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 10  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/mor/index.en.html)  
**Evidence**: Prices are `official_list_price`, illustrations `synthetic`, and actual costs/conversion/payment success `not_measured`.

## ① 📌 Selection conclusions

**A merchant of record changes transaction responsibility and buyer experience, not just a PSP API.** Digital SaaS, physical goods, professional services and marketplaces need different paths.

- **Eligible Stripe digital-product sellers**: Evaluate Managed Payments through supported Checkout/Payment Links, not arbitrary Payment Intents or Connect replacement.[S1][S2]
- **New eligible digital businesses**: Evaluate Paddle's checkout/billing model with qualification, methods, fulfillment and enterprise-contract needs.[S3]
- **Physical goods, human professional services and marketplaces**: The label “AI SaaS” does not establish Managed Payments eligibility.[S2]
- **Lemon Squeezy**: Not a new long-term candidate. Its official guide states new signups stopped and transaction processing, including renewals, ends **March 31, 2027**.[S4]

**Industry capability/migration watch**: The guide lists tooling launch **December 2, 2026**, recommends starting by **mid-January 2027**, and describes fulfillment, licensing, affiliates, notices and method differences.[S4][S5] No merchant hub or account eligibility was tested.

## ② 🎯 Business and architect Q&A

### Q1: Why not share one MoR switch across retail goods, consulting and agent subscriptions?

Managed Payments supports eligible automated digital products but excludes physical goods, professional services and live events; direct sales and distribution rights matter.[S2] Automated AI software differs from one-to-one consulting. Buyer approval is not automatically human-delivered professional fulfillment.

Verify **merchant location, customer country, product, integration, methods and tax coverage** independently. Buyer acceptance in a country does not establish seller registration or complete tax coverage. Product classification requires appropriate commercial/legal/tax review, not a model choosing a favorable code.

### Q2: Why retain fulfillment, entitlements and product support with MoR?

Managed Payments uses Link for transaction support while developers retain product support; file/license fulfillment is not automatically included in migration.[S1][S5] Payment, subscription, licensing and product access need separate evidence.

Statements, receipts and customer management change. Enterprise approvals tied to the old payee require policy review of new MoR identity and contract scope; this is not a universal legal reauthorization claim. The official migration process supports many card subscriptions with exceptions for PayPal and India-issued cards.[S4]

MoR can also handle refunds/disputes. Read actual platform money state to prevent duplicate compensation; a product-service agent is not the sole refund authority.

### Q3: Why not rank 3.5% against 5% + $0.50 directly?

Managed Payments uses an **add-on**: standard 3.5% plus processing, subscription Billing and other applicable fees, on amounts including indirect tax.[S5][S6] Paddle lists 5% + $0.50 per standard checkout and includes payments, billing, tax and associated services.[S3]

The 1.5% offer for eligible Lemon Squeezy migrations expires **December 1, 2027** and still adds processing; it is not a permanent new-merchant rate.[S4] The fetched Stripe pricing page redirected to Japan with a regional processing example; do not generalize it worldwide.

Compare matched amounts/tax bases, countries, methods, subscription/support scope, fulfillment, review, refunds, disputes, FX and migration. List prices are not measured bills.

## ③ 🧭 Visual architecture

Verify business shape and access before MoR selection.

```mermaid
flowchart TD
    A["Cross-border digital sales"] --> B{"Product and merchant eligible?"}
    B -->|Unverified or no| C["Direct PSP with own compliance/operations or alternative"]
    B -->|Yes| D{"Existing Lemon Squeezy?"}
    D -->|Yes| E["Eligibility, methods, fulfillment and migration window"]
    D -->|No| F["Managed Payments vs Paddle capabilities and full TCO"]
    E --> G["Approval, entitlements and money reconciliation"]
    F --> G
```

MoR and product delivery have separate responsibilities.

```mermaid
flowchart LR
    U["Buyer / enterprise approval"] --> A["Agent and quote"]
    A --> P["Product, merchant and country eligibility"]
    P --> M["MoR checkout"]
    M --> T["Covered tax/transaction handling"]
    M --> E["Transaction/subscription events"]
    E --> F["Own fulfillment, licensing and entitlements"]
    E --> R["ERP/CRM and money readback"]
    F --> C["Product support"]
    T --> S["MoR transaction support"]
    S --> R
```

Migration approval is not a new-purchase payment.

```mermaid
sequenceDiagram
    participant Owner as Merchant owner
    participant Gate as Migration/purchase control
    participant Legacy
    participant MOR as New MoR
    participant App as Entitlements/fulfillment
    Owner->>Gate: Review qualification, contract, customers and gaps
    Gate->>Legacy: Read migration eligibility and mappings
    Gate->>MOR: Prepare supported official flow
    Gate->>App: Verify fulfillment/license mapping
    alt Unsupported method or scope
        Gate-->>Owner: Customer action or alternative
    else Eligible and approved
        Owner->>Gate: Approve batch and timing
        Gate->>MOR: Supported migration/purchase
        MOR-->>Gate: Actual transaction/subscription state
        Gate->>App: Apply verified events
    end
```

## ④ 📊 Selection matrix

| Option | Fit | Integration effort | Responsibility boundary | Eligibility/ecosystem | Official price / cost |
|---|---|---|---|---|---|
| Managed Payments | Eligible direct digital sales | Checkout, Billing, fulfillment and qualification | Link transactions; own product support/delivery; not Connect | Merchant countries, methods and tax scope | Standard 3.5% add-on plus processing/Billing, `official_list_price` |
| Paddle | Eligible digital products/subscriptions | Products/prices, checkout and events | MoR versus application fulfillment; special enterprise needs verified | Eligible businesses and methods | Standard 5% + $0.50/checkout; custom agreements |
| Lemon Squeezy migration | Existing merchants | Notices, mappings and replacements | Processing deadline and unsupported methods; not new projects | Official eligibility and alternatives | Eligible 1.5% MP add-on through 2027-12-01, plus processing |
| Direct PSP / own compliance | MoR-ineligible or greater contract control | Highest operational ownership | Own applicable compliance, support and reconciliation; Tax API is not MoR | PSP and legal-entity specific | Processing + tax + disputes + review/operations, unmeasured |
| Copilot Studio / Foundry | Buying/selling entry point | Licenses, models and business adapters | Does not replace qualification, MoR contract or payment approval | Supported ERP/CRM/checkout | Platform + models + tools, `not_measured` |

No vendor customer revenue-lift claim is treated as experimental evidence.

## ⑤ 🧪 Cost illustration and seven cards

Assume a **$100 billable base**, calculating only these published items:

| Item | Calculation | Synthetic result |
|---|---|---:|
| Standard MP add-on | 100 × 3.5% | $3.50 plus processing/etc. |
| Eligible migration promotion | 100 × 1.5% | $1.50 plus processing/etc. |
| Paddle standard checkout | 100 × 5% + 0.50 | $5.50 |

Not final same-country/method bills. Verify bases, contracts, extras and FX. Unknown processing fees are not zero; do not add already-included processing again to Paddle's fee.

```text
Complete TCO = contractual transaction fees + fulfillment/entitlements
             + review/operations + refund/dispute/FX + migration
Track pass-through tax separately; different fee bases are not interchangeable
Actual total cost or conversion without data: not_measured
```

The [seven cards](../reports/2026-12-20-commerce-selection/mor/index.en.html) distinguish official prices, synthetic amounts and unknown outcomes in sealed `report.json`. No migration or payment was executed.

## ⑥ 🛠️ Launch checklist

- [ ] Classify digital, human service, physical and marketplace products.
- [ ] Separately verify merchant/customer locations, methods and tax scope.
- [ ] Confirm actual checkout/subscription/platform support.
- [ ] Align MoR identity, statements, contract and enterprise approval.
- [ ] Plan fulfillment, licensing, affiliates and notifications.
- [ ] Handle PayPal/India-card exceptions through supported flows.
- [ ] Include promotion eligibility, expiry, fee bases and extras.
- [ ] Reconcile self/platform refunds and disputes.
- [ ] Verify renewal and entitlement cutover without dual charging.
- [ ] Assign legal/tax/support/operations ownership; include failures in TCO.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Managed Payments operations](https://docs.stripe.com/payments/managed-payments/how-it-works?locale=en-US).
- [S2 Eligibility](https://docs.stripe.com/payments/managed-payments/eligibility?locale=en-US).
- [S3 Paddle pricing](https://www.paddle.com/pricing).
- [S4 Lemon Squeezy migration](https://docs.lemonsqueezy.com/migration).
- [S5 Comparison](https://docs.lemonsqueezy.com/migration/comparison).
- [S6 Managed Payments pricing](https://stripe.com/managed-payments/pricing), fetched Japan redirect; separate standard add-on from regional processing.
- [Paddle digital-product flow](https://developer.paddle.com/get-started/how-paddle-works/digital-products/).

Retrieval is not publication date. AI-assisted research, not tax/legal advice, qualification or a measured bill.
