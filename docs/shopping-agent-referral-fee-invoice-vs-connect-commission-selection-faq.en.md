# Shopping-agent monetization: SPT referral invoices, Connect application fees, or fulfillment-approved commissions?

**Language**: English | [中文](shopping-agent-referral-fee-invoice-vs-connect-commission-selection-faq.md)

**Shift**: 2026-12-22 · Round 1 · Official sources accessed 2026-12-22 BJT
[Seven-card architecture readiness](../reports/2026-12-22-commerce-selection/referral-fees/index.en.html)

## ① 📌 Executive selection summary

**Buyer payment, merchant sales, referral-fee accrual and referral-invoice collection are separate business facts.** Current Stripe SPT referral fees are invoiced separately rather than deducted from the buyer payment. Refunding or disputing that payment does not automatically reverse the referral fee.[S1]

| Requirement | Prefer | Mandatory boundary |
|---|---|---|
| An agent refers purchases without establishing a Connect relationship | SPT referral fees, after private-preview approval | Issuing/consuming participants need access; agree the rate and fee-paying business first |
| An existing payments platform earns transaction fees | Appropriate Connect charge and application-fee design | Do not mix direct, destination and separate-charge accounting/responsibilities |
| Commission should become payable only after fulfillment | Fulfillment-approved affiliate actions, such as impact.com open-ended locking | Requires fulfillment/cancellation updates and operations; not payment authorization or unlimited escrow |

**Current capability, not a claimed same-day launch:** official SPT documentation now describes referral fees as **private preview**. The page did not establish a verifiable release date. A third-party timeline can identify a lead, not prove a December 22 launch, popularity or general availability.

## ② 🎯 Business and architect Q&A

### Q1: Does a token's eligible seller also identify the referral-invoice payer?

No. The seller profile scopes who can use the token. The issuer-selected `Customer`, or `Account` with customer configuration, identifies the invoice recipient. Stripe **does not infer or validate** whether that object represents the consuming account.[S1]

Maintain a business-approved mapping between issuer, seller/platform, contract version and fee-paying entity. Do not accidentally invoice the shopper's Customer for a business referral agreement. Successful parameter validation is not evidence that the payer contracted to pay. A model may explain options but must not change contracting entities, rates or commercial authority.

The issued-token field is `referral_fee_details.referral_fee_percent`; the granted-token field is `referral_fee_details.rate.percentage`. A recipient **cannot see the billing Customer/Account** from the granted token. A matching visible rate therefore does not prove a correct invoice recipient. Reject mismatched terms and request an appropriately issued replacement.[S1]

### Q2: Is a zero-percent fee equivalent to no terms? Does a buyer refund cancel the fee?

Neither. Even at `0`, fee terms require exactly one billing object. **An SPT with referral-fee terms cannot be resolved into credentials for processing outside Stripe.** Omit `referral_fee_details` to issue without such terms; zero is not equivalent to omission.[S1]

The preview accepts a contractual rate from 0 through 50 with up to two decimals. That is a parameter range, **not a universal Stripe fee or recommended rate**. Each captured amount is assessed separately and rounded to the currency's smallest unit. Buyer refunds/disputes do not reverse that assessment. Preview fee reversals are unsupported; agreed reimbursements must be arranged outside this flow.[S1]

Agree whether the business contract charges on captured, retained or fulfilled sales. If automatic commission clawbacks are essential and no separate reimbursement/reconciliation process exists, SDK convenience is insufficient justification for adopting this preview. Never recover business referral costs through unauthorized additional buyer charges or reduced customer refunds.

### Q3: Can Connect application fees or an affiliate platform simply replace it?

They represent different contracts. For direct charges, PaymentIntents and Charges belong to the connected account; queries require the correct account context. Destination application fees are transaction-linked platform income, with platform processing-fee responsibilities. Separate charges and transfers use another allocation model.[S2][S3]

For the **destination-charge** comparison here, explicitly arrange buyer refunds, transfer reversals and application-fee refunds. A buyer refund alone does not establish that the platform fee was returned. Stripe documents `refund_application_fee`, subject to the applicable transfer-reversal requirements.[S4]

