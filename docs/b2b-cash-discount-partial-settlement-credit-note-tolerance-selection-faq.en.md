# B2B finance agents: early-payment discounts, residual balances and tolerance postings are not the same settlement

[中文](b2b-cash-discount-partial-settlement-credit-note-tolerance-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/cash-discount-settlement/index.en.html)

## ① Summary: an invoice can close with less cash without the difference being a payment

**Classify the settlement difference before applying it.** Dynamics 365 Finance distinguishes an ordinary partial payment leaving an open balance, an eligible early-payment cash discount, a configured small over/underpayment ledger posting, and a separately enabled customer **Full settlement** action. These can reduce an invoice balance without creating additional bank cash. Partial-payment and credit-note cash-discount calculation each have their own AR/AP parameter. [S1][S2]

**Synthetic case:** an office-supply distributor receives partial B2B customer payments and pays its own suppliers under early-payment terms. A finance agent explains what was actually paid, which discount applies to each installment and whether a residual remains. It must not turn every short payment into an agreed discount.

This is **cash-discount eligibility and settlement accounting**, not promotional coupons, generic cash application, supplier-credit document recognition or merchant payout reconciliation. No invoice, payment, settlement, parameter, write-off, credit note or bank transaction was operated.

Official primary bodies accessed **2026-12-23 BJT**. Their shown update metadata is **2026-09-01**, not a feature launch. Verify actual Finance deployment, company/customer/vendor terms, AR versus AP parameters, dates, currency, rounding/tax configuration, ledger accounts and role permissions. The described customer Full settlement needs a configuration key; do not assume the same capability or permissions on every screen. No GA, SLA, negotiated discount rate or vendor fee was invented.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: do not infer contractual discount from a net cash amount

### Q1: how do partial payments and multiple discount windows interact?

An ordinary partial customer payment leaves the invoice open. To calculate discounts on partial payments, the respective AR/AP **Calculate cash discounts for partial payments** option must be enabled. Read the actual invoice terms, eligible settlement date and applicable discount window rather than deducting the first advertised rate from every installment. [S1][S2]

S3's worked scenario takes one rate for the first eligible partial payment and a different rate for the later eligible remainder. Prior discounts and settlements affect the remaining basis. Do not apply a later rate to the original full invoice again, sum all offered window percentages or treat a header's nominal discount field as a new extra discount.

Both guides warn that leaving the full invoice in **Amount to settle** can display a different preliminary discount; posting recalculates the actual **Cash discount amount to take** for the partial settlement. The agent should propose the intended allocation and inspect posted settlement/vouchers afterwards, not promise that a screenshot's field is the final posting.

For vendor AP, the guide says a payment proposal can select invoices using the cash-discount date and create the net payment. A proposal date/eligibility check does not prove the bank paid or that the supplier accepted an unsupported late discount. Treasury must approve the actual timing, payment route and contract treatment.

### Q2: does a small residual or Full settlement mean the customer paid the original gross amount?

No. If a residual falls within configured over/underpayment limits, Finance can post the difference to the corresponding ledger account. It is not necessarily a cash discount. Conversely, a residual outside that policy remains an obligation or requires an authorized resolution; the model cannot increase tolerances to finish the invoice. [S1][S2]

The customer-payment guide separately describes **Full settlement**: for an agreed unpaid remainder, the enabled action closes the invoice and posts the difference as an additional cash discount. That is a debt-concession/accounting action, not a recovered payment or an automatic privilege for an agent. The guide's Full settlement paragraph refers to an AP parameter while the AR sections specify AR parameters; verify the actual AR configuration and screen instead of converting that inconsistent reference into a cross-module control rule. [S2]

Keep actual bank amount, invoice amount settled, discount taken, tolerance/write-off posting, credit-note application and remaining balance as distinct components. “Fully settled” is an accounting result, not a claim that gross cash arrived. No authorizing user should be asked to approve a generic “match payment” tool that silently includes debt concession.

### Q3: how do returns/credit notes avoid giving the original discount twice?

When an original invoice benefited from a cash discount, the documented credit-note calculation can reverse the corresponding discount so the credited/refunded value reflects the original net economics. This has a separate **Calculate cash discounts for credit notes** parameter in each module; enabling partial-payment discounts does not imply it is enabled. [S1][S2][S4]

Bind the credit to the actual original invoice, discount/settlement history, amount, currency and returned scope. A negative discount on the credit note is not a new outgoing bank payment or a promotion redemption. Read posted transactions and residuals on both documents. Credit-note settlement, future credit and actual customer/vendor cash refund still require their own evidence.

Use the ERP's actual computation for mixed tax, currency, rounding, credit notes and already-settled installments. Source tutorial percentages and amounts demonstrate behavior, not a current supplier price list, a universal accounting formula or this study's measured savings. Exceptions go to the finance owner without changing terms or writing to the database outside the application.

## ③ Three diagrams: settlement classification, architecture and authorization sequence

Text labels describe logical financial roles; no vendor icons are invented.

### Difference and eligibility decision tree

