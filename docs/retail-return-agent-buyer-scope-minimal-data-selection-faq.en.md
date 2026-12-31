# Retail return agents: app data approval, order visibility and buyer consent are different permissions

[中文](retail-return-agent-buyer-scope-minimal-data-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/architecture.en.svg)

> Retrieved 2026-12-31 BJT. `synthetic` architecture study; no customer records, messages, returns or refunds were accessed/executed. Business outcomes and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A shopper asks an AI agent to return one item from an original order, perhaps through social messaging or guest lookup. The agent needs enough data to identify the authorized order and eligible lines—not an automatic export of the customer's full address, payment details, history and fraud profile.

The distinctive vendor boundary: Shopify's `returnCalculate` can return **null with no errors** for an order unavailable to the signed-in customer. A successful `orderRequestReturn` creates a **REQUESTED** return for the merchant to approve or decline, not an approved refund.[1][2][3]

- **Shopify Customer Account API**: Use authenticated customer context, approved data access, exact scopes and original-order line eligibility. This is the preferred native boundary for a shopper-facing request.[1][4][5]
- **D365 Commerce**: Guest order lookup is separately configurable and can operate without sign-in. Its default personal-data display is **Never**. Lookup visibility is not proof of authenticated return/refund authority.[6]
- **Gorgias + Shopify**: Social-channel shopper verification and action confirmation are different checkpoints. Respect the channel/store integration boundary rather than transferring a broad customer profile between channels.[7][8]

**Dated developments**: Shopify's November 10, 2026 announcement adds per-market self-serve return/cancellation settings and warns that enabling returns without rules permits requests without a time limit.[9] Gorgias's social guide was **updated December 22**, while its actions guide was **updated December 7**; those are documentation updates, not asserted feature launches. No December 31 same-day release was verified.

## 2. Business and architect Q&A

### Q1: If our app has protected-data approval, haven't we already verified the shopper?

No. Shopify protected-data access governs what an **app** may process. Public apps require the documented review; custom-app access follows a different request path, with additional plan qualifications for some store-admin-created apps. Orders themselves are protected customer data even if names/email are omitted.[5]

The Customer Account authentication tutorial separately requires customer login and the customer access token, plus Level 2 access for name/email in that integration.[4] Do not claim that deleting all personal fields from prompts eliminates the platform's access requirements. Instead, keep required identity data in a controlled backend and give the model only the minimum business context.

Scopes are separate again: `customer_read_orders` supports return eligibility/calculation; `orderRequestReturn` requires `customer_write_customers`.[1][2][3] App installation, typed email, a known order ID and a tool connection are not interchangeable with authenticated order access.

Handle null and errors deliberately. Shopify documents null/no-error calculation for another customer's order, and redacted protected fields can accompany HTTP 200 and GraphQL errors.[3][5] Do not convert either into a zero refund, “no fraud,” or permission to look up the person in every tenant.

### Q2: What should the return agent actually read, and when should a person review?

Within the verified store/customer/order scope, read fulfilled and returnable line IDs, remaining eligible quantities, supported reason definitions and the calculated customer-facing amounts/fees. The guide says return eligibility follows the store's return rules at order placement when those rules existed; do not substitute today's generic FAQ or the shopper's language for the actual order rules.[1]

Returnable and nonreturnable lists paginate separately. Preserve the selected original line, quantity and reason; reject stale cross-order IDs and refresh after quantity errors rather than “fixing” them with model guesses.[1][2] Presentment and shop currencies differ in purpose; show the correct customer-facing calculation and label it as a preview, not settled cash.

The model generally needs a scoped reference, selected item/quantity, reason, eligibility state and permitted next step. It does not need the full shipping address, card last four, complete purchase history or a raw identity document just to explain eligibility. Any additional identity/fraud investigation should use a separately authorized merchant workflow with a human review owner and minimized evidence.

