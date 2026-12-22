# SaaS service credits: invoice adjustments, replacement grants and cash refunds are different obligations

[中文](saas-invoice-balance-credit-grant-restoration-refund-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/credit-ledger-destinations/index.en.html)

## ① Summary: a credit note does not replenish the original usage grant

**Select the intended destination before authorizing a service credit.** Stripe distinguishes customer invoice balance, billing credit grants and customer cash balance. A credit note adjusts a finalized invoice; `credit_amount` creates invoice balance credit, not a usage grant. A refund returns collected payment, subject to its actual status. A credit note does not restore applied grants, whereas voiding an eligible invoice reinstates them, with expiry still applying. [S1–S4]

**Synthetic case:** a B2B SaaS support agent proposes compensation for an incorrectly billed service period funded partly by metered-usage credits and partly by card payment. Finance decides whether to reduce debt, return money, provide future invoice credit or replace usage credits. Neither a generic “credit customer” tool nor one balance number is adequate.

This is **seller-side destination and restoration accounting**, not the earlier supplier AP credit-note application, usage ingestion or retail store-credit topics. No customer, credit, invoice, grant, payment or email was created or changed.

Primary bodies accessed **2026-12-23 BJT**. Verify actual Stripe account, invoice/payment model, pinned API/SDK, currency, tax treatment and commercial contract. Applying invoice balance to a selected open invoice is explicitly **Public preview**, documented with `2026-11-18.preview` on both write and retrieval; no account enrollment is required by that page. This API version is not evidence of its launch date, universal GA or applicability to other APIs. No new release or SLA is established here.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics are explicit `null`. This is architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: bind the commercial outcome to its own ledger

### Q1: why are invoice balance, billing credits and cash balance not interchangeable?

Invoice balance is an immutable adjustment ledger for matching-currency invoices. By default it applies to the next finalized invoice, after taxes and billing credits. Negative adjustments grant credit; positive adjustments debit the ledger. It is not a bank-funded cash account. Invoice balance does not apply to Checkout Sessions' invoices created with `invoice_creation` enabled. [S1]

Billing credit grants apply to eligible subscription items using metered prices reported through Meters, subject to currency, effective/expiry dates, available funds and configured price applicability. They apply after discounts and before taxes and invoice balance. Licensed seat lines, one-off invoice items and legacy Usage Records are not made eligible by calling them “credits.” Billing credits are not gift cards, stored-value wallets or payment for another business. [S4]

Customer cash balance tracks received bank-transfer funds; the `customer_balance` payment method uses that balance, not invoice adjustments or grants. The business's Stripe balance funding refunds is another separate balance. Preserve customer/account/mode/currency and original objects instead of aggregating these amounts into a spendable-wallet total.

### Q2: how should a partly grant-funded invoice be corrected without double compensation?

Preview a line-based credit note against the actual invoice. Inspect `pretax_credit_amounts`, monetary `total`, original tax/discount treatment and previous refunds/credits. The grant-attributed share can reduce the credit-note monetary total; do not refund the gross line reduction and then replace the same grant share again. [S1–S3]

Credit notes first reduce remaining debt without recording a payment. Allocation beyond the remaining debt is `post_payment_amount`: the refund, invoice balance credit and out-of-band portions must sum to that amount. Link an existing refund instead of issuing another one for an already-returned payment. `out_of_band_amount` records an external adjustment; it does not execute or prove an external bank transfer. [S2]

If policy promises restoration of the usage-funded share, create a **separate replacement grant**, with explicit category, prices, effective date and expiry. The original grant stays consumed. A credit note or refund alone does not replenish it. Conversely, voiding an eligible unpaid/open invoice restores the original grant application; if already expired, reinstated credits expire immediately. Do not both rely on reinstatement and create an unintended second grant. A paid invoice is not the unpaid-void path. [S1][S4]

An open invoice reduced to zero by credit can become `paid` without a new payment. Report invoice settlement, actual refund completion and available grant balance separately. Dashboard credit-note guidance describes open/paid invoices, while the programmatic guide also names uncollectible invoices; validate the specific endpoint/version/status rather than assuming interface parity. Pending invoice payments can prevent credit operations. [S2][S3]

