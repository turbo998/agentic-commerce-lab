# Cross-border refund reconciliation: buyer currency, merchant settlement and platform remainder

[中文](cross-border-refund-presentment-settlement-remainder-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/refund-fx-reconciliation/index.en.html)

## ① Summary: refunding the same buyer amount does not guarantee the same merchant debit

**Select the exact conversion product and liability owner before explaining a refund.** Shopify's local-currency refund guidance uses the current conversion rate when conversion is needed. Stripe Adaptive Pricing documents a different rule: refund in the integration currency, return the customer's paid currency using the original exchange rate. Adyen for Platforms' cited currency-conversion pilot has an explicit `Remainder` allocation between the user and platform. These are product-specific contracts, not a universal “original-rate refund lock.” [S1–S8]

The **synthetic case**: a cross-border retailer receives a buyer's full-refund request after settlement. Support sees the same buyer-currency refund but finance sees a different settlement-currency debit. A marketplace must also identify who bears its conversion remainder. The agent explains the separate amounts and proposes authorized reconciliation; it neither reduces the buyer's contractual refund to protect merchant FX margin nor promises issuer-fee reimbursement.

This topic concerns **refund accounting and responsibility across presentment, integration and settlement currencies**. It is not a treasury-hedging, FX quote/forward, or store-credit-destination topic. No hedge, transfer, refund or customer account was operated. Cases are `synthetic`, `independently_reproduced=false`; commercial KPIs are `null / not_measured`, not a model benchmark.

Evidence accessed **2026-12-23 BJT**. All cited sources are official primary bodies. Shopify/Stripe guides are rolling; **Adyen's cited platform conversion feature explicitly says pilot / limited availability**, not general Adyen GA. Its page metadata is not a new launch date. Supported entities, methods, currencies, integration UI and account configuration must be checked separately.

## ② Q1 / Q2 / Q3: identify the currency role and the product-specific refund rule

### Q1: which amount does the customer get, and which balance funds it?

Record at least the original charge/presentment amount and currency, integration amount/currency where applicable, merchant settlement amount/currency, refund scope and original payment reference. The customer's card/bank-account currency can be another currency again. Issuer FX/international fees are not controlled by the merchant's provider; even a refund of the same presentment amount does not establish an identical home-currency statement result. [S2][S3]

Shopify says refunds use the original method and the currency the customer paid. When conversion is needed, it uses the **current** rate, including where a manual conversion rate was used for the sale. Merchant payout-currency cost can therefore gain or lose relative to the original receipt. Original conversion/card fees are not returned; the cited guidance says no additional conversion fee is charged for the refund. Do not copy this fee behavior onto another PSP/product. [S1][S2]

The customer refund entitlement and merchant settlement gain/loss are separate records. A merchant cannot silently change the approved buyer-currency amount merely because its payout currency moved. Accounting treatment, return terms, tax and any separately approved compensation require responsible-team review.

### Q2: does every Stripe refund use the original rate, or every refund use spot FX?

**Neither statement is supported.** Stripe Adaptive Pricing's hosted-Checkout guide specifically says the merchant refunds in the **integration currency**, while Stripe returns the customer's paid currency at the **original transaction exchange rate**. The guide exposes `presentment_details` separately from the Checkout Session/PaymentIntent's integration amount. Persist that mapping rather than labeling `amount_total` as the buyer's paid amount in every integration. [S4]

This documented Adaptive Pricing rule is not a generic promise for all Stripe payments, all integrations or a merchant's further conversion between integration and settlement currencies. The cited hosted-Checkout guide excludes manual capture and Elements with Payment Intents; region and product eligibility still matter. It also says standard conversion fees can still apply when integration currency is not a settlement currency. Do not invent a separate refund-protection duration: the guide's stated checkout-rate guarantee and refund behavior are different clauses.

Stripe's Revenue Recognition guide illustrates FX gain/loss where payment and refund exchange rates differ. It is an **accounting example**, not a universal refund-execution contract; this study does not reuse its example numbers or inconsistent currency labels. Use actual balance transactions, provider reports and the exact payment product. Neither the accounting example nor Adaptive Pricing's exception justifies a blanket rule for the other. [S5]

### Q3: who absorbs an Adyen platform refund remainder, and what proves the booking?

The cited Adyen for Platforms pilot can convert again on refund at prevailing rate plus markup. The processing-currency amount returned to the buyer and the user's settlement-currency debit can leave a remainder. A `Remainder` split can book it to the user or platform; absent explicit handling, the source says it is booked to the liable balance account. **Default technical allocation is not business authorization to shift a loss to a seller.** Obtain the seller/platform agreement and assign an approved liability owner. [S6][S7]

The platform-booking guide describes retaining the original amounts in their respective currencies and booking the remainder to the platform's liable account. Requirements include configured currencies, captured payment, appropriate account-holder capabilities, Checkout integration and event intake. This is not a universal refund option available on every merchant account. This research documents responsibility, not executable refund payloads.