D365's guest lookup options demonstrate why this distinction matters: personal data can be hidden even though order status is visible; **Never** is documented as the most secure display option.[6] Do not weaken that setting for conversational convenience or infer return rights from a read-only result.

### Q3: Does a shopper saying “yes” in Instagram authorize an order action?

Not by itself. Gorgias's social guide first verifies order-related shoppers: an already linked social profile is recognized; otherwise a one-time email/SMS code links the shopper to the customer profile. Failed verification routes to the team. A confirmed link is reused in future conversations; it is not a new verification on every message.[7]

The separate **Shopper must validate before action runs** control asks for consent to the action. It is automatically on for documented irreversible actions but can be turned off with acknowledgment; action conditions are also configurable.[8] Thus neither “Gorgias always confirms every action” nor “a yes verifies identity” is accurate.

One Instagram/Messenger integration can be monitored by AI Agent for **one store at a time**; Chat-only Order Management/Flows are not available on those social channels.[7] Validate the actual channel, subscription and connected-store setup; do not promise portal parity.

After an authorized Shopify return request, show the returned ID and **REQUESTED** state, with merchant review pending. Merchant approval, goods receipt, refund initiation and processor settlement are separate downstream evidence. Reconcile the original request after an uncertain result before creating another request or issuing compensation.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Shopper asks to return an original-order item] --> B{Entry path}
    B -->|Shopify account| C[Customer login and approved data scopes]
    B -->|D365 guest lookup| D[Minimized read-only visibility]
    B -->|Gorgias social| E[Linked profile or channel verification]
    D --> F[Establish separate return authority]
    C --> G[Original-order eligibility and minimal data]
    E --> G
    F --> G
    G --> H{Identity scope and action consent valid}
    H -->|No or unclear| I[Authorized merchant review]
    H -->|Yes| J[Request return and report REQUESTED]
    J --> K[Separate merchant review and refund receipts]
```

```mermaid
flowchart LR
    U[Shopper channel] --> A[Agent explains selected return]
    A --> C[Control plane<br/>Store Customer Order scope Minimal fields Action consent]
    C --> S[Shopify Customer Account<br/>Eligibility Calculate Request]
    C --> D[D365 Commerce<br/>Guest lookup with data-display policy]
    C --> G[Gorgias Shopify<br/>Channel identity Action controls]
    D --> H[Authorized merchant return workflow]
    G --> H
    S --> H
    H --> R[Data plane<br/>Return request Merchant decision Goods Refund]
    R --> V[Scoped status and independent receipts]
    V --> A
    C --> X[Separate identity or fraud review<br/>No broad profile in model context]
```

```mermaid
sequenceDiagram
    participant U as Shopper
    participant A as Return agent
    participant C as Scoped control
    participant P as Commerce backend
    participant M as Merchant reviewer
    U->>A: Return selected item
    A->>C: Minimal proposal and channel context
    C->>C: Validate store customer order and identity path
    C->>P: Read current eligible original-order lines
    P-->>C: Quantities reasons calculation or unknown
    C-->>U: Selected scope fees and request status explanation
    U->>C: Confirm this request
    C->>P: Request authorized return
    P-->>C: Return ID REQUESTED or errors
    C-->>U: Requested not refunded
    M->>P: Separate approve or decline workflow
    C->>P: Read later return and refund evidence
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Shopify Customer Account API 2026-10 | Shopper-native self-serve; login, protected data and scope setup | Null/no-error calculation is not zero; request is REQUESTED; line/quantity binding | Merchant retains decision/refund authority; guide minimum API 2026-01 | App/runtime/model work, API integration, return processing and merchant review |
| D365 Commerce guest lookup | Existing Commerce; channel/configuration and display policy | Lookup may be unauthenticated; keep minimized display and separate return control | E-commerce/POS/call-center order visibility, not universal refund endpoint | Commerce/hosting, configuration, customer support and integration |
| Gorgias AI Agent + Shopify social | Existing connected Shopify store, AI Agent subscription; channel setup | Identity verification differs from action consent; one social integration/store | Instagram DMs/Messenger; Chat portal features not automatically available | Helpdesk/AI Agent contract, integrations, conversation operation and escalation |
| Custom agent + merchant adapter | Multiple backends/channels with explicit scoped authority | Team owns data minimization, identity exceptions and uncertain-request recovery | Preserve vendor-specific capabilities; no broad merchant token in prompts | Models, adapter/state/telemetry, approved data handling and humans |

