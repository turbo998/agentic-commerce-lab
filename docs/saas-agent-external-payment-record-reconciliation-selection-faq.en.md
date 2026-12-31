# Invoice agents: reporting an external refund updates records, not the customer's bank balance

[中文](saas-agent-external-payment-record-reconciliation-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no processor, invoice, payment/refund record, subscription or credit note was operated. Commercial metrics are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A SaaS customer pays through a contracted regional processor, while subscriptions/invoices live elsewhere. A billing agent must reconcile actual collection, the provider's recorded history, invoice application and product state without collecting or refunding twice.

The explicit Stripe boundary: for its own-third-party-processor Billing integration, refunds **cannot be initiated from Stripe**. Process the refund with the real processor, then report it to Stripe and create the appropriate accounting credit note.[1] `report_refund` is not a second payment rail.

- **Stripe Payment Records**: Store payment/attempt history, including off-Stripe outcomes; attach the appropriate record to the invoice. Do not turn model-extracted “paid” text into a guaranteed terminal payment.[1][2]
- **PayPal Invoicing**: Distinguishes automatic hosted-page payment from manually recorded external receipts/refunds, including `MARKED_AS_PAID` and `MARKED_AS_REFUNDED` in its concepts guide.[3]
- **Existing processor + accounting adapter**: Actual funds remain with the processor/bank workflow. Normal verified receipts may synchronize under approved policy; ambiguous allocations or discrepancies require accountable finance review.

**Dated development**: Stripe's **2025-10-29.clover** changelog added PaymentRecord invoice attachment and credit-note linkage. Current examples use **2026-12-16.endive**; example version labels are not new launch dates.[4][5] PaymentAttemptRecordEntry detail remains **preview** in the guide.[2] No January 1 same-day release was verified.

## 2. Business and architect Q&A

### Q1: What evidence should the agent require before marking an invoice paid?

Bind the real merchant, external processor reference, customer/subscription, invoice, amount/currency, factual timestamps and payment outcome. A buyer-uploaded receipt or successful redirect can support investigation, but the backend must obtain the provider-backed outcome and match the actual obligation.

Stripe PaymentRecords contain attempts and lifecycle entries. Reporting a record can begin with an initiated state and later receive guaranteed/failed/cancelled outcomes. Use the same PaymentRecord for retries of that payment; the own-processor guide warns that a new PaymentRecord per attempt creates separate invoice payment entries instead of one consolidated attempt history.[1][2]

PayPal's concepts guide distinguishes externally recorded receipt from payment through its hosted page. Preserve that provenance even when both close the invoice balance.[3] A provider's invoice “paid” state is not independent proof that the reporting application actually saw funds.

### Q2: Can Stripe Billing's off-Stripe path replace the payment processor or its servicing?

No. The current guide requires your direct processor integration and limits business countries and processor countries separately. For example, the processor-country list includes CN while the business-country list does not; a processor operating in a listed market does not make every merchant location eligible.[1]

The documented path supports Payment Element/custom checkout, **not Stripe Checkout**, and its hosted invoice page does not support third-party-paid invoices. Off-Stripe disputes stay outside Stripe. Its recovery path supports configured retry schedules/automations but **not Smart Retries or recovery emails**.[1] Do not transfer a generic Billing feature checklist unchanged to this integration.

The guide also explains a cancelled default PaymentIntent alongside the reported external payment as expected behavior. A support agent must not retry that cancelled entry as if it were the missing customer collection.[1]

Attach/read invoice payment records deliberately. For PaymentIntent attachment, the API explicitly credits the invoice when the intent succeeds; attaching an object is not a generic collection command.[5] Reporting or an `invoice.paid` event also does not by itself prove a pending subscription update applied.[1]

### Q3: How should a partial refund be handled without a second payout?

The real processor first performs the authorized refund. Then report its factual refund reference, amount/currency and timestamps against the correct original PaymentRecord; the guide requires a refund reference unique within that record. For partial refunds, specify the amount. Do not omit it and accidentally report a full refund.[1][6]

Keep the credit-note association separate from the refund itself. Stripe's changelog describes credit notes representing refunds already made through third-party processors.[4] PayPal similarly has manual external refund records distinct from PayPal-processed refunds.[3]

Restrict record-writing to the approved merchant/processor/invoice scope. The model may suggest a match or explain discrepancies, but must not choose a terminal outcome, alter factual time or invent external references to clear a balance. Reconcile uncertain processor results before another refund, and uncertain record writes before reporting again.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Agent reconciles SaaS invoice] --> B{Actual money route}
    B -->|Native processor collection| C[Read actual payment outcome]
    B -->|Contracted external processor| D[Verify external receipt and merchant scope]
    C --> E[Match amount currency invoice and references]
    D --> E
    E --> F{Intended operation}
    F -->|Record external receipt| G[Report and attach supported payment record]
    F -->|Refund due| H[Actual processor refund first]
    H --> I[Report refund and link accounting credit note]
    G --> J[Read invoice and applied product state separately]
    I --> J
