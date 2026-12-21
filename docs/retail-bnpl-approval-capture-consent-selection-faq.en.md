# Retail BNPL agents: eligibility, buyer approval, orders and merchant funds

**Language**: English | [中文](retail-bnpl-approval-capture-consent-selection-faq.md)  
**Shift**: December21,2026 · Round14  
[H5](../reports/2026-12-21-commerce-selection/bnpl-checkout/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/bnpl-checkout/index.en.html)

## ① 📌 Conclusions

**BNPL is not enterprise net terms the agent can choose by default. Displayed does not mean credit-approved, ordered, captured or settled.** Select by merchant/customer countries, currency, business model, purchase type, actual consent and original provider states.

| Path | Fit | Boundary |
|---|---|---|
| Klarna through Stripe | Existing Stripe retail checkout | Current B2C support, no B2B; options vary by market/use case |
| Direct Klarna Payments | Contracted control of KP sessions/orders/servicing | Do not mix KP/Network contracts; retries preserve original body |
| PayPal Pay Later | Eligible PayPal one-time checkout/markets | Merchant versus consumer eligibility; official messaging; recurring restrictions |
| Enterprise terms/budget products | Actual B2B procurement | Separate approved product/authority, not relabeled consumer transactions |

Integration guidance, not lending advice, credit decisions or approval guarantees. No actual applications/customer data/payments/production APIs. Outcomes `not_measured`.

## ② 🎯 Q&A

### Q1: May the agent automatically select “four interest-free payments” to improve conversion?

No. Stripe Klarna options vary by customer location/currency/amount/use case. Financing may carry interest and initial installments need not be equal. Merchants need not wait for all consumer repayments, but Stripe settlement still follows the applicable payout schedule.[S1]

Customers see actual provider terms and approve. Agents cannot promise limits, accept financing terms for customers or call all products interest-free. Legitimate future mandates may exist, but require that product's consent/eligibility—not permanent authority from one purchase.

Current Stripe Klarna explicitly excludes B2B.[S1] That is this integration's boundary, not a global statement about every Klarna product. Do not relabel an enterprise buyer as a consumer to force eligibility.

### Q2: After a KP create-order timeout, can retries generate a new merchant reference?

Direct KP documentation says one authorization token creates one order. **An identical request returns the same order_id**; changing any field, including merchant references, can return409/BAD_VALUE without returning the existing order.[S2]

Securely persist the original transaction request before sending. Recover/reconcile unknown outcomes under the contract; do not generate fresh references for retries or ask customers to pay again. New authorization, modified carts and existing orders are different recovery branches.

This KP token has a60-minute lifetime; changed purchase details without session updates can fail. The returned order ID supports capture/refund and auto_capture depends on contract.[S2] Do not interchange KP authorization/customer tokens, Network Session Tokens or Stripe objects, or apply one universal expiry.

### Q3: Do all saved BNPL methods support subscriptions, off-session use and delayed capture?

No. Stripe's current Klarna page lists recurring support but marks off-session private preview. Validate product/country/account access; `setup_future_usage` can alter displayed plans.[S1][S3] Neither “always one-time only” nor “all off-session GA” is accurate.

PayPal Pay Later requires its eligible one-time integration and excludes Reference Transaction/Recurring Payment integrations. Render official messages intact rather than rewriting them as promises.[S4] Generic PayPal authorize/capture documentation does not establish identical support/windows for every Pay Later product.[S5]

Stripe Klarna currently supports manual/partial capture, but not overcapture or other listed unsupported capabilities.[S1] Changed totals or required customer actions must return to the applicable approval flow; generic card features cannot be assumed for BNPL.

## ③ 🧭 Architecture

Start with business eligibility and purchase type, not a marketing button.

```mermaid
flowchart TD
    A["Retail/enterprise checkout"] --> B{"Actual business model"}
    B -->|B2B| C["Approved enterprise terms/budget"]
    B -->|Consumer retail| D{"Market/currency/merchant/use case"}
    D --> S["Stripe Klarna actual eligibility"]
    D --> K["Direct KP contract/session/order"]
    D --> P["PayPal eligibility/official messages"]
    S --> V["Customer reviews and approves actual terms"]
    K --> V
    P --> V
    V --> R["Original order/capture/settlement separately"]
```

The recommendation model is neither lender nor funds authority.

```mermaid
flowchart LR
    U["Customer cart/budget/intent"] --> C["Merchant checkout control"]
    C --> E["Market/product/one-time/future eligibility"]
    E --> F["Provider UI/terms/approval"]
    F --> A["Original authorization/order"]
    A --> G["Approved scope/fulfillment/capture policy"]
    G --> T["Unique command/reconciliation"]
    T --> S["Merchant settlement/refund/dispute"]
    A --> L["Agent explains permitted facts"]
```

