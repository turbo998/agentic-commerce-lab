# Agent payment protocols: authority objects, step-up and funds readback

**Language**: English | [中文](agent-payment-authority-step-up-protocol-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round23  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/payment-authority/index.en.html)  
**Evidence**: Official contracts + synthetic approval; actual authorization/capture/cost/latency `not_measured`.

## ① 📌 Conclusions

**Agent identity, consumer consent, credentials and actual funds authorization are different.**

- Seller SPT grants a Stripe profile limited access; seller resolve is currently once.[S1]
- Network issued SPT can reserve repeatedly to cap, returning single-use amount-specific cryptograms; private preview.[S2]
- VIC separates purchase instruction/mandate, authentication, credentials and production onboarding; TAP is not purchase consent.[S3][S4]
- Agent Pay program capability is not toolkit/production access; developers toolkit discovers services/docs.[S5][S6]
- PayPal merchant API access/virtual-card controls are not buyer approval/enterprise budget authority.[S7][S8][S9]

**Capability watch**: Current seller recurring/resolve and network repeat-reserve contracts differ. Visa sandbox/certification/production gates are not unlocked by public SDKs/skills.[S1][S2][S4]

## ② 🎯 Q&A

### Q1: Quote90 below cap100: execute immediately?

Not sufficient. Verify approved merchant/products/purpose/currency/expiry/current quote/identity. Valid standing instructions permit bounded autonomy; unknown/out-of-scope work cannot expand authority.

SPT, VIC mandate, PayPal approval and enterprise purchasing approval are not one object.

### Q2: Are all SPTs single-use, and does revoke eliminate risk?

Seller granted resolve is once. Recurring/off-session requires corresponding limits/permissions and each PaymentIntent uses SPT; returned PaymentMethod is not unlimited recurring consent.[S1]

Network issued resolve repeats within cumulative reserved cap; omitting amount reserves all remaining. Single-use cryptograms/reserved/captured differ.[S2]

Network revoke stops future resolution, not already returned credentials/underlying token. Order cancellation/payment void/refund remain separate.[S2]

### Q3: Do return URLs, COMPLETED orders or budget cards prove payment?

No. Step-up needs actual current status, not redirect alone.[S1][S2] PayPal's official order definition requires payment-resource status checks; current direct body incomplete, indexed evidence needs implementation validation.[S8]

Issuing aggregation is best effort with documented up-to30-second delay; merchant-ID controls private preview, late fees/tips can exceed limits. Enterprise budgets/payments/idempotency remain separate.[S9]

## ③ 🧭 Architecture

Choose by ecosystem and eligibility.

```mermaid
flowchart TD
    A["Commercial agent payment"] --> B{"Merchant/ecosystem/onboarding"}
    B -->|Stripe profile| C["Scoped SPT"]
    B -->|Approved networks| D["Network tokens/VIC/Agent Pay"]
    B -->|PayPal| E["Toolkit plus payer/order approval"]
    B -->|Enterprise| F["Purchasing/budget plus card controls"]
    C --> G["Scope/step-up/funds readback"]
    D --> G
    E --> G
    F --> G
```

Keep credentials out of models.

```mermaid
flowchart LR
    I["Agent identity"] --> P["Controlled payment service"]
    C["Consumer purchase scope"] --> P
    B["Enterprise approval/budget"] --> P
    Q["Current quote/merchant"] --> P
    P --> T["SPT/instruction/mandate/step-up"]
    T --> V["Credential vault/processor"]
    V --> A["Authorization/capture/refund"]
    A --> R["Order/funds ledger"]
```

User verification needs status readback.

```mermaid
sequenceDiagram
    participant Agent
    participant Gate
    participant Network
    participant Buyer
    participant PSP
    Agent->>Gate: Quote/original scope
    Gate->>Gate: Merchant/amount/currency/expiry/access
    Gate->>Network: Correct bounded credential flow
    alt requires_action
        Network-->>Buyer: Official verification/approval
        Buyer-->>Gate: Return, not proof of success
        Gate->>Network: Current status
    end
    Gate->>PSP: Conditional idempotent payment
    PSP-->>Gate: Actual authorization/capture/failure
    Gate-->>Agent: Facts, no credentials
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Seller SPT | Supported Stripe merchants | Profile/payment/events/permissions | Scoped/once resolve; recurring separate | Regional processing/contract/referral |
| Network token | Approved Visa/MC platform | Enrollment/TRID/step-up/processor | Private preview; reserve not capture; revoke limits | Networks/platform/compliance |
| VIC direct/enabler | Solution-approved agents | VTS/VPP/TAP/VARS/certification | Instruction/mandate/auth separate | Partner/processor/operations |
| Agent Pay | Registered partner program | Issuer/acquirer/merchant relationships | Public toolkit not production approval | Partner/network/processing |
| PayPal toolkit | Merchant ecosystem | Credentials/actions/payer flow | OAuth not consent; order/payment distinct | Regional merchant/refunds |
| Enterprise cards | Approved procurement | Issuing/budget/supplier/reconciliation | Controls not atomic enterprise budget | Issuing/FX/processing/operations |

All actual fees unmeasured. Agent Pay page403: official indexed capabilities, no deployment acceptance. No universal rates or frictionless-risk promises.

## ⑤ 🧪 Synthetic authority/cost

Cap100/quote90 passes amount only; unknown merchant/purpose still rejects/escalates. No card/SPT/verification/capture executed.

```text
Execution = scope/identity/quote/expiry/required verification satisfied
Amount alone is insufficient; reserved is not captured
TCO = network/platform/processing + FX/compliance/integration + review/recovery
Contract assigns fees; merchant referrals are not automatically buyer surcharges
```

[Cards](../reports/2026-12-20-commerce-selection/payment-authority/index.en.html) have no measured authorization/latency. Documented30 seconds is aggregation guidance, not agent latency or SLA.

## ⑥ 🛠️ Checklist

- [ ] Identity/consent/credentials/funds separated.
- [ ] Merchant/products/purpose/currency/expiry matched.
- [ ] Seller granted/network issued contracts distinct.
- [ ] Recurring consent not inferred from saved method.
- [ ] No credentials in models/logs/research.
- [ ] User handles verification; read status afterwards.
- [ ] Revoke/outstanding credentials/void/refund distinct.
- [ ] Public toolkit/registration not universal production.
- [ ] Enterprise approval/budget separate from issuer.
- [ ] Order/payment readback/idempotency.
- [ ] Unknown/failure does not widen/retry charges.
- [ ] Regional fees/outcomes remain unmeasured.

**Official sources, retrieved December21,2026 BJT**

- [S1 Seller](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=seller)/[agent](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent).
- [S2 Network](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens?locale=en-GB).
- [S3 VIC concepts](https://developer.visa.com/docs/visa-intelligent-commerce/concepts).
- [S4 Onboarding](https://developer.visa.com/docs/visa-intelligent-commerce.md).
- [S5 Agent Pay](https://www.mastercard.com/za/en/business/artificial-intelligence/mastercard-agent-pay.html), indexed/403, not production.
- [S6 Mastercard toolkit](https://github.com/Mastercard/developers-agent-toolkit/blob/main/README.md).
- [S7 PayPal toolkit](https://github.com/paypal/agent-toolkit/blob/main/README.md).
- [S8 Order statuses](https://developer.paypal.com/api/orders/v2/definitions/order_status), indexed/direct body incomplete.
- [S9 Issuing](https://docs.stripe.com/issuing/controls/spending-controls?locale=en-GB).

AI-assisted architecture, not payment/network certification or quotes; no real credentials collected.
