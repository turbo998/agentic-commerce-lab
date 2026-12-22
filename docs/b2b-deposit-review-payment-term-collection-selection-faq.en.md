# B2B checkout deposits: review submission, deposit collection and balance maturity are separate

[中文](b2b-deposit-review-payment-term-collection-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/b2b-deposit-review/index.en.html)

## ① Summary: showing a deposit at checkout does not mean it was collected

**For a Shopify company location that submits orders as drafts for review, the deposit is shown but not immediately captured.** The merchant must review/confirm and use a supported charge, invoice or actual manual-payment-recording path. The balance's payment terms do not themselves guarantee later collection. [S1][S2][S3]

**Synthetic case:** a wholesaler requires an approved deposit before releasing a retailer's seasonal order, with the balance due under agreed terms. An agent drafts the commercial terms and explains the actual state. No order was submitted, card charged, payment recorded, invoice/email sent or Flow workflow created.

This topic is **seller-side B2B deposit eligibility and review/collection sequencing**, not consumer preorders, asynchronous bank settlement or the buyer's ERP supplier-advance application. Official primary bodies accessed **2026-12-23 BJT**. S1/S2 explicitly limit deposit requirements to **Shopify Plus**. Card vaulting in S3 requires **Shopify Payments** and its own customer/location permissions. Do not copy one prerequisite to every B2B feature or claim a launch date from a documentation crawl.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: keep terms, review, payment evidence and fulfillment policy independent

### Q1: what is a deposit based on, and when is the remaining balance due?

S1 supports company-location or draft-order terms; the deposit is due up front and the remainder follows the actual terms. Net terms start when the order is placed. Its ordinary “due on fulfillment” term refers to all items being fulfilled, while fixed-date terms are available on individual draft orders.

**S2 specifically says a draft-order deposit is a percentage of the order subtotal, excluding tax and shipping.** Do not multiply the grand total by the deposit percentage and label that the documented draft-order rule. Read the actual returned/requested deposit and remaining amount, with currency/discount treatment intact.

S4's dynamic-payment-terms tutorial uses a cart-total condition, but that eligibility threshold is not the deposit calculation base. It also distinguishes event terms `FULFILLMENT_CREATED` and `ORDER_FULFILLED`; do not collapse per-fulfillment and entire-order maturity. The tutorial is unpinned; verify the deployed Function API version, account eligibility and supported operation before implementing. Its example percentages, dates and thresholds are examples, not mandatory policy or prices.

### Q2: how do review checkout, manual payment and a saved card change the collection state?

A company location configured for review submits a **draft**. S2 says it is not complete until the merchant creates the order or the customer submits payment after receiving an invoice. S1/S3 say selecting a deposit/card during review checkout does not charge it immediately. Treat review acceptance and actual deposit collection separately.

For ordinary deposit collection, S1 says a captured deposit becomes `Partially paid`; a manual method remains `Payment pending` until the merchant records the received payment. The administrative recording is not independent proof of a bank transfer; reconcile the external receipt before asserting paid or releasing under the merchant's policy.

S3 says customers vault cards to a company location and authorized location users can use/manage them. Merchant staff need the relevant permissions, including the draft-specific permission to charge a vaulted method. Vaulting is not an unlimited agent spending mandate. Bind the actual charge to the approved order, amount, customer/location and current policy; never handle card data in the research or model context.

S3 also says deleting a location's vaulted card prevents future-order use but can still leave it chargeable for existing pending orders placed with that card. Do not promise that deleting a saved method cancels an existing obligation or prevents every existing-order charge. Route disputes over authority to the commercial owner rather than inventing revocation semantics.

### Q3: will reaching the due date automatically collect the balance?

Not from the payment term alone. S1/S3 say saved cards are not automatically charged merely because terms expire. S3 separately documents a **configured Shopify Flow** path using a due-schedule trigger and B2B vaulted-payment action. Distinguish “term matured,” “automation configured and triggered,” “charge attempted,” and “actual payment result.”

A buyer can pay through customer accounts before or after maturity; overdue display is not collection failure proof or new consent. Before a separately authorized charge, re-read outstanding balance and prior payments to avoid charging after a buyer already paid. Automation and customer self-service are concurrent paths.

Keep the merchant's fulfillment-release policy explicit. Due on fulfillment deliberately permits credit exposure; a deposit-only release rule is a business choice, not a universal Shopify requirement. Do not mark the entire order paid from a deposit, or mark fulfillment complete to force maturity. Validate actual draft-order and notification-template behavior without sending anything; S1 warns customized invoice templates may need deposit display updates.

## ③ Three diagrams: eligible deposits, separate ledgers and authorized collection

