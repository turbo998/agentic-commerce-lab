# B2B receivables agents: invoice settlement, cash receipts and adjustments

**Language**: English | [中文](b2b-invoice-collections-cash-reconciliation-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round18  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/receivables/index.en.html)  
**Evidence**: Official states/controls + `synthetic` entries; cash, DSO, match rate/cost `not_measured`.

## ① 📌 Conclusions

**Settled receivables do not prove new cash receipt.** Agents explain/propose; a paid badge is not bank evidence or permission to forgive debt.

- Stripe out-of-band/credit entries can produce paid without a charge; read funds/allocation/invoice separately.[S1][S2]
- PayPal distinguishes PAID from externally MARKED_AS_PAID; recording is not capture.[S3]
- Dynamics partial payments/discounts/differences/full settlement depend on configuration/approval.[S4]
- Odoo19.0 registration is not money movement; outstanding accounts/reconciliation affect entries/Due.[S5]

**Capability watch**: Current Stripe separates cash, invoice credit and billing credits with partial-match restrictions. Do not substitute Odoo17/18 tutorials for19.0.[S2][S5] No measured collection results.

## ② 🎯 Q&A

### Q1: Why can paid invoices lack matching bank receipts?

Stripe paid can arise from out-of-band marking, credits, trial/free/minimum-charge and credit-note clearing. Invoice paid and successful related PaymentIntent differ.[S1] External markings require evidence, not another customer charge.

Separate **debt**, **actual funds**, and **allocations/adjustments**. Legitimate credit may satisfy fulfillment policy without new cash.

PayPal definitions here use official indexed pages; direct fetch returned a skeleton. Validate deployed API/version before use.[S3]

### Q2: Should the model close small underpayments automatically?

No autonomous threshold expansion. Dynamics discounts/differences/full settlement depend on parameters and business agreement; closed amount can contain noncash entries.[S4]

Stripe considers same-currency cash balances/references/multiple receivables. Partial invoice matching requires settings/memo; Connect differs.[S2] Do not automatically move funds between customers.

### Q3: How do registration, bank reconciliation and surplus close?

Odoo19.0: without outstanding accounts, registration creates no entry and leaves Due unchanged; bank reconciliation completes Paid.[S5] An18.2 configuration shortcut is not a19.0 universal guarantee or proof of removal.[S6]

Stripe aged balances face a75-day return attempt; the90-day action moves funds to merchant Stripe balance, not another return. New funds have separate timelines.[S2] Propose allocation/refund/review, then verify and authorize.

## ③ 🧭 Architecture

Select by collection channel and ledger.

```mermaid
flowchart TD
    A["B2B receivables"] --> B{"Authority"}
    B -->|Stripe| C["Invoice/cash/payment/allocation"]
    B -->|PayPal/external| D["Hosted payment vs external record"]
    B -->|ERP| E["Dynamics/Odoo/bank/approval"]
    C --> F["Debt, cash and adjustment"]
    D --> F
    E --> F
    F --> G["Matching/collection proposal; approved differences"]
```

Controls do not follow badge conversion.

```mermaid
flowchart LR
    B["Bank/PSP events"] --> I["Identity/currency/funds readback"]
    R["ERP/invoice"] --> M["Receivable matching"]
    I --> M
    M --> P["Partial/surplus/exception proposal"]
    P --> H["Finance access/approval"]
    H --> A["Idempotent allocation/adjustment"]
    A --> L["Funds/debt/adjustment ledger"]
    L --> C["Collection/customer explanation"]
```

Duplicate events are not duplicate cash.

```mermaid
sequenceDiagram
    participant Event
    participant Match
    participant Finance
    participant ERP
    Event->>Match: Original ID/customer/currency/amount
    Match->>Match: Deduplicate/read actual funds
    Match->>ERP: Invoice/allocation/approved adjustments
    ERP-->>Match: Remaining debt/version
    alt Difference/ownership unknown
        Match->>Finance: Evidence/proposal, not forgiveness
        Finance-->>Match: Authorized decision
    end
    Match->>ERP: Conditional idempotent allocation
    ERP-->>Match: Read debt/actual entries
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Stripe/cash | Stripe bills/transfers | Events/funds/credits/allocation | Paid not cash proof; partial limits | Invoice/payments/refunds by region; unmeasured |
| PayPal/external | Hosted plus offline | Evidence/mapping/deduplication | MARKED statuses not capture/refund | Actual and external channels separate |
| Copilot/Dynamics | Enterprise finance | Connectors/access/parameters/review | Discounts/differences/write-offs approved | Platform/ERP/integration/review/loss |
| Odoo19/bank | Mid-market ERP | Journal/outstanding/provider | Registration/entries/Due/reconciliation differ | Version/hosting/payment/operations |
| Custom matching | Multi-channel/ERP | Highest; durable allocations/control | Orchestration not adjustment authority | Models/tools/events/storage/review |

No ranking from unlike paid definitions; all actual total costs remain unmeasured.

## ⑤ 🧪 Cash/settlement illustration

**Synthetic same-currency**: receivable1000 = allocated cash900 + approved discount20 + approved adjustment/write-off80. Settled1000 is new cash900; legal/accounting effects follow policy.

```text
Debt = receivable - allocated funds - valid credits - approved adjustments
Track surplus separately; do not clamp it away
Cash uses real funds events, not replays or allocations
Show provider receipt/available balance/bank payout distinctly
```

[Cards](../reports/2026-12-20-commerce-selection/receivables/index.en.html) contain no real accounts/write-offs. TCO includes services/payments/review/mismatches/approved losses; settlement increases do not prove cash/DSO gains.

## ⑥ 🛠️ Checklist

- [ ] Distinct debt/funds/allocation authorities.
- [ ] Evidence for external marking; no second charge.
- [ ] Cash/invoice-credit/billing credits separated.
- [ ] Original-event deduplication/customer/currency.
- [ ] Test partial/Connect/journal conditions.
- [ ] Approve discounts/differences/settlement/write-offs.
- [ ] Do not silently zero unallocated/surplus funds.
- [ ] Bank/provider/payout are not one receipt.
- [ ] Valid credit can settle, not create cash.
- [ ] Version/index evidence is not API execution.
- [ ] Escalate aged funds/refund failures/reallocation.
- [ ] Preserve failures/disputes and cash denominators.

**Official sources, retrieved December21,2026 BJT**

- [S1 Lifecycle](https://docs.stripe.com/invoicing/overview?locale=en-GB) and [pay](https://docs.stripe.com/api/invoices/pay?locale=en-GB), current page version2026-12-16.endive.
- [S2 Reconciliation](https://docs.stripe.com/payments/customer-balance/reconciliation?locale=en-GB).
- [S3 PayPal concepts](https://developer.paypal.com/invoicing/core-concepts/) and [reference](https://developer.paypal.com/invoicing/reference/), official indexed definitions; direct body insufficient.
- [S4 Dynamics](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/customer-payments-partial-amount), current body updated September1.
- [S5 Odoo19](https://www.odoo.com/documentation/19.0/applications/finance/accounting/payments.html).
- [S6 Odoo18.2](https://www.odoo.com/documentation/saas-18.2/applications/finance/accounting/payments.html), old/configuration-specific.

AI-assisted architecture, not accounting/legal advice; no customer funds/accounts accessed.