### Q3: can existing invoice credit target a selected open invoice and later be unapplied?

The documented Public preview permits `type=applied_to_invoice` for an eligible open invoice with no pending payment, matching customer/account/mode/currency and enough available invoice credit. Both the application and invoice retrieval must use the documented preview version and supported SDK. The positive integer request amount **consumes** existing credit; omitting the type creates an ordinary adjustment instead. Preview retrieval exposes negative applied-balance values. Do not transpose the sign from one contract to the other. [S1]

Create one durable operation identity per intended application. A timeout retries the **same request and key**; a genuinely new authorized application gets a new identity, even for the same invoice and amount. Re-read balances before constructing a changed request. The page documents no standalone unapply API: an opposite adjustment does not undo an application. An eligible invoice void can restore applied credit, but it cancels that invoice and is not a harmless rollback button.

Reconcile invoice balances, grants, credit notes and refunds using their linked histories. A transaction restoring a grant is not proof of available credit after expiry. No newly introduced webhook type is promised for manual application; do not depend on one.

## ③ Three diagrams: destination choice, ledger architecture and authorization sequence

The diagrams use labelled logical roles, not invented vendor icons.

### Destination and correction decision tree

```mermaid
flowchart TD
    A["Authorized SaaS compensation proposal"] --> B{"Intended customer outcome?"}
    B -->|Correct finalized invoice| C["Preview original lines and grant attribution"]
    B -->|Future eligible usage| D["Explicit new or replacement grant"]
    B -->|Use received bank funds| E["Cash-balance payment or refund route"]
    C --> F{"Debt or post-payment monetary share?"}
    F -->|Debt| G["Credit note reduces remaining amount"]
    F -->|Post-payment| H["Choose refund, invoice balance or external record"]
    C --> I{"Restore consumed usage credits too?"}
    I -->|Yes| D
    I -->|No| J["Do not invent grant restoration"]
    H --> K["Verify actual destination and avoid duplicate benefit"]
    D --> K
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        A["Support agent proposal"] --> F["Finance approval: outcome, amount, scope"]
        F --> V["Account, currency, invoice and prior-action validator"]
    end
    subgraph DP["Billing data plane"]
        V --> P["Credit-note preview and allocation"]
        P --> C["Invoice and credit-note history"]
        P --> I["Invoice balance ledger"]
        P --> R["Refund lifecycle"]
        V --> G["Authorized replacement grant ledger"]
        B["Customer bank-transfer cash balance"] --> X["Separate cash reconciliation"]
        C --> L["Compensation obligation ledger"]
        I --> L
        R --> L
        G --> L
        X --> L
        L --> E["ERP and customer explanation"]
    end
```

### Authorization, credit note and restoration sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant H as Finance reviewer
    participant L as Compensation ledger
    participant S as Billing adapter
    A->>H: Proposed outcome and original invoice evidence
    H->>L: Authorize destination and grant-restoration policy
    L->>S: Preview original-line credit with current state
    S-->>L: Monetary total, grant attribution and eligibility
    L->>L: Validate prior refunds, grants and exact allocations
    L->>S: Authorized credit note with chosen monetary destination
    S-->>L: Credit-note and related transaction identities
    opt Separately authorized replacement usage credits
        L->>S: Create replacement grant with explicit scope and expiry
        S-->>L: New grant identity and actual availability
    end
    L->>S: Read refund, invoice balance and grant histories separately
    S-->>L: Actual completion, pending or exception evidence
    L-->>A: Explain each obligation without treating paid as new cash