Text labels describe logical roles; there are no invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["B2B order requiring deposit and later balance"] --> B{"Plus eligibility and approved terms?"}
    B -->|No or unknown| H["Review or supported alternative; no deposit promise"]
    B -->|Yes| C{"Company checkout submits for review?"}
    C -->|Yes| D["Draft and visible deposit; no immediate collection"]
    C -->|No| E["Supported deposit payment path"]
    D --> F["Merchant approval and separately authorized collection"]
    E --> G["Read actual deposit result"]
    F --> G
    G --> I{"Release policy satisfied?"}
    I -->|No| J["Hold or explicit credit decision"]
    I -->|Yes| K["Authorized fulfillment; track remaining balance and actual due event"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial control plane"]
        A["Agent terms proposal"] --> P["Merchant credit, deposit and release policy"]
        P --> R["Authorized company location and exact order approval"]
    end
    subgraph DP["Order and collection data plane"]
        R --> D["Checkout or reviewed draft"]
        D --> T["Actual deposit and payment schedule"]
        T --> C["Supported card, customer payment or manual-record path"]
        C --> L["Payment ledger and external receipt evidence"]
        L --> F["Policy-controlled fulfillment"]
        F --> S["Actual maturity event"]
        S --> W["Configured collection automation or owner action"]
        W --> C
        L --> E["Remaining balance and ERP reconciliation"]
        T --> E
    end
```

### Authorization, deposit and balance sequence

```mermaid
sequenceDiagram
    participant B as Authorized business buyer
    participant A as Agent and policy service
    participant O as Order adapter
    participant M as Merchant approver
    participant P as Payment ledger
    B->>O: Submit checkout with company location
    O-->>A: Draft for review, shown deposit and actual terms
    A->>M: Exact order, subtotal basis, terms and release policy
    M->>O: Approve supported order confirmation
    M->>O: Separately authorize deposit collection or verified manual record
    O-->>P: Actual payment result, not mere deposit display
    P-->>A: Paid portion and remaining balance
    A->>O: Apply authorized fulfillment policy
    opt Later maturity and configured collection authority
        A->>P: Re-read balance and intervening buyer payments
        A->>O: Supported authorized balance-collection action
        O-->>P: Actual attempt and payment outcome
    end
```

## ④ Comparison matrix: deposit policy is not a generic paid flag

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Company-location deposit | Standard wholesale upfront requirement | Actual company/location terms and deposit result | Plus; due date and release policy separate | Shopify B2B commercial configuration | Plan, payment and operations terms |
| Reviewed draft with deposit | Merchant approval before accepting order | Draft identity, confirmation and separate collection | Deposit shown at checkout is not captured | Merchant review workflow | Review and exception workload |
| Manual deposit method | Supported external payment route | Record only verified receipt; reconcile ledger | Pending until recorded; record is not bank proof | Merchant/bank reconciliation | Bank terms and cash application |
| Vaulted B2B card | Supported current/later order charges | Shopify Payments, location/customer/staff permissions | No automatic maturity charge; deletion has existing-order limits | Payment method versus commercial authority | Processing, access governance and support |
| Configured due-schedule Flow | Approved balance-collection automation | Actual trigger/action configuration and result | Due/trigger/attempt/paid distinct; buyer can pay concurrently | Workflow execution, not credit approval | Setup, monitoring and recovery |
| Dynamic payment terms | Conditional eligible checkout rules | Pinned Function API and actual event semantics | Threshold not deposit base; per-fulfillment differs from full order | Checkout customization | App/integration and policy governance |

## ⑤ Cost and benefit: collect the real remainder, not the original order total again

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/b2b-deposit-review/index.en.html) retains `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No collection, credit-loss reduction or checkout conversion was measured.

- `Draft_deposit_basis = Documented_order_subtotal_excluding_tax_and_shipping`; use the native calculated amount and rounding, not a grand-total assumption.
- `Remaining_collectible = Native_outstanding_balance_after_actual_payments_and_adjustments`, re-read immediately before an authorized action.
- `C_total = Applicable_Plus_and_payment_terms + Review_work + Function_or_Flow_integration + Receipt_reconciliation + Collection_exceptions + Credit_exposure`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no invented ROI or performance bars.

**Official prices:** no numeric Shopify plan, processing, app or bank fee list was verified. Documentation's sample deposit rates/cart thresholds are not fees or this synthetic business's approved policy. Amount, volume, credit losses and staff time are unspecified, not zero.

## ⑥ Launch checklist and official sources

- [ ] Confirm Plus deposit eligibility and actual merchant configuration.
- [ ] Bind customer and company-location identity to the correct order.
- [ ] Obtain merchant authority for credit, deposit and release policy.
- [ ] Distinguish review drafts from accepted orders.
- [ ] Do not report a displayed deposit/card selection as collection.
- [ ] Use draft-order subtotal basis without tax/shipping.
- [ ] Read native deposit, outstanding balance and currency rounding.
- [ ] Distinguish net, fixed, per-fulfillment and full-order events.
- [ ] Separate maturity from actual charge configuration and outcome.
- [ ] Verify manual receipt before recording it or asserting paid.
- [ ] Check Shopify Payments and vaulted-method permissions.
- [ ] Explain existing-order limits when a saved card is deleted.
- [ ] Re-read intervening buyer payments before later collection.
- [ ] Validate actual Function/Flow support without creating workflows here.
- [ ] Review customized deposit invoice templates without sending messages.
- [ ] Authorize fulfillment from explicit policy, not manipulated paid/fulfilled labels.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [B2B payment terms and deposits](https://help.shopify.com/en/manual/b2b/checkout-and-orders/payment-terms.md): Plus gate, deposit/review states, manual methods, maturity and notification caveats.
- **S2** [B2B draft orders](https://help.shopify.com/en/manual/b2b/checkout-and-orders/draft-orders.md): actual completion, draft deposit subtotal basis and review configuration.
- **S3** [B2B vaulted cards](https://help.shopify.com/en/manual/b2b/checkout-and-orders/vaulted-cards.md): Shopify Payments, location permissions, no automatic maturity charge, configured Flow and deletion limits.
- **S4** [Dynamic payment terms](https://shopify.dev/docs/apps/build/checkout/payments/payment-terms): threshold versus deposit, event distinctions and Function customization. Tutorial support is not assumed for an unverified pinned deployment.

AI-assisted original architecture synthesis. Merchant credit, finance and fulfillment owners approve actual terms and actions; none executed.