Adyen's accounting-report guide distinguishes **transfers** (pending lifecycle) from **transactions** (booked balance movement). It explicitly says refund transfers have a new Transfer Id that does not link to the original payment. Maintain original payment/refund references and your own correlation; do not assume joining refunds to captures on one Transfer Id will work. Use API/webhook evidence for current state and the Balance Platform Accounting Report for daily booked-balance reconciliation. A booked platform balance is not the same as customer-observed bank posting. [S8]

## ③ Three diagrams: conversion decision, end-to-end reconciliation and authorization sequence

Logical responsibility boxes are used, not vendor icons. Arrows are evidence flows, not a guarantee of distributed atomic settlement.

### Refund conversion decision tree

The original payment product determines the currency contract; unclear ownership pauses the refund proposal.

```mermaid
flowchart TD
    A["Synthetic approved refund request"] --> B{"Original payment product and currency mapping verified?"}
    B -->|No| H["Human reconciliation; no guessed FX promise"]
    B -->|Yes| C{"Which documented product?"}
    C -->|Shopify local-currency refund| D["Buyer currency retained; current conversion if needed"]
    C -->|Stripe Adaptive Pricing eligible flow| E["Integration-currency refund; original-rate buyer conversion"]
    C -->|Adyen platform conversion pilot| F["Check pilot access and approved remainder owner"]
    C -->|Other or unknown| H
    D --> G["Approve buyer amount, merchant debit basis and fee treatment"]
    E --> G
    F --> G
    G --> I["One original-owner refund; reconcile events and booked balances"]
```

### End-to-end architecture

Buyer entitlement, settlement impact and platform/seller allocation are separate linked ledgers.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer and support"] --> A["Agent explanation"]
        A --> P["Refund policy and business approval"]
        T["Provider product and liability agreement registry"] --> P
    end
    subgraph DP["Refund and accounting data plane"]
        O["Original order and currency-role snapshot"] --> V["Deterministic refund validator"]
        P --> V
        V --> L["Refund case and unique attempt"]
        L --> R["Original payment owner's adapter"]
        R --> E["Provider status events and query fallback"]
        E --> B["Buyer-currency obligation ledger"]
        E --> S["Merchant settlement and fee ledger"]
        E --> F["Platform or seller remainder ledger"]
        Q["Provider booked-balance reports"] --> S
        Q --> F
    end
    B --> N["Evidence-based status and finance exceptions"]
    S --> N
    F --> N
    N --> U
```

### Authorization and refund/order sequence

Refund initiation, financial booking and buyer-visible receipt remain distinct.

```mermaid
sequenceDiagram
    participant C as Customer or support
    participant A as Agent
    participant V as Refund and currency validator
    participant P as Business and finance approval
    participant R as Original payment owner
    participant L as Order and accounting ledgers
    C->>A: Request refund explanation or authorized remedy
    A->>V: Order, original product and currency references
    V->>L: Read original payment and prior refunds
    V->>P: Buyer amount, conversion rule, fees and remainder owner
    P-->>C: Explain customer refund scope without bank-FX promise
    P->>L: Persist approved scope and unique attempt
    P->>R: Submit through original owner only
    R-->>L: Refund reference and current state
    R-->>L: Later status events and booked-balance reports
    L->>L: Reconcile buyer, settlement, fees and remainder
    L-->>C: Current refund status or approved exception
