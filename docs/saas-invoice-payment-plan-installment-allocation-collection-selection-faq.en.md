# SaaS onboarding invoices: installment schedules, payment allocations and collected money are separate state

[中文](saas-invoice-payment-plan-installment-allocation-collection-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/invoice-plan-allocations/index.en.html)

## ① Summary: editing a paid installment can reopen it without collecting or refunding money

**Treat a payment plan as a mutable allocation schedule, not an immutable cash history.** Stripe's invoice payment-plan guide says updating installment amounts reallocates existing payments first-in/first-out; an installment previously paid can become open/past due when its amount increases. The update itself does not collect another payment or refund an existing one. Invoice Payments separately map actual payment objects to invoices. [S1][S3]

**Synthetic case:** a B2B SaaS sells a separately invoiced onboarding service, with a deposit and later installments. A commercial agent proposes revised payment dates/amounts after a scope-neutral timing agreement. It must not represent that schedule edit as a new charge, refund or change to the original invoice total.

This is **invoice installment allocation and collection eligibility**, not subscription mixed intervals, cash-discount settlement or credit-grant restoration. No account enrollment, invoice, plan, payment, reminder/email or refund was operated.

Official primary bodies accessed **2026-12-23 BJT**. S1 describes **Public preview** behavior, requires account enablement through Stripe Support and uses **`2026-08-26.preview`** in API examples. This is not universal GA. Payment plans exclude subscription invoices and `charge_automatically`, and do not support Stripe Revenue Recognition or its NetSuite Connector. S2 separately labels partial payments for auto-charged subscription invoices **private preview**; do not combine these different availability statements.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: do not normalize invoice, installment and payment status

### Q1: how do a payment plan, arbitrary partial payment and default invoice payment differ?

A plan defines separate amounts/due dates for an eligible `send_invoice` invoice. It does **not** auto-charge a saved card: the customer returns to the payment page for later payments. This is not automatically a recurring subscription, BNPL financing or authorization for the agent to debit an installment. [S1]

General partial payments are a separate capability. S2 supports active subscription invoices using `send_invoice`, while auto-charged subscription support is a separately gated private preview. That does not make subscription invoices eligible for payment plans. The hosted invoice page also has its own partial-payment setting; the NetSuite Connector exclusion must be considered in either design.

Finalization creates a default InvoicePayment/PaymentIntent tied to the invoice's remaining amount; the default PaymentIntent's amount cannot simply be rewritten for a partial charge, and it cannot be edited/canceled directly as an ordinary custom intent. The partial-payment guide instead describes a separate matching-customer/currency PaymentIntent attached to the invoice. Attachment is not collection unless it has actually succeeded. Inspect the resulting InvoicePayment and invoice balances. [S2][S3]

### Q2: why is a schedule update not an installment payment history edit?

S1 distinguishes intended **schedule** from resolved **installments**, which contain stable IDs, actual due amounts/dates, amounts paid/forgiven and statuses. When updating, including an existing installment ID preserves it; omitting that ID removes it, while a new entry without an ID creates a new installment. Do not treat the update as a patch that implicitly retains omitted installments.

After finalization, the plan can be updated while the invoice is open, but that does not make invoice items/totals/dates freely editable. Fixed-amount installments must have the same currency and sum to final `amount_due`; percentage schedules must sum to 100%, and fixed/percentage amounts cannot be mixed in one schedule. Changing draft invoice items requires rechecking fixed totals.

Changes can affect previously paid installments, not only unpaid ones. Stripe reapplies existing payments to the revised installments; lowering an early amount can move its allocation to later installments, while increasing it can reopen it. Read the returned resolved `installments` after every authorized update, retaining the actual payment history separately. Do not issue a compensating charge/refund merely because a schedule-derived status changed.

Each installment has its own due date and overdue status. The invoice can remain `open` even when every installment is `past_due`; top-level invoice due date is not the installment schedule. Use the actual installment due date, balance and status for collection explanations, without promising that `invoice.status` will change for each missed installment.

