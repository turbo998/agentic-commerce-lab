# Enterprise marketplace SaaS: purchase, activation and service entitlements

**Language**: English | [中文](enterprise-marketplace-saas-purchase-activation-selection-faq.md)  
**Shift**: December21,2026 · Round6  
[H5](../reports/2026-12-21-commerce-selection/marketplace-activate/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/marketplace-activate/index.en.html)

## ① 📌 Conclusions

**Landing-page visits, subscriptions, service provisioning and cash differ.** Read original channel facts, not browser success as paid-ready.

- Microsoft auto plans skip PendingFulfillmentStart/Resolve/Activate; manual plans do not.[S1][S2]
- AWS resolves identity/license then validates contract entitlements/events.[S3][S4]
- Stripe uses actual Session/payment/webhooks, with legitimate free/trial/deferred policies.[S5]
- LMA installation/license records do not prove commercial payments.[S6]

Actual activation/payments/TCO `not_measured`; no subscriptions/accounts created.

## ② 🎯 Q&A

### Q1: Must Microsoft customers configure landing pages before billing?

Not with auto activation: purchase directly enters Subscribed with Subscribe webhook; manual plans require activation.[S1][S2]

Commercial lifecycle is not immediate cash in every case; trial can be Subscribed/free and ISV provisioning incomplete.[S2] Expose both channel and service facts.

### Q2: Does AWS ResolveCustomer grant unlimited access?

No. Validate product-specific LicenseArn/entitlements/quantity/events; contract uses GetEntitlements and current setup requires License Updated before activation/metering.[S3][S4]

Use multiple agreements correctly. Setup documentation has4h versus approximately1h token wording; resolve promptly/check actual errors rather than invent one TTL.[S3]

### Q3: Why not equate installation/Checkout completion with paid-ready?

LMA creates records per package; Trial/Active/Suspended/Uninstalled and Org status differ.[S6]

Stripe fulfillment must be idempotent and handle delayed payments.[S5] Legitimate trials/free/net terms can provision under policy, not mandatory cash-first or invented enterprise access.

## ③ 🧭 Architecture

Select actual activation contracts.

```mermaid
flowchart TD
    A["Enterprise SaaS purchase"] --> B{"Channel"}
    B -->|Microsoft| C{"Auto activation?"}
    C -->|On| D["Subscribe/direct Subscribed"]
    C -->|Off| E["Resolve/provision/Activate"]
    B -->|AWS contract| F["Resolve/license/entitlements/events"]
    B -->|Stripe| G["Session/payment/webhooks"]
    B -->|AppExchange| H["Installation/license/bills"]
    D --> I["ISV entitlement/readback"]
    E --> I
    F --> I
    G --> I
    H --> I
```

Buyer sign-in is not target-admin approval.

```mermaid
flowchart LR
    P["Authorized contract/purchase"] --> C["Original channel objects"]
    C --> V["Customer/subscription/license/plan"]
    V --> A["Target tenant/admin configuration"]
    A --> E["Idempotent provisioning"]
    E --> S["Actual ready/failure"]
    C --> B["Invoice/trial/funds"]
    S --> R["ERP/customer reconciliation"]
    B --> R
```

Repeated events do not buy/provision twice.

```mermaid
sequenceDiagram
    participant Buyer
    participant Channel
    participant ISV
    participant Entitlement
    Buyer->>Channel: Actual offer/plan purchase
    Channel-->>ISV: Contracted event/context
    ISV->>Channel: Read original subscription/entitlements
    ISV->>ISV: Identity/tenant/plan/quantity/dedup
    alt Unknown/admin configuration needed
        ISV-->>Buyer: Explicit pending, not ready
    else Policy satisfied
        ISV->>Entitlement: Scoped provisioning
        Entitlement-->>ISV: Actual service state
        ISV-->>Buyer: Channel versus ready states
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Microsoft auto | Enabled plans | Subscribe/mapping/provisioning | No landing dependency; trials not cash | Contract/hosting/support |
| Microsoft manual | Configuration-first plans | Landing/Resolve/Activate | Correct activation/update/CSP rules | Channel/integration/review |
| AWS contracts | Enterprise/multiple agreements | License/entitlements/events | Product models differ; newer sellers EventBridge | Offers/market/operations |
| Stripe direct | Own SaaS | Checkout/webhooks/entitlements | Success page not cash; policy permits trials | Billing/processing/tax |
| Salesforce LMA | Managed packages | License/sales/bill mapping | Per-package records not payments | ISV/platform/support |

All actual fees unmeasured; regions/offers/tax/enterprise procurement benefits need real contracts.

## ⑤ 🧪 Illustration/cost

Synthetic Subscribed=true/trial=true/service-ready=false/cash unknown: activated trial, setup pending—not cash-paid/ready.

```text
Plan auto/manual/duplicate/wrong tenant/no entitlement/delayed payment/multiple packages
TCO = channel/contracts + ISV identity/data/hosting + provisioning/support + recovery
Separate channel activation, service latency and settlement
Actual outcomes/cost/p95: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/marketplace-activate/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/marketplace-activate/index.en.html) declare cases only.

**Daily watch**: Official May18 GA describes existing plans Off/new plans On, configurable; current offer verified separately. AWS July15 seller-event cutoff is not a December21 launch.[S7][S3]

## ⑥ 🛠️ Checklist

- [ ] Actual channel/product/offer/plan/activation config.
- [ ] Buyer/billing owner/tenant admin distinct.
- [ ] Original resolved/license/subscription evidence.
- [ ] Correct multi-agreement/package mappings.
- [ ] Actual auto/manual API contract.
- [ ] Entitlements/trial/net terms/service-ready separate.
- [ ] Verified/idempotent/reordered events.
- [ ] Delayed payments not browser success.
- [ ] No fabricated access from invalid contexts.
- [ ] Channel cancellation/refund/retention policies.
- [ ] Explicit setup failures/human closure.
- [ ] Tests can incur cash; none executed here.

**Official sources, accessed December22 BJT**

- [S1 Plans](https://learn.microsoft.com/partner-center/marketplace-offers/create-new-saas-offer-plans)
- [S2 Lifecycle](https://learn.microsoft.com/partner-center/marketplace-offers/pc-saas-fulfillment-life-cycle)
- [S3 AWS setup](https://docs.aws.amazon.com/marketplace/latest/userguide/saas-product-customer-setup.html)
- [S4 Contract](https://docs.aws.amazon.com/marketplace/latest/userguide/saas-integrate-contract.html)
- [S5 Checkout](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page)
- [S6 LMA](https://developer.salesforce.com/docs/platform/pkg2-dev/guide/lma-license-details.html)
- [S7 GA](https://techcommunity.microsoft.com/blog/marketplace-blog/now-available-close-deals-faster-and-transact-at-scale-with-auto-activation-for-/4519517), official index May18.

AI-assisted architecture, not marketplace certification/provisioning/bill acceptance.
