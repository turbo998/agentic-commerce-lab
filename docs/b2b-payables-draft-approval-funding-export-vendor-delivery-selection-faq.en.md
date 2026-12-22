# B2B payables agents: draft approval, funding debit, ERP export and vendor delivery are separate states

[中文](b2b-payables-draft-approval-funding-export-vendor-delivery-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/payables-export-delivery/index.en.html)

## ① Summary: an ERP payment can be exported while the vendor still awaits funds

**Separate creation authority, payment lifecycle and accounting export.** Ramp's official ERP guide says eligible non-card payment export can become ready after the customer's funding debit while the bill remains `OPEN`; bill and payment can both be exported before vendor delivery. Its Bill Payments guide separately warns that `POST /bills` creates an **auto-approved** bill, unlike submitting a draft into review. Neither a generic “create bill” tool nor a “synced” status is a harmless draft operation or proof the vendor received money. [S1–S5]

**Synthetic case:** a retail company's AP assistant prepares ordinary supplier invoices, routes review and explains bank-funded payment status to finance. The architecture must not skip the company's approval policy or postpone legitimate clearing-account records until a later delivery label appears.

This study is **outbound supplier-payable creation and funding/export/delivery semantics**, not the earlier buyer-receipt/fulfillment or corporate-card clearing topics. It excludes card-program, digital-asset and cryptographic internals. No bill, vendor bank account, payment, ERP entry, message or email was operated.

Official primary bodies accessed **2026-12-23 BJT**, including Ramp's official plain-text guides after the HTML returned a shell. Bill Pay enablement, scopes, entity funding account, vendor eligibility, country and accounting-provider contract must be verified. The dedicated Payments API is labelled **Beta**; it is not required for this conceptual bill workflow. Documentation is not new GA or universal production approval. `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain explicit `null`, not a model benchmark.

## ② Q1 / Q2 / Q3: make the tool contract expose its commercial effect

### Q1: why is “create bill” not a safe synonym for “prepare a draft”?

The official guides say `POST /bills` skips draft and creates `approval_status=APPROVED`, separately from payment `status=OPEN`, with nested payment details. When policy requires review before payment, use draft creation/submission into the configured approval workflow instead. The Developer API has no bill-approval endpoint; authorized reviewers use Ramp or supported Ramp MCP permissions. Do not present an arbitrary model tool call as that reviewer decision. [S1][S2]

Before any authorized payable action, verify the legal entity, invoice identity, vendor, actual payment account, amount/currency, due date and applicable PO/receipt match. A shared PO-line ID establishes a relationship but not a successful three-way match; quantities, amounts, earlier bills and receipts still need validation.

Ramp separates the **Bill Pay Vendor** that can have payment accounts from the **Accounting Vendor** used for GL coding and the read-only card **Merchant**. Similar names or a shared accounting code are not authority to substitute a bank account. Resolve approved payee/account references within the correct entity/connection and retain the evidence; this is proposed business control, not a new account-verification product. [S3]

### Q2: which dates and statuses establish cash movement or vendor receipt?

Keep invoice due date, payment initiation date, requested/estimated arrival and actual lifecycle evidence separately. The guide says `payment_arrival_date` is a requested date, not guaranteed delivery; for non-card bills, `payment_date` schedules initiation, and missed cutoffs/unavailable dates can move it. Same-day eligibility requires account enablement and other conditions. A date field is not an SLA. [S2][S5]

For eligible **non-card Ramp-managed payments**, funding reconciliation means money has left the customer's funding account; `is_payment_sync_ready=true` can then appear before vendor delivery while bill `status=OPEN`. `bank_debit_trace_id` indicates debit instruction, not cleared debit. `PAYMENT_PROCESSING` spans more than one stage and is not a substitute for the documented readiness predicate. [S4]

The Help Center says ACH may be marked paid in the connected accounting provider when Ramp debits the funding account, and in Ramp when the vendor receives funds. The API guide further qualifies `status=PAID`: manual payments/vendor credits are also recorded as paid, so it is **not a universal bank-delivery proof**. Classify the actual payment route and evidence rather than normalizing the two systems' labels. This also prevents treating a credit memo as cash. [S4][S5]

### Q3: how should an ERP adapter discover and acknowledge payment exports?

For an **API-managed accounting connection**, export the bill first with `BILL_SYNC`, then its payment with `BILL_PAYMENT_SYNC`; post the corresponding ERP records before reporting success. Payment export is a separate accounting event, not another expense. Choose cash/clearing accounts and posting dates under actual finance policy; the readiness flag does not prescribe journal entries. Direct accounting integrations and Universal CSV have different capabilities; do not assume custom API marking works for both. [S1][S4]