impact.com's open-ended locking controls when a partner action becomes locked/payable, useful when bookings precede fulfillment by months. The vendor warns of manual operational work and an eventual 730-day lock. It is not proof of buyer collection, card authorization, unlimited escrow or complete cancellation reporting.[S5]

## ③ 🧭 Visual architecture

**Decision tree: select the revenue contract before the API.**

```mermaid
flowchart TD
    A["Agent revenue design"] --> B{"Wait for fulfillment/cancellation window?"}
    B -->|Yes| C["Affiliate actions with fulfillment/cancellation updates"]
    B -->|No| D{"Existing Connect payments relationship?"}
    D -->|Yes| E["Application fees for the actual charge type"]
    D -->|No| F{"SPT preview approved and terms acceptable?"}
    F -->|Yes| G["Separate referral invoicing and business-payer verification"]
    F -->|No| H["Ordinary business invoicing or defer; do not assume GA"]
```

**End-to-end architecture: separate recommendation from business fee authority.**

```mermaid
flowchart LR
    U["Buyer intent/budget"] --> A["Agent discovery/explanation"]
    A --> Q["Merchant live quote/stock/final cart"]
    Q --> P["Buyer confirmation/payment authority"]
    Contract["Business contract/payer/rate version"] --> Gate["Deterministic agreement checks"]
    P --> Gate
    Gate --> Charge["Original buyer charge/capture"]
    Charge --> Sale["Fulfillment and buyer-refund ledger"]
    Charge --> Fee["Per-capture referral entries"]
    Fee --> Invoice["Separate monthly invoice/collection"]
    Sale --> Reimburse["Separately approved business reimbursement"]
    Invoice --> Reconcile["Account-scoped reconciliation"]
    Reimburse --> Reconcile
```

**Authorization/order sequence: read back unknown outcomes, never duplicate sales.**

```mermaid
sequenceDiagram
    participant Buyer
    participant Agent
    participant Gate as Commercial control plane
    participant Issuer as SPT issuer
    participant Seller as Seller/platform
    participant Billing as Referral accounting
    Buyer->>Gate: Confirm final cart and buyer amount
    Gate->>Issuer: Approved business terms and scoped payment proposal
    Issuer-->>Seller: SPT with referral terms
    Seller->>Seller: Retrieve granted rate; compare agreement
    alt Rate or payer unconfirmed
        Seller-->>Gate: Stop; correct terms/obtain confirmation
    else All conditions satisfied
        Seller->>Seller: Idempotent order/capture; read original result
        Seller-->>Billing: Referral entry associated with original charge
        Billing->>Billing: Reconcile monthly invoice and actual collection
        Buyer->>Seller: Later refund request
        Seller-->>Billing: Buyer refund does not reverse referral fee
        Billing->>Gate: Approve separate reimbursement if contracted
    end
```

Rectangles identify application roles and boundaries, not substitute vendor icons.

## ④ 📊 Cross-platform selection matrix

| Mechanism | Fit/ecosystem | Integration effort | Risk/accounting boundary | Fees/API costs |
|---|---|---|---|---|
| Stripe SPT referral fees | Approved preview agents/marketplaces; no Connect relationship required | Participant access, payer contracts, issued/granted views, Fees API and invoice reconciliation | Per-capture assessment; no preview reversal; fee terms prohibit outside resolution; token status is not collection | Contractual percentage; official 0–50 parameter range is not list pricing; actual service cost `not_measured` |
| Connect direct charge/application fee | Existing merchant-facing storefront/vertical SaaS platform | Connected-account scopes, visibility and accounting | Transaction objects live on connected account; verify charge-specific liability | Market/pricing-model dependent; no universal verified rate here |
| Connect destination application fee | Marketplace collecting and transferring seller proceeds | Platform risk, funds and linked refund handling | Platform balance bears indirect-charge refunds/disputes; buyer refund, transfer reversal and fee refund differ | Platform fee differs from Stripe processing fee; actual cost unmeasured |
| impact.com open-ended locking | Booking/long-fulfillment partner commissions | Action/disposition updates, cancellation/fulfillment integration and ongoing operations | Payable-action timing, not settlement; eventual 730-day lock | Contract/platform quotation unverified; no invented price |

