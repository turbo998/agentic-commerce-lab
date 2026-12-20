# Multilingual returns: original-payment refund authority selection FAQ

**Language**: English | [中文](multilingual-returns-original-payment-authority-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 4  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/returns/index.en.html)  
**Evidence**: Official sources and `synthetic` cases; resolution, refund success and latency are `not_measured`.

## ① 📌 Selection conclusions

**Agents can interpret language; business and payment systems must determine ownership, eligibility, refund amount and destination.** Return approval, receipt, restocking, refund submission and settlement are separate states.

- **Shopify-managed orders**: Let Shopify's order/refund interfaces own refund writes. Do not independently initiate the same Stripe or PayPal refund.
- **Custom commerce with a PSP**: The order service determines eligibility and amount, the original PSP executes refunds, and CRM displays verified states.
- **Multi-brand, cross-border or complex servicing**: Custom code owns durable states and exceptions. Copilot Studio or Agentforce can provide the service entry point without automatically gaining payment authority.
- **Multilingual policy**: Preserve original terms, market and version. Translation must not turn one merchant's or country's window into a worldwide rule.

**Recent capability and requirement watch**: Built for Shopify requires buyer-facing self-service returns/exchanges and subscription apps to use Customer Account API authentication from **2026-12-01**.[S3] This applies to that qualification program, not every Shopify app. `refundCreate` requires an idempotency directive, while the related `returnCreate` support note refers to **2027-01**; do not treat future support as current.[S1][S2]

## ② 🎯 Business and architect Q&A

### Q1: Can the agent immediately refund a buyer's request to “return two items”?

Authenticate through the merchant and verify ownership, then map the request to order lines, fulfilled quantity, prior returns and reasons. Governed policy calculates eligibility and amount. Ambiguity, bundled promotions, over-refunds and special taxes escalate to humans.

Persist original currency and minor units. A display-language change cannot alter currency identity. Partial refunds reconcile line-level discounts and taxes; a localized display string is not an authorized amount. Warehouse and refund ledgers update independently.

### Q2: Why are Shopify returnCreate and refundCreate not interchangeable?

`returnCreate` creates an OPEN return, assumes the customer request was already approved, and establishes reverse fulfillment.[S1] It neither waits for Shopify to approve on your behalf nor proves a refund completed.

`refundCreate` can cover items, shipping, duties and store credit, and can permit over-refunding in specific cases.[S2] This design blocks over-refunds by default; exceptions need independent finance authority. Verify restocking and money states separately.

Shopify App Store requirements direct refunds through the original payment processor; store credit issued during a refund must also use prescribed platform mutations.[S4] The original processor is not an arbitrary bank account, and store credit is not cash settled to the original card.

### Q3: Why read back after the PSP returns a refund object?

Stripe refunds can be pending, require action or fail due to balance and bank processing. Standard refunds return to the original payment method.[S5] Never automatically substitute an account supplied in chat; exceptional alternatives follow PSP guidance and merchant review.

Associate repeated webhooks, timeouts and disputes with the original payment and refund ID. Stripe warns of double reimbursement risks for bank-debit payments.[S5] PayPal idempotency is bounded by API support and retention; `PayPal-Request-Id` is not permanent, system-wide deduplication.[S6]

## ③ 🧭 Visual architecture

Choose the money writer based on the original order's system.

```mermaid
flowchart TD
    A["Multilingual return request"] --> B["Authenticate buyer and order ownership"]
    B --> C{"Shopify owns order/refund?"}
    C -->|Yes| D["Shopify return/refund lifecycle"]
    C -->|No| E["Order eligibility service + original PSP"]
    D --> F["CRM displays verified state"]
    E --> F
    F --> G{"Ambiguity, over-refund or exception?"}
    G -->|Yes| H["Human service / finance review"]
    G -->|No| I["Separate return, stock and refund terminal states"]
```

The language plane holds no refund credentials.

```mermaid
flowchart LR
    U["Buyer message + merchant authentication"] --> A["Multilingual agent"]
    A --> P["Versioned policy + order eligibility"]
    P --> H["Amount and exception approval"]
    H --> L["Single refund writer + operation ledger"]
    L --> S["Shopify or original PSP"]
    L --> W["Independent warehouse return/restock"]
    S --> R["Readback and reconciliation"]
    W --> R
    R --> C["Auditable CRM notification"]
```

Submission remains processing until a verified terminal result.

