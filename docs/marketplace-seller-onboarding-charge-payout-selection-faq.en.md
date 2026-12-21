# Marketplace onboarding agents: registered, able to charge and able to pay out are different

**Language**: English | [中文](marketplace-seller-onboarding-charge-payout-selection-faq.md)  
**Shift**: December21,2026 · Round11  
[H5](../reports/2026-12-21-commerce-selection/marketplace-sellers/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/marketplace-sellers/index.en.html)

## ① 📌 Conclusions

**Onboarding agents can explain missing information, guide hosted flows and track capabilities. A success page must not approve charges or payouts.** Platform eligibility, provider capabilities, delegated permissions, available balance and authority for a particular funds action are separate.

| Path | Consider for | Required checks |
|---|---|---|
| Stripe Connect | Direct/platform/multi-party charge models | Charge type/account version/capability/requirements/authority |
| Adyen for Platforms | Enterprise accounts/balances/splits/payouts | Per-capability requested/allowed/enabled and review deadlines |
| PayPal platforms | PayPal sellers/partner features | Merchant integration/payment/email/permissions and production admission |
| Hosted/embedded onboarding | Reduce sensitive-document UI maintenance | Bind platform identity; read original state after return |
| API-only onboarding | Essential custom experiences | Data/privacy/versions/remediation/ongoing review responsibilities |

No actual merchants, KYC materials, accounts or payment calls. Conversion, verification latency, funds success and actual TCO are `not_measured`.

## ② 🎯 Q&A

### Q1: Why does return_url not establish verified-and-global-payments-ready?

Stripe hosted onboarding can redirect after completion **or leaving** the flow. A single-use Account Link is not a permanent public URL.[S1] Bind the authenticated seller to the right account and read actual capabilities/requirements; page text does not confer authority.

Accounts v1 exposes `charges_enabled`, `payouts_enabled`, requirements and capabilities. v2 uses included requirements/configurations, active/restricted/pending/unsupported capability states and configuration events. Capabilities are eventually consistent with requirements: submitting data is not activation.[S2][S3]

Do not demand the same capabilities for every funds flow. Direct charges and platform charges followed by transfers differ; `on_behalf_of`, countries/regions and service agreements also affect requirements.[S4][S5] Two booleans are not a universal compliance rule.

### Q2: Must all Adyen pending/invalid users be frozen? Does receivePayments permit bank payouts?

No. A capability requires both `allowed=true` **and** `enabled=true`; requested only means requested. Initial pending normally is not allowed, but previously allowed capabilities can remain allowed during permitted review deadlines, including some pending/invalid states.[S6]

Read settings/deadlines and apply approved platform risk policy. Avoid both unauthorized actions and indiscriminate freezing. `receivePayments`, `receiveFromPlatformPayments` and `sendToTransferInstrument` cover different actions.[S6]

Changed data can trigger reverification. Account-holder updated webhooks concern capability changes, not every legal-entity data change.[S7] Design contract-compliant readback, deadlines, remediation and support ownership—not one-time registration.

### Q3: Does linking PayPal grant refunds or delayed disbursement?

No. Current integration checks require reading merchant integration before enabling payments: `payments_receivable`, `primary_email_confirmed`, appropriate third-party permissions and relevant PPCP vetting/capabilities. Sandbox defaults do not prove production eligibility.[S8]

Payment/refund/partner-fee/delayed-disbursement/dispute permissions are distinct. Production requires approved partner admission and representative review.[S8] Linking an account is neither universal tool access nor authority for each funds operation.

Keep identity documents and attestations in provider-hosted or approved sensitive-data flows. Models receive minimal status/remediation codes, not documents, bank sign-ins, verification codes or declarations made on someone's behalf.

## ③ 🧭 Architecture

Select funds responsibility before onboarding UI.

```mermaid
flowchart TD
    A["Marketplace onboarding"] --> B{"Funds model/channel"}
    B -->|Stripe| C["Direct / Destination / Separate charges-transfers"]
    B -->|Adyen| D["Accounts/balances/per-capability"]
    B -->|PayPal| E["Partner/merchant integration/permissions"]
    C --> F["Country/entity/version/action capability"]
    D --> F
    E --> F
    F --> G{"Hosted/embedded meets UX?"}
    G -->|Yes| H["Safe onboarding and original readback"]
    G -->|No| I["API-only with sensitive-data/review responsibility"]
```

Seller enablement must not directly execute funds movement.

```mermaid
flowchart LR
    S["Authenticated seller"] --> O["Hosted/embedded/API onboarding"]
    O --> P["Provider identity/risk checks"]
    P --> C["Original capability/permission/requirements/deadline"]
    C --> A["Platform action eligibility"]
    A --> L["Relevant listing/checkout/split flow"]
    L --> G["Specific buyer/seller/platform funds authority"]
    G --> X["Payment/transfer/payout adapter"]
    X --> R["Original funds/balance/reconciliation/recovery"]
```

Return pages and uploads trigger checks, not success.

