# SaaS failed-payment recovery: retries, arrears and renewal authority

**Language**: English | [中文](saas-failed-payment-recovery-renewal-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round29  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/dunning/index.en.html)  
**Evidence**: Official retry contracts + synthetic counts; actual charges/recovery/renewals/latency/TCO `not_measured`.

## ① 📌 Conclusions

**Scheduled retries are not charges or new renewal consent.** Agents explain/update via official UI; one owner coordinates original invoices.

- Stripe hard declines can increment scheduled counts without new Charges; method priority differs.[S1]
- PayPal specific subscription rules differ from generic intelligent-retry descriptions; indexed evidence needs verification.[S2]
- Paddle automatic collection only, with new/old Retain boundaries.[S3]
- Custom controls separate original authority/cancellation/arrears/entitlements.

**Capability watch**: Current December17 Paddle guide distinguishes pre-December11 settings/windows/sandbox-live features. No vendor recovery percentage is measured here.[S3]

## ② 🎯 Q&A

### Q1: Does attempt_count3 mean3 charges?

No. Hard declines can schedule/increment counts without executing until a new method is detected; unexecuted retries create no Charge.[S1]

Synthetic count3/Charges1 is not3 payment samples. Use real original-invoice funds/refunds/failures, not forecasts/clicks/forms.

### Q2: Should the agent keep capturing after a new card fails?

No. Subscription defaults can outrank customer defaults; updating the wrong layer leaves old methods.[S1] Authentication/hard declines/regional/method limits are not bypassed by tool changes.

Use one retry owner with authorized overrides. Official customer updates/actual payments/original scope differ. Cancellation does not automatically authorize a new subscription; legitimate arrears remain separate.

### Q3: Is manual Paddle/canceled-customer handling the same?

No. Manual collection has no automatic retry/pause/cancel. Automatic windows can1–30 days, ending before next billing date; canceled subscriptions cannot simply reinstate.[S3]

PayPal specific guides describe thresholds/balances/cancel, while generic intelligent-scheduling text does not establish identical timing. Verify product/version.[S2] Entitlements/grace are SaaS policy, not saved methods.

## ③ 🧭 Architecture

Choose collection/original provider.

```mermaid
flowchart TD
    A["Failed payment"] --> B{"Collection/provider"}
    B -->|Stripe| C["Decline/method/retry owner"]
    B -->|PayPal| D["Subscription/threshold/arrears"]
    B -->|Auto Paddle| E["Current window/outcome"]
    B -->|Manual invoice| F["B2B follow-up"]
    C --> G["Authority/cancellation/invoice/funds"]
    D --> G
    E --> G
    F --> G
```

Separate plans/actions/funds.

```mermaid
flowchart LR
    I["Original invoice/failure"] --> R["Single retry owner"]
    R --> P["Scheduled/actual attempts"]
    P --> H["Official method/authentication update"]
    H --> G["Authority/cancellation/current method"]
    G --> C["Actual original charge"]
    C --> L["Funds/arrears/refunds"]
    L --> E["Entitlement/grace/cancellation"]
```

Unknown/ineligible results do not charge.

```mermaid
sequenceDiagram
    participant Agent
    participant Billing
    participant Customer
    participant Funds
    Agent->>Billing: Invoice/failure/retry state
    Billing-->>Agent: Decline/method/access/collection
    alt Missing method/customer action
        Agent->>Customer: Official update/authentication
        Customer-->>Billing: Actual action
    end
    Billing->>Billing: Authority/cancellation/eligibility
    alt Unknown/ineligible
        Billing-->>Agent: No extra charge; readback/human
    else Valid
        Billing->>Funds: Single-owner idempotent retry
        Funds-->>Billing: Actual result, not schedule
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Stripe | Supported invoices/methods | Config/methods/events/funds | Hard/regional/local/Connect conditions; count not Charge | Billing/payment/recovery |
| PayPal | Subscriptions/arrears | Version/thresholds/balances | Specific/generic docs not equivalent; debt not new consent | Merchant/processing/review |
| Paddle | Automatic Billing | Old/new/windows/UI | Manual excluded; cancellation terminal | Platform/Retain/operations |
| Custom coordinator | Multi-provider/ERP | Owner/idempotency/ledger | No parallel charges/auth bypass | Tools/hosting/recovery |
| Manual follow-up | B2B invoices | Originals/collection/adjustments | Not automatic dunning/entitlement changes | Review/ERP |

All costs/outcomes unmeasured; no universal optimal retry schedule or fee.

## ⑤ 🧪 Synthetic metrics/cost

Scheduled/count3, actual Charges1, successful collections unknown. Plans are not actual-attempt denominators; unknown is not zero.

```text
Recovered cash = original failed-invoice collections - actual refunds/returns
Measure contribution with comparable cohorts/costs/review/loss
TCO = platform/payments/operations + review/recovery
Settings, consent and entitlements have distinct authority
```

[Cards](../reports/2026-12-20-commerce-selection/dunning/index.en.html) contain no actual cards/subscriptions/payments.

## ⑥ 🛠️ Checklist

- [ ] Auto/manual/original-provider distinction.
- [ ] Invoice/Charge/planned counts separate.
- [ ] Single owner/authorized overrides.
- [ ] Correct payment-method layer.
- [ ] No auth/decline/regional bypass.
- [ ] Forms not receipt proof.
- [ ] New renewal cancellation versus arrears.
- [ ] Paddle old/new/window/manual boundaries.
- [ ] Version/generic claims not guarantees.
- [ ] Read unknown originals before retry.
- [ ] Entitlements/grace/funds distinct.
- [ ] Unmeasured outcomes null.

**Official sources, retrieved December21,2026 BJT**

- [S1 Stripe](https://docs.stripe.com/billing/revenue-recovery/smart-retries?locale=en-GB).
- [S2 PayPal specific](https://developer.paypal.com/subscriptions/payment-failure-retry/)/[generic](https://developer.paypal.com/api/handle-payment-failures/), indexed/direct body incomplete.
- [S3 Paddle](https://developer.paddle.com/build/retain/configure-payment-recovery-dunning/).

AI-assisted architecture, not payment/renewal/ROI acceptance. Verify contracts/configuration.
