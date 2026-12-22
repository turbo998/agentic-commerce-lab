# Merchant treasury agents: payout batch attribution, report windows and bank receipt are different evidence

[中文](merchant-payout-batch-report-window-bank-reconciliation-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/payout-batch-reconciliation/index.en.html)

## ① Summary: a payout's report period follows its Stripe balance effect, not its bank arrival

**Select the reconciliation model from the actual payout route.** Stripe supports transaction listing for **standard automatic payouts** when reconciliation is completed. Manual and instant payouts do not have the same provider-defined constituent-transaction attribution. A payout can combine charges, refunds, disputes, fees and other movements; its amount is not one customer's payment or a revenue total. [S1][S2][S4]

**Synthetic case:** a retail/online SaaS finance assistant explains why a merchant's month-end bank deposit differs from checkout receipts. It prepares read-only evidence across the processor balance, automatic payout batches and bank statement; treasury retains authority over funds movements and accounting.

This is **merchant processor-to-bank settlement reconciliation**, not supplier bill funding, corporate expense-card clearing or marketplace seller reserve policy. No real account, transaction, report, bank statement, payout or journal was accessed or operated.

Official primary bodies accessed **2026-12-23 BJT**. Verify account/legal entity, settlement currency/balance type, payout method/schedule, API/report version, role permissions and bank integration. The cited report lists `payout_reconciliation.itemized.7`; availability and columns are report-version scoped, not a new GA announcement. No platform launch, numeric fee, settlement SLA or measured reconciliation result was established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: choose the correct transaction population and financial clock

### Q1: why can't every payout be itemized by filtering sales for its arrival day?

A payout moves available Stripe balance to a bank account/card and can cover many underlying activities. Retrieving the Payout object does not return all those transactions. For eligible automatic payouts, use completed reconciliation and paginate Balance Transactions filtered by payout ID; expanding each `source` can link charges/refunds to application records. The API does not allow combining `payout` and `source` filters in the same list request: inspect the listed sources to check membership. [S1][S4]

Use the correct account context. A connected account's payout must be queried in that connected account, with appropriate read permissions; the platform's payout/report is not automatically the connected account's settlement. Missing permission for an expanded source is an access error, not proof the transaction or fee did not exist.

For manual/instant payouts, Stripe says the caller chooses timing/amount and is responsible for reconciliation against transaction history. The Balance report can reconcile the processor account like a bank statement, but it does not supply payment-to-payout membership. An internal allocation method may be useful if finance authorizes it; label it as such, not as Stripe's native batch. [S1–S3]

### Q2: which timestamp determines the payout reconciliation report's month?

S2 explicitly groups by the **payout's own balance transaction `available_on`**, the timestamp when that payout affects the Stripe balance. It is not the constituent row's `available_on`, payout creation time, customer charge time, expected `arrival_date` or bank-posted receipt date.

For Reporting API eligibility, the page specifies `interval_start <= payout_balance_transaction.available_on < interval_end`, subject to other conditions. A start-inclusive/end-exclusive window avoids duplicating the boundary event across consecutive periods. In supported report versions, `timezone` formats displayed timestamps; it does not reinterpret supplied API epoch boundaries. Convert a BJT/month-end business window into correct timestamps before submission rather than changing the display zone and assuming selection changed. [S2]

Match by `automatic_payout_id`, not date/amount similarity alone. The Balance report describes a different population and has column descriptions that should not be used to overwrite S2's payout-report-specific inclusion rule. Preserve report type/version and source field semantics, not just a generic column name.

Reporting readiness is another clock. A payout can arrive before its report data is available. `reporting.report_type.updated` signals data availability; payout reconciliation has its own status/event. Neither is a bank's receipt certificate or a reason to create a replacement payout because a report is temporarily empty.

### Q3: how do completed reconciliation, paid status and a bank credit differ?

