# Repeat-purchase agents: showing a saved payment method does not authorize charging it

[中文](retail-agent-saved-method-redisplay-charge-consent-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/saved-method-display/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/saved-method-display/architecture.en.svg)

> Checked 2027-01-01 BJT for the December 31 shift. Cases are `synthetic`; no real customers, saved credentials or payments were retrieved. Commercial outcomes, model performance and latency are `not_measured`. Accounts v2 migration and Global Payouts credential conversion are out of scope.

## 1. Executive selection conclusions

**Business pain**: A returning shopper says “use my previous card.” The agent finds a saved PaymentMethod and charges it, or support bulk-updates `allow_redisplay` to `always` merely to make old cards appear. This conflates customer ownership, saving consent, redisplay, transaction approval and payment outcomes.

**Conclusion**: Authenticate the merchant/customer context, display eligible options in controlled native checkout, and let the buyer complete applicable confirmation/authentication. The model explains/proposes without payment credentials. Prior storage is not unlimited authority for future orders.

- **Stripe Checkout Sessions + Payment Element**: Follow this integration's guide. Default redisplay requires `allow_redisplay=always`. Legacy `unspecified` methods not appearing does not prove absence or new customer consent.[S1][S2]
- **Adyen**: Bind tokens to the correct shopperReference/merchant scope and distinguish storage consent, one-click and merchant-initiated transactions. Tokens default to one merchant account; Token Groups sharing is separately enabled.[A1]
- **Fresh collection/selection in merchant checkout**: An explicit fallback when identity, consent or compatibility is unresolved—not permission for an agent to request card numbers or borrow another customer's credentials.

**Capability radar**: Current official Stripe/Adyen guides were verified. No December 31 same-day release was confirmed; BJT New Year and retrieval timestamps are not GA claims.

## 2. Business and architect Q&A

### Q1: Why does a Customer-linked method not appear in native checkout?

PaymentMethod `customer` records storage association. `allow_redisplay` controls redisplay and can be `always`, `limited`, or default `unspecified`. Limited can mean a specific subscription context.[S2]

Checkout Sessions + Payment Element defaults to showing only always. Explicit `allow_redisplay_filters` overrides the default; adding one filter does not automatically preserve always.[S1] Display behavior is neither identity verification nor approval of this charge.

Do not bulk-elevate old methods merely to expose them. Stripe requires appropriate prior consent when updating redisplay behavior. If evidence is insufficient, use native consent collection or another payment method.[S1][S3]

### Q2: What do saving consent, successful setup and “use the previous one” authorize?

Saved methods must be used for the stated purpose. Stripe calls for specific consent/records for uses such as off-session charging, including transaction scope, timing/frequency, amount determination and cancellation terms.[S3][S4] SetupIntent sets up future payments; it is not a payment, and later authentication can still be required.[S4]

Recommended merchant controls bind current customer/merchant, cart/order, amount/currency and method selection to one approval. Recheck changes. Do not resolve an ambiguous “previous card” to an uncertain object or expose payment-method IDs/client secrets as free-form model execution arguments.

Adyen distinguishes shopper-initiated one-click, subscription and unscheduled card-on-file transactions.[A3] A created token or displayed option does not prove authorization, capture or settlement.

### Q3: Is removing a saved option merely hiding UI?

Not universally. Stripe warns that removing a method from Payment Element Saved also removes it from an ongoing subscription using it. Review `payment_method_remove` or use account management showing subscription dependencies.[S1] Do not describe method removal as cancellation of every subscription contract.

Adyen token lifecycle events report creation, update and disablement; update application projections accordingly.[A2] Ending display, revoking a delegated use and handling an already-started payment are different. After a timeout, inspect the original PSP operation/order receipt instead of automatically charging another method.

## 3. End-to-end architecture

```mermaid
flowchart TD
    A[Returning shopper requests previous payment method] --> B{Merchant and customer verified}
    B -->|No| C[Secure sign-in or new payment flow]
    B -->|Yes| D{Storage and redisplay consent valid for this integration}
    D -->|Unknown or invalid| E[Native checkout consent or new selection]
    D -->|Valid| F[Show current customer-scoped eligible options]
    F --> G[Confirm this order and amount]
    G --> H[Required PSP authentication and execution]
    H --> I[Independent payment and order receipt]
```