```

## ④ Comparison matrix: destination, eligibility and reversal are selection criteria

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Credit note | Correct finalized invoice without replacing it | Original-line preview, prior credits/refunds, debt/post-payment split | Reducing debt is not cash; grant attribution changes monetary total | Invoice documentation, not general stored credit | Tax/accounting review and credit operations |
| Invoice balance adjustment | Offset future matching-currency invoices | Immutable customer balance transactions | Default next-finalized timing; opposite adjustment does not unapply used credit | Not cash or grant; Checkout invoice-creation exclusion | Liability tracking and reconciliation |
| Selected-open-invoice application | Consume existing invoice credit on eligible target | Public-preview version on write/read, amount/sign and operation identity | No pending payment; sufficient balance; no standalone unapply API | Preview contract, not universal GA/Dashboard behavior | Preview integration, support and recovery |
| Replacement billing grant | Restore explicitly promised eligible future usage | Separate grant, applicability, currency, dates and available balance | Credit note does not restore it; expired reinstatements not spendable | Meter-based subscription items, not third-party wallet/seat credit | Actual grant obligation, usage servicing and expiry operations |
| Refund / external adjustment record | Return collected money or document separately returned value | Actual payment/refund identity, status and external reconciliation | Pending not received; external record not a transfer; avoid duplicate credit | Payment-method and regional rules remain | Actual processing/FX/refund terms and exception work |

## ⑤ Cost and benefit: preserve the grant-funded and monetary portions separately

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/credit-ledger-destinations/index.en.html) has `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned cases have not run.

For a **synthetic, tax/discount-free conceptual case**, let `L` be the original eligible line value, `G` its applied grant share and `X` the authorized line reduction. A proportional illustration gives `G_restore_candidate = X × G / L` and `Monetary_candidate = X - G_restore_candidate`. These are **not production rating formulas**: use the actual preview, rounding, prior credits and tax/discount rules; unknown inputs remain unknown.

- `post_payment_amount = New_refund + Linked_existing_refunds + Invoice_balance_credit + Out_of_band_record`, as applicable to the actual credit note. A linked refund is not new money.
- `C_total = Applicable_platform_and_payment_costs + Integration + Finance_tax_review + Reconciliation + Exceptions + Actual_incremental_service_cost_of_grants`.
- Track returned cash, invoice credit liability and replacement grant obligations separately; adding their nominal amounts to platform fees can double-count economics.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no recovery rate, model accuracy, latency or ROI was measured.

**Official list prices:** no numeric price schedule was verified for this correction workflow. Obtain account/region/method-specific Invoicing/Billing/payment/refund terms separately. Synthetic amounts are not vendor prices, and missing fees are not zero.

## ⑥ Launch checklist and official sources

- [ ] Choose debt reduction, future invoice credit, replacement usage credit or cash return explicitly.
- [ ] Separate invoice, grant, cash and business Stripe balances.
- [ ] Bind customer/account/mode/currency and original invoice/payment identities.
- [ ] Preview original lines and inspect grant-attributed amounts before allocating money.
- [ ] Include prior credit notes and direct refunds without duplicating compensation.
- [ ] Require post-payment allocations to equal the actual post-payment amount.
- [ ] Treat out-of-band amounts as records requiring independent funds evidence.
- [ ] Authorize replacement grant scope, category, dates and expiry separately.
- [ ] Distinguish original-grant reinstatement by invoice void from replacement creation.
- [ ] Verify available as well as ledger balance after expiry and concurrent finalization.
- [ ] Pin preview write/read and SDK only when selected-open-invoice application is required.
- [ ] Preserve sign semantics and durable identities for retries versus new applications.
- [ ] Do not use opposite adjustments or invoice voids as harmless unapply substitutes.
- [ ] Report paid-with-credit and pending refunds without claiming new customer cash.
- [ ] Validate actual interface/status/tax eligibility and obtain accountable finance review.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Stripe customer invoice balance](https://docs.stripe.com/billing/customer/balance): separate balances, preview application, reversal limits and grant/credit-note lifecycle examples.
- **S2** [Create a credit note API](https://docs.stripe.com/api/credit_notes/create): pre/post-payment allocation, linked refunds and request contracts.
- **S3** [Issue credit notes](https://docs.stripe.com/invoicing/dashboard/credit-notes) and [programmatic credit notes](https://docs.stripe.com/invoicing/integration/programmatic-credit-notes): line-based correction, pending payments, monetary and grant boundaries.
- **S4** [Stripe billing credits](https://docs.stripe.com/billing/subscriptions/usage-based/billing-credits): eligibility, finalization, expiry, prohibited uses and invoice-void versus credit-note restoration.

AI-assisted original synthesis. No financial operation or customer communication was performed. Finance, tax and contractual interpretations require accountable review.