Use the fields deliberately: `sync_status` is export history; `sync_ready=true` selects bill and/or payment export candidates; `is_payment_sync_ready` describes/selects payment export readiness. The guide says `sync_ready=false` or omission does **not** apply the opposite filter, while `is_payment_sync_ready=false` does select non-ready bills. Response `status` uses list-filter name `payment_status`. Adding `payment_status=PAID` narrows candidates and intentionally delays eligible `OPEN` funding-leg work; it does not strengthen readiness.

Candidate results are not a complete history or guarantee of successful sync. Partial-payment rules and provider requirements still matter. `BILL_AND_PAYMENT_SYNCED` can coexist with `OPEN`; retain vendor-delivery monitoring outside the export queue. If ERP posting succeeds but acknowledgment is lost, reconcile the external entry and retry the same supported acknowledgment identity, not the payment.

The bill-creation guide does not document an `idempotency_key` request field for `POST /bills`; do not invent one. Use application business uniqueness and query original vendor/invoice/bill evidence after an uncertain create. Accounting-sync acknowledgment does document its own idempotency key and ERP reference. These are different operation contracts. [S2][S4]

## ③ Three diagrams: authority/state decision, architecture and authorization/order sequence

Diagrams use text-labelled logical roles, not invented service icons.

### Payable action and evidence decision tree

```mermaid
flowchart TD
    A["Synthetic AP instruction"] --> B{"Prepare, pay, export or explain?"}
    B -->|Prepare for review| C["Draft and submit to configured approval"]
    B -->|Create approved payable| D["Require explicit matching authority and verified inputs"]
    B -->|Export accounting| E["Read bill and payment readiness separately"]
    B -->|Explain payment| F["Read funding and actual delivery evidence"]
    E --> G{"Bill already exported?"}
    G -->|No| H["Post bill once; acknowledge BILL_SYNC"]
    G -->|Yes| I["Post eligible payment once; acknowledge BILL_PAYMENT_SYNC"]
    H --> I
    I --> J["Continue delivery monitoring independently"]
    F --> K{"Only funding debit or export evidence?"}
    K -->|Yes| L["Do not claim vendor receipt"]
    K -->|No| M["Report actual route-qualified delivery state"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["AP reviewer and finance"] --> A["Agent draft and status proposal"]
        A --> P["Invoice, payee, amount and approval validator"]
    end
    subgraph DP["Payables data plane"]
        P --> D["Draft and approved-bill routes kept separate"]
        D --> R["Ramp Bill Pay lifecycle"]
        R --> F["Funding and vendor-delivery evidence"]
        R --> Q["Readiness discovery"]
        Q --> L["Bill/payment export ledger"]
        L --> O["ERP unique posting outbox"]
        O --> E["ERP payable and payment/clearing entries"]
        E --> K["Verified export acknowledgment"]
        K --> L
        F --> X["Delivery and exception reconciliation"]
        L --> X
    end
```

### Authorization, payable and accounting sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant H as Authorized AP reviewer
    participant R as Bill Pay adapter
    participant L as Export and obligation ledger
    participant E as ERP
    A->>R: Authorized draft preparation and submission
    R-->>H: Configured review workflow
    H->>R: Approve through supported authorized interface
    R-->>L: Bill identity and actual payment lifecycle
    R-->>L: Eligible funding-leg payment export candidate
    L->>E: Unique bill posting if not already exported
    E-->>L: Verified payable reference
    L->>R: BILL_SYNC acknowledgment
    L->>E: Unique eligible payment or clearing posting
    E-->>L: Verified payment reference
    L->>R: BILL_PAYMENT_SYNC acknowledgment
    Note over R,L: Export may complete while vendor delivery is still pending
    R-->>L: Actual later delivery or exception evidence
    L-->>A: Separate approval, funding, export and delivery status
```

## ④ Comparison matrix: select a workflow contract, not one paid boolean

| Route / state | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Draft creation/submission | Agent prepares invoices requiring review | Draft identity, attachments, match evidence and configured approval workflow | Preparation not approval; Developer API lacks approval endpoint | Reviewer decision remains in authorized supported interface | Extraction/integration, review and correction |
| `POST /bills` approved creation | Upstream caller actually holds approved-payable authority | Explicit entity, vendor/account, invoice and nested payment details | Auto-approved, not a harmless draft; uncertain create needs reconciliation | Bill/payment workflow, not generic document storage | Applicable Bill Pay method fees, integration and exception work |
| Funding-leg readiness | Account for eligible outbound funds before delivery | `is_payment_sync_ready`, bill export state and actual route | Not universal receipt; trace ID alone not cleared debit; partial payments differ | Accounting eligibility, not new payment instruction or bank guarantee | Clearing reconciliation, cash timing and finance operations |
| API-managed bill/payment export | Custom ERP integration | Bill-first posting, correct sync types, ERP references and supported idempotency | Candidates not guaranteed successful; no duplicate expense/payment; API/direct/UCSV differ | Accounting export can complete before vendor receipt | ERP/license, integration, acknowledgment and reconciliation |
| Paid/delivery explanation | Vendor support and treasury visibility | Route-qualified funding/delivery/manual-credit evidence | PAID may include manual or credit settlement; estimated arrival not SLA | Customer/vendor financial lifecycle distinct from ERP labels | Support, investigation and actual contract-specific exception costs |

## ⑤ Cost and benefit: published fees are not synthetic usage or measured outcomes

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/payables-export-delivery/index.en.html) is synthetic; `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned draft/paid/export cases have not run.

