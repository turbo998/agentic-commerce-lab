# Retail buying agents: unused capture budget is not necessarily available credential budget

[中文](retail-agent-multi-purchase-reservation-budget-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Interactive study](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/architecture.en.svg)

> Official sources retrieved 2026-12-31 BJT. Architecture and arithmetic are `synthetic`; payments, conversion, latency and production eligibility were not tested. Business metrics are `null / not_measured`.

## 1. Executive selection conclusions

**Decision**: A shopper approves a list, substitutions and a total ceiling. Some items are unavailable, so an AI agent proposes two purchases. Keep **approved shopping scope**, **credential reservations**, **processor authorization/capture** and **merchant orders** as separate records. A lower captured amount does not establish reusable credential capacity.

The distinctive boundary is in Stripe's current **private-preview agentic-token** flow: each issued-token resolve reserves a specified amount; omitting `amount_reserved` reserves the entire remaining mandate amount. Repeated resolves are allowed only while reservation capacity remains. In contrast, the **seller-granted SPT** third-party resolve is one-time. These similarly named endpoints are not interchangeable.[1][2]

- **Existing Stripe sellers**: Prefer a seller-scoped SPT for each confirmed transaction. Bind the real seller profile, currency, total and expiry; do not turn a conversation-wide ceiling into every seller's token limit.[2][3]
- **Multi-purchase agent platform**: Consider agentic tokens only after private-preview admission, card-network enrollment and purchase-mandate validation. Maintain an application budget ledger; this is not a generally available wallet.[1]
- **PayPal estate**: Separate Agent Toolkit merchant API access from Braintree ACP delegated-payment allowances. A tool called “capture” does not itself establish the buyer's consent.[4][5]
- **Enterprise-funded shopping**: A corporate virtual card is an issuer program with card/cardholder controls, not a substitute for buyer approval or a transactionally exact multi-merchant budget ledger.[6][7]

**Dated development**: The Visa Acceptance **Intelligent Commerce Connect** guide is marked **PILOT**, last published December 15, 2026.[8] Stripe's agentic-token examples pin `2026-12-16.preview`; that is an API example version, not a verified release date or GA announcement.[1] No December 31 same-day release was verified.

## 2. Business and architect Q&A

### Q1: If the customer approved USD 100 and only USD 40 was captured, can the agent spend USD 60 elsewhere?

Not from that subtraction alone. A synthetic USD 100 mandate might have a USD 40 credential reservation plus an uncertain payment attempt. `usage_details.amount_captured` can still be zero even after credentials were returned. Stripe documents the limit on the **sum reserved**, not “maximum minus captured.” Missing reservation or payment evidence must remain unknown.[1]

The application should store approved items/substitutions, seller constraints, currency, total ceiling, expiry and purchase attempt associations. It should reserve each proposed purchase atomically in its own control-plane ledger before requesting credentials. Serialize or otherwise enforce the shared ceiling across concurrent agents. This is a recommended merchant/agent control, not a claim that Stripe supplies a distributed cart transaction.

Do not assume failed checkout, an unavailable item or a smaller capture restores reserved capacity: the cited agentic-token guide does not establish a general release/reallocation operation. Resolve the provider-backed outcome and obtain new approval/credentials where necessary. Never try to “use the remainder” by replaying a single-use credential.

### Q2: Which identity and approval apply to each payment route?

**Stripe seller SPT**: The agent grants access to the seller's `network_business_profile`. The current guide lists the US, Canada and specific European countries for agents, buyers and sellers; this is not worldwide availability. Its examples use `2026-09-30.preview`. Customer next actions can still occur.[2][3]

**Stripe agentic tokens**: The token is bound to the agent platform, not one business. Only Visa/Mastercard cards are documented; Stripe enrolls the platform with each network and provisions TRIDs. Mandate context includes seller/product, customer and device details. If enrollment requires a step-up, a return redirect is not success: retrieve the SPT and confirm `active` before resolution. Stripe documents integration with Visa Intelligent Commerce and Mastercard Agent Pay on the platform's behalf; this does not prove that independently joining either network is unnecessary for every other integration.[1]