No uniform per-return platform rate was verified. Product/data eligibility and merchant review effort belong in TCO; minimizing prompt fields does not waive required app access.

## 5. Measurement plan and visual study

Planned cases include inaccessible order returning null/no errors, cross-order cached line, stale quantity, redacted data, unverified social shopper, linked-profile reuse and accepted request still awaiting merchant review. A refund or fraud false-positive rate is not inferred from a successful chat.

| Metric or input | Value | Evidence class |
|---|---|---|
| Correct scoped requests / unnecessary PII exposure | `null` | `not_measured` |
| Conversion, refund success, P95 | `null` | `not_measured` |
| Uniform USD/return rate | Unverified | Not `official_list_price` |
| Cases and operating budgets | Illustrative | `synthetic` |

`C_request = identity/channel operation + model/runtime + merchant API/state + approved review + reconciliation`. Separate reverse shipping, inventory recovery and actual refunds from software processing costs.

[Interactive H5](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/return-buyer-data-scope/index.en.html). No synthetic checkbox verifies a real person or authorizes money.

## 6. Commercial launch checklist

- [ ] Separate app data approval, API scopes, customer identity and action consent.
- [ ] Bind every read/request to the correct store, customer and original order.
- [ ] Keep required identity data in the controlled backend, not general prompts.
- [ ] Treat null/no-error and redaction as unresolved access/data states, not zero.
- [ ] Read current eligible lines/quantities and separately paginate both connections.
- [ ] Use actual order rules, market configuration and customer-facing currency.
- [ ] Do not disclose full address/card metadata/history for simple eligibility.
- [ ] Preserve D365 guest-lookup personal-data minimization.
- [ ] Verify Gorgias social identity and action controls independently.
- [ ] Check the actual store/channel subscription and portal feature boundaries.
- [ ] Route additional identity/fraud review to an accountable authorized workflow.
- [ ] Report REQUESTED, merchant approval and refund settlement as separate states.

### Official evidence

1. [Shopify self-serve return guide](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps/build-self-serve-returns)
2. [Customer API 2026-10 orderRequestReturn](https://shopify.dev/docs/api/customer/2026-10/mutations/orderRequestReturn)
3. [Customer API 2026-10 returnCalculate](https://shopify.dev/docs/api/customer/2026-10/queries/returnCalculate)
4. [Shopify Customer Account authentication](https://shopify.dev/docs/storefronts/headless/building-with-the-customer-account-api/authenticate-customers)
5. [Shopify protected customer data](https://shopify.dev/docs/apps/launch/protected-customer-data)
6. [D365 Commerce guest order lookup and personal-data display](https://learn.microsoft.com/en-us/dynamics365/commerce/order-lookup-guest)
7. [Gorgias social identity/channel guide, updated December 22](https://helpcenter.gorgias.com/en-US/enable-ai-agent-on-instagram-and-facebook-messenger-7355524)
8. [Gorgias action conditions/confirmation, updated December 7](https://helpcenter.gorgias.com/en-US/allow-ai-agent-to-perform-actions-567325)
9. [Shopify November 10 per-market self-serve announcement](https://changelog.shopify.com/posts/configure-self-serve-returns-and-cancellations-for-each-market-you-sell-in)

AI-assisted synthesis. No real identity verification or merchant action was performed. Shopify tutorial source includes unavailable embedded code; only readable documented requirements are asserted. Merchant privacy, support and payment owners must review.