```

## ④ Comparison matrix: product-specific conversion and accounting ownership

| Route / evidence | Fit | Integration | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Shopify local-currency refund | Shopify order serviced through the merchant's Shopify payment workflow | Original order/payment, buyer currency and payout-currency reporting | Current conversion when needed; original fees retained; manual sale rate is not a refund lock | Buyer restitution differs from payout-currency gain/loss | Original processing/conversion fee treatment plus actual FX movement; no new refund-conversion fee per cited guidance |
| Stripe Adaptive Pricing eligible hosted flow | Merchant uses the documented local-currency pricing product | Integration currency plus `presentment_details`, eligible Checkout and account settings | Do not generalize to manual capture, Payment Intents/Elements or further settlement conversion | Original-rate buyer conversion is a product rule, not generic treasury hedging | Customer Adaptive Pricing fee and standard fees distinguished; integration/settlement mismatch may still cost |
| Generic Stripe accounting evidence | Finance reconciles FX effects for its actual payment product | Balance transactions/reports and revenue-recognition configuration | Accounting examples do not define every refund API's execution rate | Recognition, balance movement and buyer receipt are different layers | Accounting/reporting entitlement plus actual fees and gains/losses |
| Adyen platform conversion pilot | Eligible platform with explicit seller/platform FX responsibility | Configured currencies, captured payment, capabilities, `Remainder` allocation and reports | Pilot admission; prevailing rate/markup; default liable booking may not match agreement | User debit, customer credit and platform remainder are distinct | Contracted conversion markup, refund operations and liability allocation; no universal numeric fee verified |

Use the original owner for a payment: a Shopify refund and a separate direct PSP refund are not two attempts at the same remedy. No cheapest or universally FX-neutral route is established.

## ⑤ Cost and benefit: preserve currency dimensions and distinguish official fees

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/refund-fx-reconciliation/index.en.html) is synthetic, not a model/commercial benchmark. `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`.

- `Buyer_obligation_P = Approved_refund_in_presentment_currency - Confirmed_satisfied_refunds_P`. Keep each currency separate; do not sum unconverted amounts across currencies.
- For a simple **current-rate conversion scenario only**, `Refund_debit_S = R_P × x_refund(S/P) + Explicit_refund_cost_S`; `Historical_equivalent_S = R_P × x_payment(S/P)`. The difference is a scenario FX effect, not a universal provider formula. Use actual booked transactions and avoid counting a markup twice if embedded in the rate.
- `Net_unwind_cost_S = Booked_refund_debit_S - Allocated_original_net_receipt_S + Other_not_already_included_cost_S`. Using an original **net** receipt already incorporates retained original fees; do not add them again. For partial refunds, finance defines the allocation, not the model.
- `Platform_remainder_cost = Σ(Actual_remainder_booked_to_platform)` by currency, with a stated sign convention. A seller-funded allocation is not “eliminated loss”; it shifts the payer and requires agreement.
- `C_ops = Fixed_integration + Model_and_tool_operations + Review + Reporting + Reconciliation + Exceptions`. Synthetic usage is distinct from official prices and actual transaction/bank records.

**Official price lists, not synthetic results:** the accessed Shopify fee page lists Shopify Payments conversion fees by store country (US **1.5%**, France and other Shopify Payments regions **2%**) and separate PayPal Wallet terms. Those are scoped sale-conversion list terms, not refund FX loss or a guaranteed rate for every shop. The cited Stripe Adaptive Pricing guide lists **2–4% paid by the customer** choosing local currency, no direct additional Adaptive Pricing fee to the merchant, and possible standard conversion when integration/settlement differ. Processing and other contract fees remain separate. Verify current entity/method terms before budgeting; no Adyen pilot markup number was established. [S2][S4]

No measured refund savings, customer-home-currency parity, latency or FX hedge effectiveness is claimed.

## ⑥ Launch checklist and official sources

- [ ] Identify original payment owner, exact conversion product, entity and account eligibility.
- [ ] Verify Adyen pilot admission separately from ordinary Adyen payment availability.
- [ ] Preserve presentment, integration, settlement and customer-account currency roles separately.
- [ ] Record original charge/refund references and prior partial refunds before submission.
- [ ] Apply product-specific rate behavior; neither generic spot FX nor original-rate lock is universal.
- [ ] Preserve Adaptive Pricing `presentment_details` rather than relabeling integration amounts.
- [ ] Confirm buyer-currency entitlement independently from merchant settlement gain/loss.
- [ ] Do not promise issuer FX/international-fee reimbursement without evidence and authority.
- [ ] Approve platform/seller remainder liability in writing; defaults are not business permission.
- [ ] Correlate refund transfers through references; do not assume the capture shares their Transfer Id.
- [ ] Separate pending lifecycle, booked balances, provider refund state and buyer-observed posting.
- [ ] Avoid double-counting retained original fees, embedded markup and net settlement amounts.
- [ ] Plan partial-refund, changed-rate, same-currency, missing-correlation and late-failure cases.
- [ ] Keep official price lists, synthetic usage and real reports separate; unknown amounts stay unknown.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Shopify refunds in local currencies](https://help.shopify.com/en/manual/international/pricing/refunds.md): buyer currency, current conversion, original-method and fee-retention rules.
- **S2** [Shopify local-currency fees](https://help.shopify.com/en/manual/international/pricing/fees.md): scoped list terms and issuer-controlled fees.
- **S3** [Stripe supported currencies and currency roles](https://docs.stripe.com/currencies): payment-method, presentment, integration and settlement distinctions.
- **S4** [Stripe Adaptive Pricing, hosted Checkout variant](https://docs.stripe.com/payments/currencies/localize-prices/adaptive-pricing.md?payment-ui=stripe-hosted): refund rate, presentment details, limitations and separately labeled fees.
- **S5** [Stripe Revenue Recognition FX examples](https://docs.stripe.com/revenue-recognition/examples/currency): accounting illustrations, not universal execution/price promises.
- **S6** [Adyen platform refund conversion](https://docs.adyen.com/platforms/online-payments/currency-conversion/refunds.md): pilot qualifier, prevailing-rate/markup and remainder allocation.
- **S7** [Adyen book remainder to platform](https://docs.adyen.com/platforms/online-payments/currency-conversion/refunds/your-platform): liability-account and integration prerequisites.
- **S8** [Adyen Balance Platform Accounting Report](https://docs.adyen.com/platforms/reports-and-fees/balance-platform-accounting-report): pending/booked distinction and new refund Transfer Id.

AI-assisted original synthesis, without bulk source examples or private financial data. Finance, legal and product commitments require human review.