```mermaid
sequenceDiagram
    actor Buyer
    participant Agent as Service agent
    participant Order as Order/policy service
    participant Refund as Refund writer
    participant PSP as Platform or original PSP
    Buyer->>Agent: Multilingual return request
    Agent->>Order: Authenticated order and specific lines
    Order-->>Buyer: Eligibility, amount, currency and conditions
    Buyer->>Order: Confirm current option
    Order->>Refund: Governed refund instruction
    Refund->>PSP: Idempotent refund on original transaction
    PSP-->>Refund: Refund ID / pending
    Refund-->>Buyer: Submitted, not confirmed settled
    PSP->>Refund: Event notification
    Refund->>PSP: Read current refund state
    Refund-->>Buyer: Verified terminal state or human handling
```

## ④ 📊 Platform and funding matrix

| Path | Best fit | Integration effort | Risk boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Shopify returns/refunds | Shopify-managed orders | Low to medium; precise lifecycle mapping | Return is not refund; version and idempotency must match | Shopify merchant and processor | Plan, original PSP and merchant contract, unverified |
| Stripe Refund API | Custom commerce originally collected by Stripe | Original IDs, asynchronous events and readback | Original method, cumulative cap, failures and disputes | Original payment's supported methods | Original processing fees generally not returned; contract-specific [S5] |
| PayPal API / Toolkit | Original PayPal captures | Capture/refund IDs and deduplication | Toolkit does not approve amounts; API-specific idempotency | Original transactions and account eligibility | Regional and refund terms, unverified |
| Copilot Studio + Dynamics 365 | Internal service and cross-system tasks | Connectors, licensing and governance | Downstream access and refund approval are independent | Supported connectors | License + flows + review, `not_measured` |
| Salesforce Agentforce | Existing Salesforce servicing | CRM, actions and data permissions | Closed CRM case is not PSP settlement | Salesforce ecosystem; action eligibility separately verified | Agreement + action runtime, unverified |
| Foundry + custom code | Multi-brand and complex exceptions | Higher; own ledgers and adapters | Single writer, versioned policy, reconciliation and recovery | Custom commerce / ERP / PSP | Models + tools + storage + operations, `not_measured` |

This is architecture positioning, not a claim that every CRM natively supports every PSP. Bypassing a platform-managed refund with a separate PSP call risks duplicate refunds and inconsistent states.

## ⑤ 🧪 Cost and seven cards

```text
Complete case cost = models/translation + order queries + review + reverse logistics
                   + unreturned original fees + FX/tax handling + reconciliation
Safe automated resolution = policy-compliant cases without later duplicate reimbursement
                            / eligible service cases
Refund terminal success and actual bank settlement time: separate measures
Missing or zero denominator: undefined, not zero
```

Randomize by case or buyer. Retain repeat contacts, escalations, disputes and failed refunds; ending a chat is not resolution. Measure policy errors, double compensation, recontacts and margin after refunds. No customer or payment trial was conducted; all commercial outcomes remain `not_measured`.

The [seven cards](../reports/2026-12-20-commerce-selection/returns/index.en.html) define planned ownership, original-payment, amount and state checks. Vendor example “success rates” are not reused as measurements.

## ⑥ 🛠️ Launch checklist

- [ ] Verify buyer authentication, ownership and market-specific policy version.
- [ ] Map language to exact order lines, quantity and original currency.
- [ ] Separate approval, receipt, restocking and refund states.
- [ ] One writer owns platform-managed refunds; no duplicate PSP call.
- [ ] Verify idempotency by mutation/API version.
- [ ] Independently authorize over-refunds, credit and special taxes.
- [ ] Never present pending/requires_action/failed as settled.
- [ ] Chat content cannot replace the original refund destination.
- [ ] Correlate disputes and refunds to avoid double compensation.
- [ ] Translation preserves policy/legal scope and minimizes sensitive data.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Shopify returnCreate, 2026-10 documentation](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/returnCreate); 2027-01 note is future-version guidance.
- [S2 Shopify refundCreate, 2026-10 documentation](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/refundCreate); documents required idempotency from 2026-07.
- [S3 Built for Shopify authentication requirement](https://shopify.dev/changelog/posts/built-for-shopify-requirements-for-returns-and-exchanges-and-subscription-apps); published June 17, effective December 1, 2026 in the body.
- [S4 Shopify original-processor refund requirement](https://shopify.dev/changelog/posts/process-refunds-only-through-the-original-payment-processor-requirement-update); published March 20, published-app deadline April 22, 2026.
- [S5 Stripe refunds](https://docs.stripe.com/refunds?locale=en-US).
- [S6 PayPal idempotency](https://developer.paypal.com/reference/guidelines/idempotency/); official indexed excerpt, direct body unavailable.
- [Official PayPal Agent Toolkit](https://github.com/paypal/agent-toolkit).

AI-assisted research; merchant legal review remains necessary for policies and jurisdictional rules. Not legal advice or payment certification.