```mermaid
flowchart LR
    U[Buyer intent] --> A[Agent explanation and proposal]
    A --> C[Merchant control<br/>Customer mapping Consent Purpose Current approval]
    C --> S[Stripe Customer and redisplay policy]
    C --> D[Adyen shopper and merchant token scope]
    S --> K[Controlled checkout UI]
    D --> K
    K --> P[PSP transaction and required authentication]
    P --> R[Data plane<br/>Payment states Orders Events Original-operation links]
    R --> C
    R --> H[Human exceptions]
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Agent
    participant C as Merchant service
    participant K as Native payment UI
    participant P as PSP
    U->>A: Repeat-purchase intent
    A->>C: Order proposal without payment credentials
    C->>C: Verify merchant customer scope and consent
    C->>K: Create controlled current checkout
    K-->>U: Eligible options and exact current amount
    U->>K: Select confirm and authenticate if required
    K->>P: Submit this payment
    P-->>C: Receipt Authentication required or unknown
    C->>P: Read original operation when needed
    C-->>A: Independent result and outstanding tasks
    A-->>U: Explain state without assuming financial success
```

## 4. Execution-path selection matrix

| Path | Fit / effort | Gates and reliability | Ecosystem / limits | TCO units |
|---|---|---|---|---|
| Stripe Checkout Sessions + Elements | Existing Stripe; correct Customer-scoped Session and save/display policies | Separate consent, redisplay and charge approval; inspect subscription-removal effects | Not a PaymentIntents UI migration guide; Link and merchant storage differ | Platform/payment products, models, merchant services, support and recovery |
| Adyen Sessions/Advanced + tokens | Existing Adyen; token/shopper association and lifecycle events | Merchant scope, current purpose and transaction type; validate method support | Creating tokens in Sessions does not enable every off-session payment through Sessions; wallet one-click limits apply | Contracts/transactions, integration, events and humans separately |
| Fresh merchant checkout collection/selection | Missing identity, consent or compatibility evidence | Do not display/reuse unresolved credentials; confirm current amount | More interaction, but no model collection of sensitive payment details | Checkout, customer interaction and assistance; not zero cost |

Adyen explicitly excludes stored Apple Pay/Google Pay/Samsung Pay tokens from one-click; subscription/unscheduled usage has separate product support rules.[A3] Storage support is not universal usage support.

This compares commercial integration ownership, not mathematical token security or cross-PSP portability. No universal `official_list_price` or measured cost advantage was verified.

## 5. Outcomes, budgets and seven-card study

For equivalent eligible repeat requests, separately measure identity matching, redisplay eligibility, selection, authentication, payment authorization/settlement and order completion. A displayed card is not conversion.

`C_repeat = models/platform + checkout/PSP + consent handling + state/events + authentication/exception handling`.

The workbench uses explicit synthetic volumes/per-order budgets. Missing inputs remain `not_measured`. It never chooses real payment methods, charges, or stores credentials. Cent-based arithmetic rejects excessive precision/unsafe input.

| Item | Value | Class |
|---|---|---|
| Conversion lift, payment success, P95 | `null` | `not_measured` |
| Universal USD/order rate | Unverified | Not `official_list_price` |
| Redisplay/consent/execution cases | Illustrative | `synthetic`, not payment/model tests |

[Interactive H5](../reports/2026-12-31-commerce-selection/saved-method-display/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/saved-method-display/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/saved-method-display/index.en.html). No sealed model measurements means no probability/performance bars.

## 6. Commercial launch checklist

- [ ] Verify merchant, Customer/shopper and session mapping; masked suffixes do not identify ownership.
- [ ] Distinguish Checkout Sessions/PaymentIntents and Sessions/Advanced parameter semantics.
- [ ] Record saving purpose, redisplay and this payment's approval separately.
- [ ] Do not elevate unknown consent to always; test filter override behavior.
- [ ] Keep client secrets/tokens in controlled PSP/backend flows, not model context.
- [ ] Reconfirm amount/currency/order changes and complete required authentication.
- [ ] Verify Adyen merchant scope, Token Groups and wallet-use restrictions.
- [ ] Show subscription dependencies before removal; deletion is not blanket contract cancellation.
- [ ] Handle token updates/disablement; inspect already-started operations separately.
- [ ] Reconcile authorization, capture/settlement and orders; no blind alternative-method retry.

### Official evidence

- [S1 Stripe Checkout Sessions saved-method redisplay](https://docs.stripe.com/payments/checkout/save-customer-payment-methods)
- [S2 PaymentMethod object](https://docs.stripe.com/api/payment_methods/object)
- [S3 Save during payment, Elements variant](https://docs.stripe.com/payments/checkout/save-during-payment?ui=elements)
- [S4 SetupIntent for future payments](https://docs.stripe.com/payments/save-and-reuse)
- [A1 Adyen tokenization and shopper/merchant scope](https://docs.adyen.com/online-payments/tokenization/)
- [A2 Token creation/lifecycle](https://docs.adyen.com/online-payments/tokenization/create-tokens)
- [A3 Token payment types/restrictions](https://docs.adyen.com/online-payments/tokenization/make-token-payments)

AI-assisted synthesis. Guides were read; no real PSP account/payment executed. Merchant, payment and privacy owners must review; UI configuration is not a legal/network-compliance guarantee.