**Official list prices, separately labelled:** S5 lists standard ACH **USD 0.59 per transaction**, effective **2026-06-01**, with the stated three-month grace period for qualifying existing customers; same-day ACH **USD 10**, domestic wire **USD 15** and SWIFT-USD **USD 20** per transaction. It states these eligible method fees are waived when paid from a **Ramp Checking Account**. Verify current account/method eligibility and actual contract; this is an accessed public price schedule, not a customer quote, universal free payment claim or a measured bill.

- `C_list_methods = 0.59 × N_nonwaived_standard_ACH + 10 × N_nonwaived_same_day_ACH + 15 × N_nonwaived_domestic_wire + 20 × N_nonwaived_SWIFT_USD`, in USD under the cited schedule. Counts are unspecified—not coerced to zero—and other applicable costs remain separate.
- `C_total = Applicable_actual_method_costs + Platform_and_integration + Approval_review + ERP_export + Funding_delivery_reconciliation + Exceptions`.
- `Unreconciled_funding = Confirmed_funding_debits - Corresponding_policy_appropriate_ERP_entries`, reconciled by payment identities, amounts and currency; not a universal journal formula.
- `B_net = Verified_avoided_work + Verified_avoided_duplicate_cost - Incremental_cost - Verified_loss`; no ROI, delivery success or model latency was measured.

Keep official prices, synthetic assumptions and real invoices distinct. Published delivery estimates/cutoffs are not measurements from this architecture study; returned/failed-payment fees and other unknown costs are not zero.

## ⑥ Launch checklist and official sources

- [ ] Enable Bill Pay and verify scopes, legal entity and actual funding account.
- [ ] Distinguish draft preparation from auto-approved bill creation in the tool contract.
- [ ] Preserve reviewer authority rather than treating API creation as review.
- [ ] Verify invoice uniqueness, amounts, currency, PO/receipt quantities and prior bills.
- [ ] Separate Bill Pay Vendor, payment account and Accounting Vendor identities.
- [ ] Keep due date, initiation, requested arrival and actual delivery separate.
- [ ] Do not treat trace IDs or processing summaries as cleared funding.
- [ ] Classify non-card managed, manual, credit and card routes before interpreting PAID.
- [ ] Export bill before payment using the correct independent sync types.
- [ ] Understand `sync_ready` versus `is_payment_sync_ready` and false/omitted semantics.
- [ ] Decide deliberately whether a PAID filter should delay OPEN funding-leg exports.
- [ ] Preserve ERP references and verify posting before acknowledging success.
- [ ] Reconcile uncertain creates and lost acknowledgments without repeating payments.
- [ ] Monitor vendor delivery outside the transient ready-to-export candidate set.
- [ ] Apply actual fee-waiver eligibility separately from published list rates.
- [ ] Plan partial payments, manual credits, unknown creates and export-before-delivery without reporting unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Ramp official Bill Pay guide](https://docs.ramp.com/llms-guides/bill-pay.txt): approval/payment separation, draft/approved routes and Beta/payment/API boundaries.
- **S2** [Ramp official Bill Payments guide](https://docs.ramp.com/llms-guides/bill-payments.txt): auto-approved creation, draft submission, requested dates, matching and uncertain-create recovery.
- **S3** [Ramp official data relationships](https://docs.ramp.com/llms-guides/data-relationships.txt): Merchant, Bill Pay Vendor, Accounting Vendor and explicit links.
- **S4** [Ramp official ERP integration guide](https://docs.ramp.com/llms-guides/erp-integrations.txt): funding versus delivery, readiness filters, export sequence and acknowledgment contract.
- **S5** [Ramp payment methods and timelines](https://support.ramp.com/bill-payment-methods-and-timelines/): funding/accounting versus vendor receipt, public fees/effective date, waivers and conditional estimates.

AI-assisted original synthesis. No bulk copying or financial operations. Payable authority, payee changes, accounting and customer communication require accountable review.