### Q3: how do Invoice Payments and reminder configuration prevent false collection claims?

`InvoicePayment.amount_requested` is intended allocation, while `amount_paid` is actual allocation and stays **null until paid**. A PaymentIntent can be attached to more than one invoice; actual allocated amount can be less than requested if received funds do not cover all attachments. Do not assign the full payment amount to every invoice or convert an unresolved allocation to zero. [S3][S4]

Multiple open payments can overpay an invoice. S2 says excess creates an invoice-credit-balance transaction of type `invoice_overpaid` and an `invoice.overpaid` event; this is not automatically a bank refund or a payment-plan installment. Reconcile open/custom/default payment state, invoice allocations and existing credit before authorizing any recovery action. Do not attempt to cancel the default PaymentIntent through an unsupported direct operation.

Invoice reminder emails and `payment_plan.installment_will_be_due` have **separate** configuration. S1 says ordinary invoice reminder settings also affect installment reminders; turning them off affects both. During preview, advance-due event lead time needs account configuration; unset/zero means no such event is scheduled. Neither an email setting nor a missing event proves a customer paid, agreed to new dates or received a message. This research sent nothing.

## ③ Three diagrams: capability decision, allocation architecture and authorization sequence

Text labels describe logical roles; there are no invented vendor icons.

### Collection and schedule eligibility decision tree

```mermaid
flowchart TD
    A["SaaS onboarding payment request"] --> B{"Subscription invoice or automatic charge?"}
    B -->|Yes| C["Do not assume payment-plan eligibility; evaluate supported separate path"]
    B -->|No| D{"Account-enabled preview and send_invoice supported?"}
    D -->|No or unknown| H["Review or ordinary authorized invoice collection"]
    D -->|Yes| E["Validate schedule identity, totals, dates and authority"]
    E --> F{"Only rescheduling existing obligation?"}
    F -->|Yes| G["Update plan; read resolved installment reallocations"]
    F -->|Actual payment| I["Supported payment and actual InvoicePayment allocation"]
    G --> J["Reconcile invoice, installments and real money separately"]
    I --> J
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial control plane"]
        O["Authorized service and finance owners"] --> A["Agent schedule or collection proposal"]
        A --> P["Invoice eligibility, contract, version and action scope"]
    end
    subgraph DP["Invoice allocation data plane"]
        P --> S["Intended payment-plan schedule"]
        S --> R["Resolved installments and due states"]
        I["Original invoice and actual adjustments"] --> R
        M["PaymentIntent and actual funds lifecycle"] --> V["InvoicePayment allocation ledger"]
        V --> I
        V --> R
        R --> E["Due/overdue explanation and configured reminders"]
        I --> L["Reconciliation and finance reporting"]
        V --> L
        E --> L
    end
```

### Authorization, schedule update and allocation sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant F as Finance owner
    participant L as Obligation ledger
    participant S as Invoicing adapter
    A->>S: Read invoice, current schedule, installment IDs and payment allocations
    S-->>L: Actual remaining amount, due states and payment history
    A->>F: Proposed full schedule and scope-neutral timing change
    F->>L: Authorize exact IDs, amounts and due dates
    L->>S: Supported preview plan update while invoice open
    S->>S: Reapply existing payments to revised installments
    S-->>L: Resolved installments and changed status
    L->>L: Preserve actual payments separately from allocation changes
    opt Separately authorized real payment occurs later
        S-->>L: InvoicePayment paid and actual allocated amount
        L->>S: Read current invoice and installment balances
    end
    L-->>A: Explain schedule, allocation, overdue and cash truthfully