```

```mermaid
flowchart LR
    U[Customer and commercial agreement] --> C[Control plane<br/>Merchant Processor Invoice Scope Finance authority]
    C --> P[Actual processor<br/>Collect or refund]
    P --> E[Provider-backed financial evidence]
    E --> A[Agent proposes reconciliation]
    A --> V[Deterministic matching and exceptions]
    V --> S[Stripe<br/>PaymentRecord Attempt Invoice Credit note]
    V --> Y[PayPal Invoicing<br/>Native versus external record]
    S --> L[Data plane<br/>Invoice payment application and accounting]
    Y --> L
    L --> R[Separate product and collections policy]
    R --> C
```

```mermaid
sequenceDiagram
    participant F as Finance control
    participant P as Actual processor
    participant A as Reconciliation agent
    participant C as Record adapter
    participant I as Invoice platform
    F->>P: Authorized money operation under existing agreement
    P-->>F: Actual provider result or unresolved state
    A->>F: Propose invoice/reference match
    F->>F: Validate merchant amount currency and outcome
    F->>C: Record only supported verified facts
    C->>I: Report original payment or refund
    C->>I: Attach invoice/credit-note association where supported
    C->>I: Read original record and accounting result
    C-->>F: Money outcome distinct from record-write outcome
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Stripe Billing + own processor | Contracted external payment flow plus Billing | Direct integration, country and checkout limits; no Stripe-side external refund/dispute execution | Invoice/attempt history and lifecycle orchestration; actual processor remains responsible | External processing plus applicable Billing/Invoicing volume, integration and recovery work |
| Stripe PaymentRecord/Invoice attachment | Unified evidence/accounting for native/external payments | Reporting facts differs from collection; consolidated retry history; detailed entries preview | Orchestration-enabled PaymentIntent auto-recording has its own qualifier | Record/state operations, matching, credit-note reconciliation and exception review |
| PayPal Invoicing native versus external records | Hosted invoice collections plus manual external receipt tracking | Marked external states must retain provenance; an API record is not a bank receipt | Merchant OAuth/partner context and actual invoice/payment records | Invoicing/payment contract, external rail and reconciliation operations |
| Controlled processor-to-ledger adapter | Multiple rails or accounting systems | Team owns merchant-scoped matching, stable references and uncertain-result handling | Finance policy and actual provider receipts, not an LLM funds ledger | Models, adapters, state/audit, human exceptions and operations |

No numeric `official_list_price` was verified. Off-Stripe processing does not imply free Billing; fees and financial principal must be costed separately.[1]

## 5. Measurement plan and visual study

Planned cases: initiated external payment; expected cancelled default intent; retry as a new attempt versus a duplicate record; wrong merchant/invoice match; partial external refund; successful reporting with missing processor proof; and paid invoice with unapplied pending update.

| Measure | Value | Evidence class |
|---|---|---|
| Correct allocation / duplicate collection or refund | `null` | `not_measured` |
| Reconciled cash, exception time, P95 | `null` | `not_measured` |
| Uniform per-record/per-invoice fee | Unverified | Not `official_list_price` |
| Cases and operating budgets | Architectural | `synthetic` |

`C_reconciliation = processor integration + Billing/Invoicing scope + model matching + durable references + finance exceptions`. Count actual funds, recorded outcome, invoice allocation and product state independently.

[Interactive H5](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/external-payment-record-reconciliation/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind merchant, processor, invoice/customer and actual payment references.
- [ ] Confirm business-country and processor-country eligibility separately.
- [ ] Preserve native versus reported-external payment provenance.
- [ ] Do not report guaranteed/refunded from free-text or redirect success alone.
- [ ] Reuse the original PaymentRecord for actual retry attempts as documented.
- [ ] Interpret the expected cancelled default intent correctly.
- [ ] Respect Checkout/hosted-page/recovery/dispute limits of the selected path.
- [ ] Refund at the actual external processor before reporting it.
- [ ] Specify partial refund amounts and original unique refund references.
- [ ] Keep credit notes and invoice application separate from money movement.
- [ ] Reconcile original uncertain operations before another charge/refund/report.
- [ ] Verify applied subscription/product state independently of invoice events.

### Official evidence

1. [Stripe own-third-party-processor Billing guide and country limits](https://docs.stripe.com/billing/subscriptions/third-party-payment-processing.md?process-payments-third-party=own-processor)
2. [Stripe Payment Records concepts and preview entries](https://docs.stripe.com/payments/payment-records)
3. [PayPal Invoicing native/external record concepts](https://developer.paypal.com/invoicing/core-concepts.md)
4. [Stripe 2025-10-29 invoice/credit-note record support](https://docs.stripe.com/changelog/clover/2025-10-29/invoicing-payment-records)
5. [Stripe Invoice attach_payment](https://docs.stripe.com/api/invoices/attach_payment)
6. [Stripe report_refund contract](https://docs.stripe.com/api/payment-record/report-refund/report)

AI-assisted synthesis. No model evaluation or financial API execution. This does not study customer-identity migration, payout conversion or saved-method display. Finance/payment and product owners must validate the chosen production path.