**Visa direct**: Production needs solution approval and applicable VIC/TAP/VTS/Payment Passkeys onboarding and certification; eligible cards must be tokenizable and CTF-enrolled. The direct Agent Provider versus Agent Enabler model changes who holds the TRID. Sandbox documentation is not production admission.[9] The separate Visa Acceptance Connect pilot must not be relabeled as unrestricted direct VIC access.[8]

**PayPal**: Toolkit app credentials represent merchant API authority. Its example says capture follows user approval; enforce that in server-side policy, not only a prompt. Braintree's documented ACP path is a specific ChatGPT Apps SDK/MCP integration: the one-use nonce is bound to merchant ID, maximum amount, currency and expiry. It is not a reusable buyer-wide spend account.[4][5]

### Q3: Can corporate virtual-card controls replace the agent's budget service?

No. Stripe Issuing controls are useful outer constraints, but aggregation is best effort with a documented delay up to 30 seconds; later tips/fees can exceed a limit. This is a vendor-described aggregation bound, **not measured agent latency**. MCC/category controls are not SKU/substitution checks, and merchant-ID controls are private preview.[6]

Commercial Issuing is documented for Canada, the US, UK and supported EEA countries. Other card offerings have different availability; do not infer general commercial VCN eligibility from consumer or stablecoin-backed programs.[7] Validate the issuer program, cardholder, funding and merchant acceptance. Keep agent proposals read-only until employee budget-owner approval and the actual payment route are established.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Approved list with partial availability] --> B{Funding and merchant path}
    B -->|Known Stripe seller| C[Seller-scoped SPT per transaction]
    B -->|Admitted agent platform| D[Private-preview agentic-token reservations]
    B -->|Braintree ChatGPT app| E[One-use merchant allowance]
    B -->|Enterprise card program| F[VCN plus application budget ledger]
    C --> G{Current approved scope and capacity known}
    D --> G
    E --> G
    F --> G
    G -->|No| H[Reconcile or ask buyer]
    G -->|Yes| I[Execute bounded attempt and verify receipts]
```

```mermaid
flowchart LR
    U[Buyer or employee] --> A[Agent proposes available items]
    A --> C[Control plane<br/>Identity Approval scope Budget reservations Attempt ledger]
    C --> S[Stripe seller SPT<br/>Seller profile bound]
    C --> T[Stripe agentic tokens<br/>Platform enrollment Amount reservations]
    C --> P[PayPal Toolkit or Braintree ACP<br/>Merchant action or nonce allowance]
    C --> V[Corporate VCN<br/>Issuer controls and funding]
    S --> D[Data plane<br/>Processor authorization Capture Merchant order]
    T --> D
    P --> D
    V --> D
    D --> R[Reconciliation<br/>Reserved Authorized Captured Ordered]
    R --> C
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Agent
    participant C as Budget control
    participant P as Credential provider
    participant M as Merchant and processor
    U->>C: Approve items substitutions ceiling and expiry
    A->>C: Available-item proposal and current total
    C->>C: Validate scope and reserve application capacity
    C->>P: Request correctly scoped credential
    P-->>C: Active or customer action required
    C-->>U: Complete required hosted action if any
    C->>P: Retrieve current state
    C->>P: Resolve explicit purchase reservation where supported
    P-->>C: Sensitive one-use credential
    C->>M: One associated purchase attempt
    M-->>C: Authorization capture and order evidence
    C->>C: Reconcile unknown outcomes before next attempt
    C-->>U: Item-level outcomes and unresolved budget