Timeouts do not authorize a second purchase.

```mermaid
sequenceDiagram
    participant Buyer
    participant Agent
    participant Gate as Merchant control
    participant BNPL as Provider
    Buyer->>BNPL: Review terms/complete required approval
    BNPL-->>Gate: Original authorization context
    Gate->>Gate: Fix cart/amount/protected original request
    Gate->>BNPL: Contracted create order
    alt Unknown result
        Gate->>BNPL: Same original request/query under contract
        BNPL-->>Gate: Same order or explicit error
    else Order established
        BNPL-->>Gate: Original order/payment state
    end
    Gate->>Gate: Product/contract-specific capture workflow
    Gate-->>Agent: Order/capture/settlement separately
    Agent-->>Buyer: No unproven approval/cash claim
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Risk/capability boundary | Fee/API costs |
|---|---|---|---|---|
| Stripe Klarna | Existing Stripe B2C | Checkout/Elements/eligibility/events/reconciliation | No B2B; recurring/preview/capture separately | Market/method/processing/FX/refund/dispute contracts |
| Direct KP | Contracted session/order control | Approval/protected tokens/orders/OM | Specific60-minute KP token; unchanged retries; contractual auto-capture | Actual Klarna/acquiring/implementation/service contract |
| PayPal Pay Later | Eligible one-time PayPal | Official messaging/eligibility/original transaction | Consumer approval differs from integration eligibility; RT/recurring limits | Country/product/processing/cross-border contract |
| Enterprise terms/budgets | B2B procurement | Approved credit/budget/ERP policy | Separate from consumer BNPL; no relabeling | Enterprise product/credit/payment/operations |

Getting merchant funds before consumer repayment is not blanket immunity from refunds, disputes, fraud or contractual responsibility. Confirm actual protection and risk allocation.

## ⑤ 🧪 Cost/conversion plan and seven cards

```text
Monthly TCO = BNPL/acquiring fees + integration/eligibility/official messaging
            + reconciliation/refunds/disputes/FX + own model/hosting + support/recovery
Merchant fee is not consumer APR; installment count is not API cost
Denominator = eligible, actually approved purchases—not button impressions or redirects
Conversion, approval rate, capture/settlement latency, actual fees: not_measured
```

Plan: B2B on B2C route, changing market/cart eligibility, KP unchanged retry/409, expired authorization, manual/partial capture, customer action, legitimate future mandates and unsupported products. No real credit applications/charges.

[H5](../reports/2026-12-21-commerce-selection/bnpl-checkout/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/bnpl-checkout/index.en.html) are architecture readiness, not lending yield or approval reports.

**Daily watch**: Current Stripe Klarna body explicitly marks overcapture unsupported; do not rely on ambiguous search-index feature snippets. Distinguish recurring support/off-session private preview from PayPal's one-time restrictions.[S1][S3][S4] No verified same-day launch, popularity or conversion measurement.

## ⑥ 🛠️ Launch checklist

- [ ] Verify actual B2C/B2B/market/currency/merchant/category.
- [ ] Customers review/approve through provider flows.
- [ ] No promised credit limits, interest-free terms, equal first payments or guaranteed approval.
- [ ] Check one-time/saving/subscription/off-session eligibility separately.
- [ ] Do not rewrite official financing messages into model promises.
- [ ] Bind cart/amount/currency to approved context.
- [ ] Keep tokens in secure transaction services, not models.
- [ ] Do not mix products/token types or guess universal TTLs.
- [ ] Persist original request; KP retries keep merchant references unchanged.
- [ ] Reconcile unknowns rather than making customers pay again.
- [ ] Respect actual capture/partial/overcapture/expiry capability.
- [ ] Return required actions to customers; no bypass or invented completion.
- [ ] Reconcile approval/order/capture/settlement/refunds/disputes separately.
- [ ] Separate merchant fees, consumer financing costs, risk and production trial approval.

**Official sources, accessed December22 BJT**

- [S1 Stripe Klarna](https://docs.stripe.com/payments/klarna.md?locale=en-US)
- [S2 KP order/retry](https://docs.klarna.com/acquirer/klarna/web-payments/integrate-with-klarna-payments/integrate-via-sdk/step-3-create-an-order/)
- [S3 Future Klarna payments](https://docs.stripe.com/payments/klarna/set-up-future-payments.md?payment-ui=checkout&locale=en-US)
- [S4 PayPal Pay Later](https://developer.paypal.com/pay-later/overview.md)
- [S5 Generic Checkout authorize/capture](https://developer.paypal.com/v5/checkout/auth-capture.md), not universal Pay Later compatibility evidence.

The H5 icon identifies reference product/fulfillment ERP Supply Chain Management, not a lender/payment provider. AI-assisted research; no actual financing.