`reconciliation_status=completed` means eligible constituent Balance Transactions can be listed. `not_applicable` means this listing is unsupported for the route, not that no money moved. The Payout object's `status` separately tracks pending/in-transit/paid/failed/canceled; the reference warns some payouts can first appear paid and later fail. `arrival_date` is expected, not a receipt acknowledgment. [S4]

Reconcile bank evidence using the actual account/destination, currency, amount, reference and later failure/reversal information. `failure_balance_transaction` identifies the processor-balance return when a payout fails/cancels. Do not book a failed deposit as customer nonpayment, reverse all sales or launch another payout just to make the bank total match. Resolve the specific settlement exception with treasury.

Balance Transactions use integer **minor units** and `net = amount - fee`; itemized reporting columns use **major units**. Normalize deterministically by currency and source schema, not a universal divide-by-100 or an LLM-generated rate. Keep source/settlement currencies separate. Reporting categories assist accounting classification, but processor gross/net movements are not by themselves revenue recognition policy. [S2][S3][S5]

## ③ Three diagrams: payout-route decision, architecture and authorization sequence

Text labels are logical roles, not invented vendor icons.

### Reconciliation route decision tree

```mermaid
flowchart TD
    A["Merchant settlement question"] --> B["Resolve account, payout ID, method and schedule"]
    B --> C{"Standard automatic and reconciliation supported?"}
    C -->|Yes| D{"Reconciliation completed and report data ready?"}
    D -->|No| E["Explicit pending; do not infer missing funds"]
    D -->|Yes| F["Paginated native batch and versioned report"]
    C -->|No| G["Balance history and finance-labelled allocation"]
    F --> H["Normalize units and source links"]
    G --> H
    H --> I["Match independent bank receipt or failure/reversal"]
    I --> J["Explain sales, processor activity, payout and bank separately"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Finance control plane"]
        T["Treasury and accounting owner"] --> P["Scope, period, allocation and posting policy"]
        P --> A["Agent read-only investigation"]
    end
    subgraph DP["Settlement evidence data plane"]
        A --> S["Account-scoped payout and balance adapters"]
        S --> B["Native automatic batch or full balance history"]
        S --> R["Versioned reports with explicit interval boundaries"]
        B --> L["Currency/unit-normalized settlement ledger"]
        R --> L
        O["Order/payment/refund identities"] --> L
        K["Independent bank statement and references"] --> M["Bank-to-payout match"]
        L --> M
        F["Later payout failure and reversal evidence"] --> M
        M --> E["Reviewed ERP entries and exception explanation"]
    end
```

### Authorization and read-only reconciliation sequence

```mermaid
sequenceDiagram
    participant F as Finance owner
    participant A as Agent
    participant S as Processor adapter
    participant L as Settlement ledger
    participant B as Bank evidence adapter
    F->>A: Authorize read-only account, period and report scope
    A->>S: Read actual payout route and reconciliation status
    S-->>L: Payout identity, balance transaction and state
    alt Eligible native automatic batch
        L->>S: Paginate payout-linked transactions and eligible report window
        S-->>L: Constituent rows or explicit data-not-ready
    else Manual or instant route
        L->>S: Read balance activity without inventing native membership
        S-->>L: Actual processor ledger
    end
    L->>B: Read authorized matching bank evidence
    B-->>L: Actual deposit, mismatch, pending or reversal evidence
    L-->>F: Reconciled settlement or scoped exception
    Note over A,F: Investigation does not authorize a new payout or sales reversal
```

## ④ Comparison matrix: report population and evidence meaning drive selection

