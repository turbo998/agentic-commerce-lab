# B2B procurement at fiscal year-end: rolling an encumbrance is not carrying its budget or buying again

[中文](b2b-fiscal-year-po-encumbrance-rollover-budget-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/fiscal-po-rollover/index.en.html)

## ① Summary: both PO year-end options restore encumbrances, but only one carries budget

**Treat purchase order year-end processing, budget carry-forward and general-ledger close as different financial operations.** Dynamics 365 Finance documents two PO year-end options: both reverse/reestablish outstanding encumbrances and reservations; only **Process and carry forward budget** also creates old/new-year budget adjustments, and that option requires budget control. For partially invoiced POs, only the uninvoiced amount is closed/reopened. [S1]

**Synthetic case:** a retail group has approved ordinary procurement POs still open across its actual fiscal boundary. A finance agent inventories candidates, explains exclusions and prepares a reviewed rollover plan. It must not recreate supplier orders, treat released old-year headroom as savings or move the already invoiced portion again.

This topic is **fiscal-period transfer of existing purchasing obligations**, not prior call-off agreement limits, RFQ evaluation or payment export. Fiscal years need not match calendar years; December does not authorize a close. No PO, period, configuration, budget, journal, payment or supplier message was changed.

Official primary bodies accessed **2026-12-23 BJT**. S1 and S4 contain **2026-12-16 documentation metadata**, not evidence of feature launch/GA. S4 explicitly scopes a period-close warning to **version 10.0.45 onward**. Verify deployed release/features, legal entity, fiscal calendar, localization, licensing and finance authorization. Public-sector posting-definition/general-budget-reservation sections are conditional, not universal private-retailer prerequisites.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial KPIs are `null`. Architecture readiness only, not a measured model benchmark.

## ② Q1 / Q2 / Q3: preserve the financial meaning of each transition

### Q1: does “do not carry forward budget” mean the PO commitment disappears?

No. The documented option reverses remaining old-year encumbrances/reservations, creates closing entries, then reverses closing entries and reestablishes encumbrances/reservations in the new year. The carry-budget option adds budget reductions in the closing year and corresponding budget register adjustments in the opening year. Neither description instructs a new supplier purchase or payment. [S1]

Do not compute “new available budget” from one temporary release record. Link the same PO/distribution, old/new fiscal periods, closing/opening entries and any budget register adjustments. Use the actual configured available-funds formula and dimension scope. Reestablished encumbrance without carried budget can consume the new year's separately approved budget; it is not newly granted spending capacity.

S1 says the process can be used without budget control, but budget register entries are created only with budget control; its preparation note also specifies **Include carry forward amount** in budget-control configuration. Preserve those distinctions and verify the actual non-budget-controlled scenario with the deployed product rather than silently enabling budget control or claiming identical paths.

### Q2: which existing orders qualify, and why can a retrieved PO still require work?

The guide describes open/partially invoiced POs, completed approval workflow, suitable confirmation/reservation state, purchasing status `Backorder` or `Received`, appropriate last accounting event in the selected fiscal year, and open current/next-year periods. A draft invoice can leave a PO visible in the retrieved list while preventing processing; it must be handled through the authorized invoice workflow, not deleted automatically by an agent. [S1]

The feature-gated **Non-retrievable purchase orders** page has its own documented checks, including confirmed/not fully invoiced, approval, accounting dates and budget control/encumbrance configuration. Because the retrieval overview and diagnostic list phrase confirmation/reservation conditions differently, do not invent one universal API predicate. Use native retrieval plus actual exclusion/error evidence on the deployed version. “Missing from results” does not mean “no obligation.”

For partly invoiced POs, derive the uninvoiced portion from native distributions and accounting evidence, not simply total order minus bank payments: invoice recognition, receipts and cash have different timing. Preserve invoices already posted and their fiscal periods. Reviewing year-end subledger previews and both years' budget entries is part of reconciliation, not proof the vendor accepted a changed date.

### Q3: can an active budget configuration or a successful GL close substitute for PO rollover?