```mermaid
flowchart TD
    A["Partial B2B payment or credit"] --> B["Read original invoice, terms, dates and prior settlements"]
    B --> C{"Documented discount applies to this allocation?"}
    C -->|Yes with correct parameter| D["Native cash-discount calculation"]
    C -->|No| E["Ordinary payment and remaining balance"]
    D --> F["Inspect actual posted discount and residual"]
    E --> F
    F --> G{"Residual resolution?"}
    G -->|Within actual configured tolerance| H["Native over-underpayment ledger posting"]
    G -->|Explicit authorized customer concession| I["Supported Full settlement and discount posting"]
    G -->|Otherwise| J["Keep obligation open or finance review"]
    H --> K["Report cash, settlement and noncash components separately"]
    I --> K
    J --> K
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Finance control plane"]
        F["AR/AP and treasury owners"] --> P["Terms, dates, parameters and concession policy"]
        P --> A["Agent explanation and exact allocation proposal"]
    end
    subgraph DP["Settlement data plane"]
        I["Original invoices, credits and prior settlements"] --> V["Company, party, currency and scope validator"]
        A --> V
        B["Actual bank/payment evidence"] --> V
        V --> E["Native ERP settlement workflow"]
        E --> C["Actual cash allocation"]
        E --> D["Discount and tolerance accounts"]
        E --> R["Remaining invoice and credit balances"]
        C --> L["Reconciliation and customer/vendor explanation"]
        D --> L
        R --> L
    end
```

### Authorization and posted-result sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant F as Finance owner
    participant E as ERP
    participant L as Settlement evidence ledger
    A->>E: Read invoice terms, prior settlements and actual AR/AP parameters
    E-->>A: Eligible windows, document balances and policy
    A->>F: Proposed cash allocation, expected discount and residual handling
    F->>L: Authorize exact settlement and any separate concession
    L->>E: Supported native operation on original documents
    E->>E: Recalculate discount and apply configured residual rules
    E-->>L: Posted payment, discount/tolerance vouchers and remaining balance
    L->>L: Reconcile actual bank cash independently from debt reduction
    L-->>A: Actual cash, noncash settlement and open/closed state
    Note over A,F: Unknown or disputed residual is not an automatically granted discount
```

## ④ Comparison matrix: difference classification determines the action

| Path | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Ordinary partial settlement | Additional installments remain due | Actual payment and original open invoice | Residual remains; no invented discount | AR/AP application, not debt waiver | Cash application and collection/support |
| Partial cash discount | Contractually eligible early partial payment | Correct module parameter, date/window, allocation and posting | Rates do not stack; posting can recalculate displayed values | Payment terms, not marketing coupons | Actual discount economics, funding and processing |
| Small over/underpayment | Residual satisfies approved tolerance | Native limits and mapped ledger accounts | Difference not cash; no agent-expanded tolerance | Configured accounting treatment, not automatic supplier/customer consent | Actual variance and review |
| Customer Full settlement | Authorized agreement not to collect remainder | Enabled capability and explicit concession scope | Extra discount posting; not recovered gross cash | Separate AR action, not generic payment matching | Approved concession and audit |
| Discount-aware credit note | Return/credit on discounted original invoice | Separate credit-note parameter and original discount history | Avoid gross-value double benefit; credit not cash receipt | Native reversal/application, not automatic refund | Actual credit economics, tax review and reconciliation |

## ⑤ Cost and benefit: distinguish discount value from financing and operating costs

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/cash-discount-settlement/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned partial-payment/credit cases have not run.

- `Settled_invoice_portion = Applied_actual_cash + Native_discount + Other_authorized_noncash_settlement`, with signs and scope from the posted ledger, not a universal tax formula.
- `Remaining_obligation = Original_obligation - Verified_applied_settlements`, preserving reversals and currency separately.
- For buyer-side evaluation, `Net_early_payment_benefit = Actual_discount_retained - Incremental_funding_cost - Incremental_payment_and_operating_cost`. The seller's discount is an economic concession, not the same benefit.
- `C_total = Applicable_ERP_bank_terms + Terms_parameter_integration + Allocation_review + Settlement_reconciliation + Exception_and_concession_governance`.

**Official list prices:** no numeric ERP/bank/service price or current trade discount was verified. Official tutorial percentages are labeled behavior examples, not rates offered to this synthetic business. No quantities, effective financing rates, ROI or processing times were measured or supplied; unknown does not mean zero.

## ⑥ Launch checklist and official sources

- [ ] Resolve the correct company, AR/AP side, customer/vendor and original documents.
- [ ] Read actual trade terms, discount windows and applicable dates.
- [ ] Verify partial-payment and credit-note parameters independently.
- [ ] Preserve prior installments and discounts before calculating the remainder.
- [ ] Do not stack sequential discount-window percentages.
- [ ] Distinguish nominal discount fields from actual amount taken and posted.
- [ ] Review exact allocation and read native posted vouchers.
- [ ] Keep actual bank cash separate from invoice debt reduction.
- [ ] Classify tolerance postings independently from cash discounts.
- [ ] Require separate authority for Full settlement/debt concessions.
- [ ] Verify actual configuration where documentation cross-references are inconsistent.
- [ ] Never increase tolerance or change terms to complete an agent match.
- [ ] Reverse the original discount appropriately on applicable credit notes.
- [ ] Separate credit application from real cash refund.
- [ ] Handle tax/currency/rounding through the actual ERP contract.
- [ ] Label tutorial examples, unknown costs and unexecuted tests honestly.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Vendor partial payments](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-payable/vendor-payments-partial-amount): AP proposals, partial/credit discounts and small residuals.
- **S2** [Customer partial payments](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/customer-payments-partial-amount): ordinary balances, AR parameters, tolerance and separately enabled Full settlement.
- **S3** [Multiple discount periods](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/settle-partial-customer-payment-multiple-discount-periods): installment-specific windows, actual amount taken and posted remainder.
- **S4** [Discounts on credit notes](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/settle-partial-customer-payment-discounts-credit-notes): original discount economics and credit settlement behavior.

AI-assisted original architecture synthesis, not accounting advice. Finance/treasury own actual terms, postings, concessions and payment authorization.