```mermaid
sequenceDiagram
    participant Seller
    participant Agent
    participant Provider
    participant Gate as Platform control
    Seller->>Provider: Submit through authorized hosted flow
    Provider-->>Agent: Return/capability event
    Agent->>Gate: Refresh status
    Gate->>Provider: Current account/capabilities/permissions/requirements
    alt Missing data or target action unavailable
        Gate-->>Seller: Explicit remediation/restricted/unsupported and owner
    else Target action eligible
        Gate-->>Seller: Display only specific enabled capability
        Seller->>Gate: Separately authorize business/funds action
        Gate->>Provider: Scoped idempotent command
        Provider-->>Gate: Original result or explicit unknown
    end
```

## ④ 📊 Selection matrix

| Path | Fit/ecosystem | Integration effort | Risk boundary | Fee/TCO |
|---|---|---|---|---|
| Stripe Connect | Software/service/multi-seller platforms | Charge type/account version/UI/events | Funds path affects refunds/disputes/capabilities; sandbox may not enforce all | Pricing model/region/active accounts/payouts/processing/FX/disputes |
| Adyen for Platforms | Enterprise splits/accounts/payouts | Legal entities/account holders/balances/UI | Allowed plus enabled; legitimate review continuation | Actual enterprise/payment/account/payout contracts |
| PayPal platforms | PayPal seller/partner ecosystem | Referrals/integration state/permissions/go-live | Linked is not all permissions; sandbox versus production | Region/product/platform/processing/disbursement contract |
| Hosted/embedded | Lower sensitive-UI maintenance | Identity binding/temporary links/readback | Provider completion is not platform eligibility | Maintenance benefit unmeasured |
| API-only | Essential custom operations | Sensitive data/rules/versions/remediation | More privacy/audit/review responsibility, not bypassed checks | Engineering/governance/review/support |

Confirm actual countries/entities/products/funds models with providers. This is not legal approval or a global availability guarantee.

## ⑤ 🧪 Regional fee illustration and seven cards

Stripe pricing requests redirected to **Japan, JPY**. Do not treat this as USD or the customer's quote. Its platform-handles-pricing option lists JPY200/active account/month and0.25%+JPY250/payout.[S9]

```text
Synthetic Japan example:100 billable active accounts,20 payouts,JPY2,000,000 total
Accounts:100×JPY200=JPY20,000
Payout fixed:20×JPY250=JPY5,000
Payout proportional:JPY2,000,000×0.25%=JPY5,000
Subtotal JPY30,000
Excludes processing/tax/FX/cross-border/disputes/losses/platform/human costs
Rates official_list_price; workload synthetic; actual bills/conversion/latency not_measured
```

Plan: incomplete return, requested-not-allowed, permitted review continuation, disabled payout, v1/v2 mappings, revoked permissions, duplicate/reordered events and sandbox capability enforcement. No real merchant creation or charges.

[H5](../reports/2026-12-21-commerce-selection/marketplace-sellers/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/marketplace-sellers/index.en.html) explain architecture, not invented pass rates or latency bars.

**Daily watch**: PayPal's current checklist was read live (page updated December3), including permission and go-live requirements. Stripe's current v2 docs separately document eventual capability consistency/configuration events; v1 fields are not interchangeable.[S3][S8] Neither establishes a same-day launch or independently measured breakthrough.

## ⑥ 🛠️ Launch checklist

- [ ] Define funds model, seller role, refunds/disputes/negative-balance responsibility.
- [ ] Confirm country/entity/product/account-version capabilities.
- [ ] Bind temporary hosted links to the authenticated seller.
- [ ] Return pages refresh state, not blanket verified/charge/payout success.
- [ ] Keep minimal capability/permission/requirement/deadline metadata.
- [ ] Implement v1/v2 models/events separately.
- [ ] Handle Adyen settings and legitimate review continuation correctly.
- [ ] Separate charges/transfers/bank payouts/available balance.
- [ ] Verify PayPal features/permissions/PPCP eligibility.
- [ ] Provider permission does not replace platform policy or transaction authority.
- [ ] No identity documents, bank credentials, codes or personal attestations in models.
- [ ] Monitor requirements/revocation/exceptions with human owners.
- [ ] Sandbox success is not production capability/partner admission.
- [ ] State currency/region/pricing model and extra costs explicitly.

**Official sources, accessed December22 BJT**

- [S1 Stripe hosted v1](https://docs.stripe.com/connect/hosted-onboarding.md?accounts-namespace=v1&locale=en-US)
- [S2 Verification v1](https://docs.stripe.com/connect/handling-api-verification.md?accounts-namespace=v1&locale=en-US)
- [S3 Verification v2](https://docs.stripe.com/connect/handling-api-verification.md?accounts-namespace=v2&locale=en-US)
- [S4 Charge types](https://docs.stripe.com/connect/charges.md?locale=en-US)
- [S5 Capabilities](https://docs.stripe.com/connect/account-capabilities.md?accounts-namespace=v1&locale=en-US)
- [S6 Adyen settings](https://docs.adyen.com/platforms/verification-overview/capabilities/)
- [S7 Adyen verification](https://docs.adyen.com/platforms/verification-overview/); [onboarding](https://docs.adyen.com/platforms/onboard-users/)
- [S8 PayPal checklist](https://developer.paypal.com/platforms/integration-checklist), read live.
- [S9 Stripe Japan pricing](https://stripe.com/jp/connect/pricing)

The official Microsoft H5 icon identifies only a reference product/fulfillment ERP, not a payment/KYC provider. AI-assisted research; no actual sellers or financial actions.