**Architectural recommendation:** distinguish product suitability from sponsorship in recommendation explanations. Independent controls enforce buyer budget and payment authority. Higher commission must not relax product compatibility, total-price limits or refund rights. This is a proposed design, not a claim that vendors share a built-in ranking algorithm.

## ⑤ 🧪 Cost analysis and seven-card report

**Synthetic illustration, not observed merchant results or official pricing:** assume one same-currency capture of 100.00 and an agreed 5% rate. The referral accrual is 5.00. A later buyer refund of 40.00 does not automatically reduce that preview fee to 3.00. A retained-sales commission contract would require separately approved reimbursement of 2.00. Taxes, processing fees, bad debt and FX are excluded.

```text
SPT fee accrual = sum(currency_round(each captured_amount * agreed_rate))
Actual fee collection = paid-invoice reconciliation, not buyer payment succeeded
Contribution = retained sales margin - processing - referral liability
             - approved reimbursements - support/review costs
Conversion lift = comparable treatment/control valid-order rate difference
TCO = integration/access + contracts/tax/accounting + platform/API
    + human review + reimbursement/bad-debt operations
conversion_lift_pct = null; p95_latency_ms = null; payment_success_pct = null
measurement_status = not_measured; independently_reproduced = false
```

Do not replace per-capture rounding with a single aggregate round or add currencies without a defined FX basis. Reserve `official_list_price` for verified vendor price lists; contractual percentages, API bounds and vendor examples are not universal list prices.

The [bilingual deck](../reports/2026-12-22-commerce-selection/referral-fees/index.en.html) is architecture readiness, not a model benchmark. Rate mismatch, zero-percent terms and retained fees after refunds are **planned acceptance cases**. No payment API, real token or invoice was executed. Missing latency/success evidence produces no bars, not zero-valued results.

## ⑥ 🛠️ Commercial launch and architecture checklist

- [ ] Issuer and consuming seller/platform have private-preview access; no GA claim.
- [ ] Buyer payment authority and business referral-fee agreement are separate.
- [ ] Business owners approve seller-profile/payer-entity mapping.
- [ ] Do not invoice a shopper Customer for business referral fees.
- [ ] Distinguish issued/granted field paths and verify the actual granted rate.
- [ ] Independently verify the payer not visible in the granted token.
- [ ] Treat zero-percent terms differently from omitted terms; verify PSP compatibility.
- [ ] Reconcile per capture, currency and smallest-unit rounding.
- [ ] Distinguish buyer refunds, referral reimbursements and application-fee refunds.
- [ ] Do not recharge buyers or reduce otherwise owed refunds to recover business fees.
- [ ] Locate Fees API entries using PaymentIntent-creating credential context.
- [ ] Link `incurred_by.id` to original charge; `payable_invoice` is a number, not API ID.
- [ ] Separate invoice accrual, failed collection and actual receipt.
- [ ] Partial captures, retries and unknown outcomes cannot duplicate orders/remedies.
- [ ] Assign affiliate fulfillment/cancellation updates, ultimate locking and operations.
- [ ] Keep commercial results `not_measured`; obtain real controlled launch evidence.

**Official sources**

- [S1 Stripe: SPT referral fees](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens/referral-fees)
- [S2 Stripe: Direct charges](https://docs.stripe.com/connect/direct-charges)
- [S3 Stripe: Application fees](https://docs.stripe.com/connect/marketplace/tasks/app-fees)
- [S4 Stripe: Marketplace refunds/disputes](https://docs.stripe.com/connect/marketplace/tasks/refunds-disputes)
- [S5 impact.com: Open-ended locking](https://help.impact.com/brand/what-would-you-like-to-learn-about/platform-features/actions-and-payouts/open-ended-locking-explained)

Original architecture research and synthetic examples; no customer data or production transactions. Not legal, tax or investment advice; no vendor endorsement.