```

## ④ Comparison matrix: select an actual collection capability, not a generic installments label

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Invoice payment plan | Enabled-account one-off service invoice with staged dates | Public-preview version, `send_invoice`, full schedule/IDs and resolved installments | No subscription invoices or automatic charging; support/connector exclusions | Allocation and reminders, not financing or debit mandate | Preview integration, review and collection support |
| Ordinary partial invoice payment | Accept smaller payments on eligible invoice | Separate eligible intent/attachment, actual allocation and remaining balance | Attachment/requested amount not paid; collection-method restrictions | Payment execution, not a full contractual installment schedule | Payment terms, processing and reconciliation |
| Default InvoicePayment | Platform-synchronized invoice collection | Default identity and invoice remaining amount | Direct amount editing/cancel not supported as custom intent | Invoice-managed path, not arbitrary installment charge | Native collection and exception handling |
| Resolved installment ledger | Track actual due/past-due state | Returned due/paid/forgiven amounts and stable IDs | Previously paid can reopen after schedule change; omission removes IDs | Current allocation, not immutable cash ledger | Due tracking and customer explanation |
| Reminder/advance-due events | Supported collection communication workflow | Separate email settings and preview event lead-time configuration | Enabling email not event setup; missing event not paid | Notifications, not consent or funds evidence | Config governance, delivery review and support |

## ⑤ Cost and benefit: installment reallocation is not new revenue or money movement

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/invoice-plan-allocations/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned rescheduling and overpayment cases have not run.

- `Schedule_total = Final_invoice_amount_due` for fixed schedules; percentage schedules total 100%. Use native resolved amounts and actual currency rounding.
- `Applied_cash_to_invoice = Sum_of_actual_paid_InvoicePayment_allocations`, scoped and deduplicated; do not substitute requested values, nulls or every linked intent's full amount.
- `Schedule_update_cash_flow = No_new_collection_or_refund_from_the_update_itself`; actual later payments/refunds have their own evidence.
- `C_total = Applicable_Invoicing_and_payment_terms + Preview_integration + Schedule_review + Allocation_reconciliation + Reminder_configuration + Exceptions`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no recovery lift, default reduction, model latency or ROI was measured.

**Official list prices:** no numeric plan/Invoicing/payment/connector fee schedule was verified. Tutorial invoice amounts and installment examples are not vendor prices or a customer offer. Synthetic volume, amount and operating time are unspecified; missing costs are not zero.

## ⑥ Launch checklist and official sources

- [ ] Verify actual account enablement and public-preview API/SDK.
- [ ] Separate plan access from private-preview auto-charge subscription partial payments.
- [ ] Confirm one-off `send_invoice` eligibility and connector/reporting limitations.
- [ ] Do not promise saved-card automatic installment collection.
- [ ] Distinguish original invoice due date from installment due dates.
- [ ] Validate fixed totals/currency or percentage totals without mixing types.
- [ ] Preserve every intended existing installment ID in full schedule updates.
- [ ] Re-read resolved installments after editing already paid amounts.
- [ ] Keep actual payment history separate from mutable allocations/statuses.
- [ ] Use actual InvoicePayment allocations, preserving null until paid.
- [ ] Respect default PaymentIntent edit/cancel restrictions.
- [ ] Reconcile concurrent open payments and invoice overpayment credits.
- [ ] Do not treat excess credit as automatic bank refund.
- [ ] Configure invoice reminder emails and advance-due events independently.
- [ ] Report invoice-open versus installment-past-due accurately.
- [ ] Require separate authority for payment, refund and customer communication; none executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Stripe payment-plan API guide](https://docs.stripe.com/invoicing/payment-plans.md?testing-method=with-code): account enablement/preview, exclusions, full schedule identity, reallocation, installments and reminder configuration.
- **S2** [Partial invoice payments](https://docs.stripe.com/invoicing/partial-payments): custom/default payment paths, collection-method availability, overpayment and connector limits.
- **S3** [Invoice Payment object](https://docs.stripe.com/api/invoice-payment/object): actual/requested allocation, null before paid and default-payment constraints.
- **S4** [Invoice Payments API](https://docs.stripe.com/api/invoice-payment): payment-to-invoice mapping and actual allocation events.

AI-assisted original architecture synthesis. Finance, commercial and privacy owners approve actual collection, plan changes and customer communications.