```

Credentials remain inside the payment adapter; the model sees opaque references and redacted business state. Redirects, tokens, authorization and order creation are different evidence.

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Stripe seller SPT | Known sellers; seller-profile onboarding and merchant checkout | Seller, currency, total, expiry; seller third-party resolve is once only | Stripe or configured third-party processing; do not copy issued-token semantics | Model/API operations, processing/payment method, reconciliation and support |
| Stripe agentic tokens | Admitted multi-purchase agent; higher enrollment/mandate work | Explicit `amount_reserved`; omitted amount consumes remaining reservation capacity; step-up/readback | Private preview, Visa/Mastercard only; Stripe network enrollment; team owns global shopping budget | Enrollment/commercial terms, model calls, resolves, processor and exception costs; no universal verified rate |
| PayPal Toolkit / Braintree ACP | Existing PayPal APIs versus specific ChatGPT/Braintree checkout; different integrations | Tool authorization is not buyer approval; nonce enforces documented allowance constraints | Merchant app credentials versus delegated nonce; target onboarding/region not proven by a quickstart | Hosting/models, merchant APIs, gateway/processing and human recovery |
| Visa VIC / Mastercard through admitted enabler | Network-level identity/intent credentials; substantial direct certification work | Do not equate network tokenization with paid order or application ceiling enforcement | VIC direct onboarding documented; Mastercard role here verified through Stripe documentation, not direct production admission | Partner/network contract, certification, processor, state and operations |
| Corporate VCN | Enterprise-funded purchases in eligible issuing program | Best-effort aggregation and later adjustments; MCC is not product scope | Issuer/cardholder controls; application owns atomic budget and procurement approval | Issuing/funding/FX/processing, risk, reconciliation and support |

These are layers, not five equivalent checkout APIs. Verify contract/region/merchant eligibility and total operating ownership before choosing. No uniform price or savings claim is established.

## 5. Measurement plan and visual study

Measure approved-scope breaches, unresolved reservations, duplicate attempts, correctly reconciled orders and customer abandonment separately. Compare the same eligible item lists with partial inventory and concurrent proposals. Also test omitted versus explicit reservation amounts, wrong seller, currency changes, customer step-up return, full reservation with zero capture, and an unknown processor result.

| Item | Value | Evidence class |
|---|---|---|
| Conversion, payment success, P95, budget-breach rate | `null` | `not_measured` |
| Cross-platform per-purchase price | Not verified | Not `official_list_price` |
| USD 100 / 40 / 60 examples | Illustrative only | `synthetic`, not actual charges |
| Issuing aggregation delay | Vendor documents up to 30 seconds | Documented control limitation, not our benchmark |

`C_purchase = models + credential/agent platform + processor + budget state/reconciliation + human exceptions`. Separate financial principal from software operating costs.

[Interactive H5](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/study.en.html) · [2560×1440 SVG](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/multi-purchase-reservation-budget/index.en.html). Inputs start blank; synthetic checkboxes grant no spending authority; no performance/probability bars are inferred.

## 6. Commercial launch checklist

- [ ] Bind buyer/employee, approved goods/substitutions, sellers, currency, ceiling and expiry.
- [ ] Keep application reservations, credential reservations, authorizations, captures and orders distinct.
- [ ] Enforce the aggregate application ceiling across concurrent proposals.
- [ ] Use the correct issued versus seller-granted token endpoint and preview version.
- [ ] In agentic-token resolve, specify the intended reservation; do not accidentally reserve the remainder.
- [ ] Do not infer restored capacity from zero capture or failed checkout.
- [ ] Complete hosted next actions and retrieve current provider state before continuing.
- [ ] Validate the seller profile or Braintree merchant allowance against the actual recipient.
- [ ] Keep credentials and device/customer details outside model prompts and public logs.
- [ ] Reconcile uncertain attempts before another credential or purchase attempt.
- [ ] Validate target preview/pilot, country, card and certification eligibility.
- [ ] Cost the issuer/processor, agent runtime, durable ledger and exception operation separately.

### Official evidence

1. [Stripe agentic tokens, private preview](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens)
2. [Stripe seller SPT, including one-time third-party resolution](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=seller)
3. [Stripe agent SPT and country list](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent)
4. [PayPal Agent Toolkit quickstart](https://developer.paypal.com/ai-tools/toolkit.md)
5. [PayPal/Braintree ACP integration and allowance validation](https://developer.paypal.com/agent-ready/agentic-commerce-protocol.md)
6. [Stripe Issuing spending controls](https://docs.stripe.com/issuing/controls/spending-controls)
7. [Stripe Issuing availability overview](https://docs.stripe.com/issuing)
8. [Visa Acceptance Intelligent Commerce Connect, PILOT](https://docs.visaacceptance.com/experience/merchant/ai-agents/intelligent-commerce/overview-intelligent-commerce/)
9. [Visa Intelligent Commerce getting started](https://developer.visa.com/docs/visa-intelligent-commerce)

AI-assisted synthesis of live official documentation. No payment or financial API was called. Direct Mastercard pages returned access errors; no independent direct-program availability claim is made. Payment, procurement and privacy owners must review before deployment.