No. S2 explicitly distinguishes an **Active** configuration from budget control being **turned on**; checks are not enforced when turned off. Document filters, dimensions, calculation components and override roles determine actual coverage. A mid-cycle formula change does not retroactively alter completed/posted checks, and turning control off can lose tracking and relief information. Do not repair a year-end exception by changing policy switches. [S2][S3]

With the optional tracking optimization, preencumbrance tracking depends on encumbrance and actual-expenditure tracking; encumbrance tracking depends on actual expenditures. These are configuration dependencies, not three unrelated totals to add blindly. Align PO/invoice document coverage with the release of reservations. The documented batch setting for approved-PR automatic PO creation is a separate configuration concern, not permission for the agent to create replacement POs. [S2][S3]

PO encumbrance close and GL year-end close are separate. S4 advises completing relevant PO work before holding/closing periods and documents the version-scoped warning for open budget-controlled POs. GL close creates opening balances; its re-close setting determines replacement versus additional adjustment entries. Do not borrow GL re-close behavior as an invented POYE retry guarantee. Inspect native run results, original POs, distributions and generated vouchers before retrying only affected work. Permanently closed periods cannot be reopened; an agent must not choose that setting as routine cleanup. [S1][S4]

## ③ Three diagrams: rollover decision, architecture and authorized processing order

Text labels describe logical financial roles; no substitute vendor icons are used.

### Existing-obligation rollover decision tree

```mermaid
flowchart TD
    A["Existing open procurement PO"] --> B{"Correct entity, fiscal boundary and authority?"}
    B -->|No or unknown| H["Finance review; no date or policy changes"]
    B -->|Yes| C["Native retrieve and exclusion diagnostics"]
    C --> D{"Approvals, invoices and periods eligible?"}
    D -->|No| H
    D -->|Yes| E{"Carry budget explicitly authorized?"}
    E -->|Yes with budget control| F["Reestablish encumbrance plus budget adjustments"]
    E -->|No| G["Reestablish encumbrance without budget carry"]
    F --> I["Reconcile uninvoiced distributions in both years"]
    G --> I
    I --> J["Separate later GL close; no new supplier order"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        A["Finance-owned calendar and rollover policy"] --> P["Agent candidate and impact explanation"]
        P --> R["Authorized finance review of option and scope"]
    end
    subgraph DP["ERP financial data plane"]
        R --> N["Native PO retrieval and readiness"]
        O["POs, invoices and distributions"] --> N
        B["Budget control configuration and dimensions"] --> N
        N --> Y["Native PO year-end processing"]
        Y --> C["Closing and opening encumbrance entries"]
        Y --> G["Conditional budget register adjustments"]
        C --> L["Cross-year obligation reconciliation"]
        G --> L
        O --> L
        L --> F["Finance-approved period and GL-close workflow"]
    end
```

### Authorization and existing-order sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant F as Finance owner
    participant E as ERP
    participant L as Reconciliation ledger
    A->>E: Read fiscal calendar, PO distributions and native candidates
    E-->>A: Eligibility, exclusions and current accounting evidence
    A->>F: Proposed exact POs, uninvoiced portions and year-end option
    F->>L: Authorize entity, periods, scope and budget treatment
    L->>E: Native reviewed processing for selected existing POs
    E-->>L: Run outcome, updated dates and generated entry references
    L->>E: Read original POs, old/new reservations and budget entries
    alt Unknown or partial result
        L-->>F: Reconcile affected orders before native retry
    else Consistent linked financial evidence
        L-->>F: Rollover receipt distinct from supplier delivery and cash
        F->>E: Separately authorized period and GL-close workflow
    end