| Path / evidence | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Standard automatic native batch | Explain constituents of one eligible payout | Correct account, completed reconciliation, payout filter and pagination | Payout object alone insufficient; include non-sales activity | Native batch attribution, not bank arrival proof | Read APIs, source joins and exception handling |
| Payout reconciliation report | Finance settlement batches and ending unsettled activity | Versioned report, payout-balance-effect window, identifiers | Timezone formatting not selection; data may lag bank receipt | Automatic-route report, not manual/instant membership | Reports, exports and reviewed accounting |
| Balance report/history | Processor account roll-forward; manual/instant routes | All period activity/payouts in settlement currency | Does not establish which sales funded a specific payout | Processor ledger, not invented native FIFO batches | Full activity reconciliation and internal policy |
| Payout status/failure links | Monitor outgoing settlement and reversals | Status, expected arrival, failure balance transaction | Paid can later fail; reconciliation status is separate | Processor lifecycle, not customer-payment reversal | Treasury monitoring and investigation |
| Bank statement match | Verify actual merchant receipt | Destination, currency, reference, amount and posting evidence | Dates may differ; equal amount alone not a unique match | Bank-side funds evidence, not sales/revenue attribution | Bank feed/ERP, controls and unmatched-item review |

## ⑤ Cost and benefit: preserve units, signs and two ledgers

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/payout-batch-reconciliation/index.en.html) has `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No real settlement, report or bank test ran.

- `Stripe_ending_balance = Starting_balance + Net_nonpayout_activity + Signed_payout_and_reversal_movements`, scoped to the same account/balance/currency/window.
- `Net_API_transaction = amount - fee` in that currency's minor units. Convert report major units separately; do not subtract a fee again from an already-net row.
- Native batch totals must reconcile under the actual returned membership without counting the payout's transfer-out row twice. Bank deposits are a separate matched ledger, not another sale.
- `C_total = Applicable_platform_and_bank_terms + Report_API_and_storage + Unit_currency_normalization + Order_and_bank_matching + Finance_review + Exceptions`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no close-time reduction, reconciliation success, model latency or ROI was measured.

**Official list prices:** no numeric payout, instant, FX, reporting or bank fee schedule was verified for this workflow. Use actual route/account/country contracts separately. Synthetic volumes and costs remain unspecified; unknown fees and report-not-ready are not zero.

## ⑥ Launch checklist and official sources

- [ ] Resolve legal entity/account, mode, currency and actual payout route.
- [ ] Check standard automatic eligibility before promising native batch membership.
- [ ] Separate reconciliation status, report readiness and payout financial status.
- [ ] Paginate all eligible batch rows and preserve source object links.
- [ ] Keep payout and source filter restrictions in the adapter contract.
- [ ] Scope connected-account reads and expanded-source permissions correctly.
- [ ] Label manual/instant internal allocation as policy, not provider membership.
- [ ] Preserve report type/version and exact inclusion timestamp.
- [ ] Build start-inclusive/end-exclusive API windows in the intended business timezone.
- [ ] Do not mistake timezone formatting for selection-boundary conversion.
- [ ] Normalize API minor units versus report major units by currency.
- [ ] Keep fees, refunds, disputes, transfers and sales classifications distinct.
- [ ] Match actual bank receipt using identity/reference and financial context.
- [ ] Handle paid-to-failed transitions and processor return movements.
- [ ] Never create replacement payouts or reverse sales to repair a report mismatch.
- [ ] Separate operational balance reconciliation from revenue-recognition policy.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Stripe payout reconciliation](https://docs.stripe.com/payouts/reconciliation): native automatic batches, source/payout filter limit, pagination and account context.
- **S2** [Payout reconciliation report](https://docs.stripe.com/reports/payout-reconciliation): route eligibility, payout-balance-effect windows, timezone, readiness and major-unit columns.
- **S3** [Balance summary report](https://docs.stripe.com/reports/balance): period ledger population versus native batch membership and settlement currency.
- **S4** [Payout object](https://docs.stripe.com/api/payouts/object): automatic/method, reconciliation status, expected arrival and failure/return behavior.
- **S5** [Balance Transaction object](https://docs.stripe.com/api/balance_transactions/object): minor units, net/fees, balance types and source/reporting categories.

AI-assisted original architecture synthesis. Treasury/accounting owners approve actual postings, allocations, bank access and payout actions.
