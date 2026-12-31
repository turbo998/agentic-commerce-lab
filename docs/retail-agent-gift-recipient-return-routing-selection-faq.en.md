# Gift-return agents: the recipient's return rights do not transfer the purchaser's payment authority

[中文](retail-agent-gift-recipient-return-routing-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no gift receipt, RMA, email, gift card, exchange or charge was created. Commercial KPIs and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A gift recipient asks an AI agent for a different size without involving the purchaser. The workflow must distinguish original payer, gift recipient, returnable gift items, notification destination, credit beneficiary and any new exchange payment.

A concrete selection boundary: Loop's gift-return guide says merchants using Shopify's native exchange functionality **cannot currently support that Loop gift-return path**, because it cannot prevent notification of the original purchaser. Its gift recipients may receive store credit or an exchange, not a refund to the original payment method.[1] Do not generalize this into “Shopify cannot handle any gift return”; it is the documented integration-path restriction.

- **Loop**: Useful for its documented gift-receipt/QR and assisted-inquiry paths, subject to native-exchange compatibility and notification review.[1]
- **ReturnGO**: The cited Gift Returns feature supports **store credit/new gift card only**, not the same exchange choices as Loop. Premium/Pro/Enterprise plan eligibility is documented.[2]
- **AfterShip Returns**: Gift resolutions include credit or exchange, but support differs by commerce platform. The guide lists no gift store-credit resolution for BigCommerce or Salesforce Commerce Cloud, while exchanges are supported.[3]

**Update note**: ReturnGO labels its guide “Last Updated: June 14, 2026.” AfterShip's new-platform returns-page guide is dated November 16, 2026 and distinguishes page presentation from return-policy enforcement.[4] These documentation dates are not feature launch assertions. No January 1 same-day release was verified.

## 2. Business and architect Q&A

### Q1: Can the agent treat a gift recipient as the original buyer after finding the order?

No. Keep the original order/payer separate from the recipient's approved contact, shipping and permitted gift resolution. Resolve gift-item scope through the supported receipt/lookup or merchant-assisted process; do not reveal the purchaser's entire order/profile to solve one gift request.

Loop allows the purchaser to select products for a gift receipt, including multiple receipts for different recipients. Its no-order-information path is an inquiry for manual merchant handling, not an already authorized completed return.[1] A QR/receipt link is sensitive workflow material; do not publish it in model traces or treat it as unrestricted order-management authority.

ReturnGO can create a store customer record for the gift recipient when contact details are updated in its flow. AfterShip keeps recipient details on the RMA; its guide limits recipient-address editing to Admin/Manager roles.[2][3] Do not silently replace the original purchaser's global profile/email with the recipient's details to redirect messages.

### Q2: Will the purchaser stay uninformed, and can credit be sent anywhere?

Do not make an unconditional secrecy promise. Verify the entire notification chain: return app, commerce platform, exchange order, gift-card provider and marketing integration. Loop's native-exchange limitation is precisely a notification incompatibility. Its guide also warns that Loop notifications plus a Klaviyo gift event flow can send duplicate inquiry messages.[1]

AfterShip's guide routes return updates to the recipient and stores their address/contact under Recipient. Its credit implementation can use the commerce platform or a configured third-party credit app; issuance and delivery must be reconciled in that chosen system.[3] Loop's documented store-credit automation uses Shopify's Gift Card API, so “store credit” is not necessarily a native customer-account credit balance.[5]

Bind recipient/beneficiary, merchant/store, currency, amount, RMA and resolution. A request confirmation is not a gift card issued, email delivered or new order fulfilled. Keep gift-card codes and redemption links outside general model context.

### Q3: What if the exchange costs more, or the desired size is unavailable?

AfterShip documents recipient payment of an upsell difference through the merchant's configured Shopify or Stripe checkout. That is a **new recipient-approved payment**, not permission to charge the purchaser's original card. Its gift flow does not offer original-payment refunds.[3]

Loop documents an out-of-stock gift exchange becoming store credit when its Automated Out of Stock feature is enabled, otherwise Needs Review. Explain the merchant's configured outcome rather than inventing a substitute or credit policy.[1]

ReturnGO's cited gift feature exposes only its supported credit/gift-card resolutions.[2] A normal return feature elsewhere in a platform does not prove availability inside its gift path. If original-order information, recipient identity, resolution eligibility or notification behavior is uncertain, route to an authorized merchant reviewer, not a broad payment/refund tool.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Recipient asks to return or resize a gift] --> B{Gift evidence available}
    B -->|Receipt or supported lookup| C[Verify gift-item and recipient scope]
    B -->|Missing| D[Merchant-assisted inquiry]
    C --> E{Actual platform and integration support}
    D --> E
    E -->|Loop| F[Check native-exchange restriction and allowed resolution]
    E -->|ReturnGO| G[Eligible credit or new gift card]
    E -->|AfterShip| H[Platform-specific credit or exchange]
    F --> I[Confirm beneficiary notifications and any new payment]
    G --> I
    H --> I
    I --> J[Execute authorized RMA and verify separate receipts]
```

```mermaid
flowchart LR
    U[Gift recipient] --> A[Agent explains supported outcome]
    O[Original order and payer] --> C[Control plane<br/>Gift-item scope Recipient Beneficiary Notifications Consent]
    A --> C
    C --> L[Loop gift workflow]
    C --> R[ReturnGO gift policy]
    C --> S[AfterShip platform-specific gift path]
    L --> D[Data plane<br/>RMA Goods receipt Credit or exchange order]
    R --> D
    S --> D
    D --> N[Recipient notification and issuance evidence]
    D --> P[Separate recipient checkout if extra payment]
    N --> V[Commercial reconciliation]
    P --> V
```

```mermaid
sequenceDiagram
    participant U as Gift recipient
    participant A as Agent
    participant C as Merchant control
    participant R as Returns platform
    participant P as Credit or checkout provider
    U->>A: Request different size or gift credit
    A->>C: Gift reference selected item and desired outcome
    C->>R: Verify actual gift workflow and notification compatibility
    R-->>C: Supported resolutions or merchant review
    C-->>U: Recipient details fees credit/exchange and disclosure
    U->>C: Confirm exact supported resolution
    C->>R: One authorized gift RMA operation
    R-->>C: RMA and later goods/exchange evidence
    C->>P: Separate authorized credit or recipient checkout
    C->>P: Read issuance/payment outcome
    C-->>U: Distinct request credit payment and shipment states
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Loop gift returns/receipts | Existing Loop; QR/selected gifts and assisted inquiries | Cited Shopify-native-exchange incompatibility; recipient credit/exchange only; OOS policy | Guide says should be available on all plans; verify contracted configuration and notifications | Returns contract, logistics, credit liability, exchange fulfillment and support |
| ReturnGO Gift Returns | Credit/gift-card gift resolutions | Not an exchange-equivalent gift path; policy rules must include gifts | Premium/Pro/Enterprise per guide; recipient record/notifications separate | Plan, RMA handling, credit/gift-card operation and review |
| AfterShip Returns gift path | Multiple supported commerce platforms; manual/automatic paths | Resolution support varies; original-payment refund hidden; new recipient checkout for upsell | Essentials/Premium/Enterprise guide; new AfterShip Platform has different setup | Plan, logistics, credit provider, checkout and notification operation |
| Merchant-assisted controlled agent | Missing receipt or unresolved beneficiary/privacy case | Human validates gift scope and actual support; no improvised purchaser-card charge | Uses contracted returns/order/credit systems, not a new gift-value ledger in the model | Model/intake, authorized review, API/state and exception cost |

No numeric `official_list_price` was verified. Issued credit is an obligation/value transfer, not collected revenue or measured retention lift.

## 5. Measurement plan and visual study

Planned cases: multiple gifts on one order; no original-order details; Loop with native exchange enabled; platform without gift credit; out-of-stock exchange; duplicate notifications; and uncertain credit issuance before a retry.

| Measure | Value | Evidence class |
|---|---|---|
| Correct recipient/item/beneficiary and notification route | `null` | `not_measured` |
| Gift exchange completion, realized retention, P95 | `null` | `not_measured` |
| Universal per-gift-return rate | Unverified | Not `official_list_price` |
| Gift cases and operating budgets | Illustrative | `synthetic` |

`C_gift = model/intake + returns platform + recipient verification + notification + credit/exchange reconciliation + exceptions`. Show shipping, price difference and issued credit separately from software operating costs.

[Interactive H5](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/gift-recipient-return-routing/index.en.html).

## 6. Commercial launch checklist

- [ ] Preserve original payer, recipient and credit beneficiary as separate identities.
- [ ] Validate gift-item scope without disclosing unrelated order/profile data.
- [ ] Route missing-order inquiries to the documented assisted process.
- [ ] Verify actual returns-platform/commerce-platform/plan compatibility.
- [ ] Check Loop's native-exchange notification restriction before promising privacy.
- [ ] Confirm gift-specific resolutions, not general platform features.
- [ ] Keep recipient RMA details separate from purchaser global contact data.
- [ ] Map every notification producer and prevent duplicate inquiry messages.
- [ ] Bind credit amount/currency/beneficiary and keep codes out of model logs.
- [ ] Require recipient-approved checkout for an upsell difference.
- [ ] Explain configured out-of-stock treatment before execution.
- [ ] Reconcile original RMA, credit/payment and exchange receipts before retrying.

### Official evidence

1. [Loop Gift Returns and Gift Receipts](https://help.loopreturns.com/en/articles/1911041)
2. [ReturnGO Gift Returns, updated June 14, 2026](https://support.returngo.ai/gift-returns)
3. [AfterShip gift-return resolutions/platform support](https://support.aftership.com/en/returns/articles/15389151-enable-gift-returns-for-your-customers)
4. [AfterShip new-platform returns page, November 16 guide](https://support.aftership.com/en/platform/articles/18347520-set-up-your-returns-page)
5. [Loop Store Credit Automation implementation](https://help.loopreturns.com/en/articles/1910081)

AI-assisted synthesis. No real gifting flow or notification delivery was tested. Screenshots, signed attachment links and personal author bylines from source pages are not archived. Returns, privacy, finance and payment owners must review.