```

## ④ Comparison matrix: select a financial process, not a generic year-end button

| Process | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| POYE without budget carry | Existing obligations use separately available next-year budget | Native selected POs, closing/opening encumbrances and reservations | Does not cancel obligation; no new budget granted | Existing orders, not call-off/new order or payment | Finance review, ERP operations and reconciliation |
| POYE with budget carry | Approved policy transfers corresponding budget | Budget control, original/carry codes and old/new register entries | Specific setup required; code workflow can stop processing | Budget transfer, not revenue, cash or supplier renegotiation | Budget administration, controls and exception work |
| Native retrieval/diagnostics | Build exact candidate set and explain omissions | Release/features, approval/invoice/date/configuration evidence | Retrieved can still be blocked; no silent invoice deletion | Readiness evidence, not authorization or completed rollover | Data quality and workflow correction |
| Available-funds inquiry | Explain dimension/time-scoped headroom | Turned-on control, active rules, document filters and formula | Active alone not enforcement; tracking dependencies matter | Budget control, not bank balance or agreement quantity | Configuration stewardship and audit |
| GL year-end close | Transfer account balances under finance policy | Calendar/template/accounts/dimensions/vouchers and close history | Separate PO work; re-close semantics differ; permanent close irreversible | Ledger balances, not POYE completion or cash | Closing operations, review and adjusting entries |

## ⑤ Cost and benefit: budget carry-forward is not purchasing savings

[Seven-card readiness report](../reports/2026-12-22-commerce-selection/fiscal-po-rollover/index.en.html): `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No production close, journal or throughput test ran.

- `R_PO = Native_eligible_uninvoiced_distributions`, in each relevant amount basis/currency. Do not substitute unpaid cash or add both receipt and invoice values.
- `Net_reservation_transfer = Linked_new_year_reservations - Linked_old_year_reversals`, reconciled by entity, account/dimensions, currency and period—not as a universal debit/credit journal formula.
- `C_total = Applicable_ERP_license + Calendar_and_configuration_work + Candidate_review + Native_processing + Cross_year_reconciliation + Exception_recovery + Audit`.
- `B_net = Verified_avoided_manual_work_and_errors - Incremental_cost - Verified_loss`; carried budget is neither revenue nor verified savings.

**Official list prices:** no numeric ERP license, implementation or processing price was verified. Obtain actual Finance deployment/license/support terms separately. Synthetic usage counts, close duration and cost quantities are unspecified; unknown does not mean zero. Documentation timing and configuration examples are not measured operational performance.

## ⑥ Launch checklist and official sources

- [ ] Confirm the actual fiscal calendar, legal entity and finance authority.
- [ ] Limit scope to existing POs and their eligible uninvoiced distributions.
- [ ] Distinguish reencumbrance, budget transfer and supplier/legal obligations.
- [ ] Authorize carry/no-carry treatment before executing native processing.
- [ ] Verify budget control setup and the documented carry-forward prerequisite.
- [ ] Treat public-sector-only settings as conditional, not retailer defaults.
- [ ] Use actual native retrieval and feature-scoped exclusion diagnostics.
- [ ] Resolve approvals/draft invoices through authorized workflows, not automatic deletion.
- [ ] Verify accounting-event dates and open old/new periods.
- [ ] Review generated subledger previews and account/dimension mappings.
- [ ] Inspect budget-code workflow requirements without silently disabling controls.
- [ ] Reconcile original POs, closing/opening entries and both years' budget registers.
- [ ] Reconcile unknown/partial runs before retrying affected native work.
- [ ] Keep budget tracking, available-funds formula and document coverage consistent.
- [ ] Do not turn off controls, recreate supplier orders or equate releases with savings.
- [ ] Perform period/GL close under separate authorization; never casually permanently close.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Dynamics 365 Finance purchase order year-end close](https://learn.microsoft.com/en-us/dynamics365/finance/budgeting/purchase-order-year-end-process): options, partial invoices, prerequisites, diagnostics, dates and cross-year verification.
- **S2** [Budget control overview](https://learn.microsoft.com/en-us/dynamics365/finance/budgeting/budget-control-overview-configuration): scope, overrides, control on/off, configuration and source-document behavior.
- **S3** [Budget funds available](https://learn.microsoft.com/en-us/dynamics365/finance/budgeting/budget-funds-available): tracking dependencies, source coverage and configuration-change boundaries.
- **S4** [General-ledger year-end close](https://learn.microsoft.com/en-us/dynamics365/finance/general-ledger/year-end-close): separate process, version-scoped PO warning, re-close settings and permanent closure.

AI-assisted original architecture synthesis, not accounting advice or an executed close. Finance owns the final accounting policy and authorization.
