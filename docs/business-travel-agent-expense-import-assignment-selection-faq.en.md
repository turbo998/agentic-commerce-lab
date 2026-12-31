# Travel-expense import Agent: new assignment defaults do not repair existing bookings

[中文](business-travel-agent-expense-import-assignment-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no expense imported, reassigned, approved or paid. KPIs: `null / not_measured`.

## 1. Executive selection

**Case:** an assistant books business travel for a colleague, but imported expenses belong to the booker or shared processor. The Agent diagnoses and proposes repairs; expense owner is not automatically traveler, payer or authority to change the booking.

- **Perk native travel expenses:** `Draft` lets employees manage/submit; `Travel draft` is visible/manageable only to travel spend processors.[1][2]
- Perk's booker-first/traveler-first strategy changes affect **new bookings only**. Existing records need processor review. Group bookings remain with the booker; do not mechanically make a whole group's first traveler the owner.[1]
- **Ramp expense policies:** transaction review and reimbursement approval have distinct routing. Policy changes affect future transactions, not existing/pending ones.[3] This is not a matching Perk import API.

Choose native import, Agent-proposed differences and authorized per-record repair, not a global-setting change presented as completed history repair. This study concerns **import granularity, ownership, visibility and cutover**, not generic trip approval or reimbursement settlement.

**Evidence timing:** public Perk article JSON carries October26/September28,2026 update metadata, not feature-release dates. After HTML403, the official public article API supplied the full bodies; no accounts or employee data were accessed. No January1 release or tenant-plan eligibility was verified.

## 2. Business and architect questions

### Q1: Is a booking always one expense owned by its traveler?

No. Perk creates one expense per immediate card-paid booking, but periodic-billing invoices create an expense **per invoice line**, potentially including a separate booking fee. Booking, invoice, line, card transaction and expense are not one-to-one.[1]

The default tries booker, then traveler, then the company's travel spend processor. The alternative traveler-first route applies to documented travel-provider/lodge-card cases, with booker fallback. **Group bookings remain assigned to the booker.** Multi-traveler invoices can use the first traveler found: native matching is not a financial-authority conclusion.[1]

Preserve company, booking/invoice/line references, booker/traveler and payment type before proposing an owner. Do not domain- or name-merge across companies. Multiple or missing candidates go to the processor.

### Q2: Does fixing Employee make the expense visible and submittable?

Import status still matters. `Travel draft` is processor-only; employee-managed expenses require the documented Draft mode. Processors can see their company's travel expenses and can edit, reassign, delete or submit for employees. That is not every Agent's or employee's unrestricted permission.[1][2]

Scope the tool identity to the company and task; produce differences and reasons. A processor approves visibility changes or delegated submissions rather than opening all records globally.

Perk assignment-strategy changes affect new bookings, while old expenses require separate repair. Ramp expense-policy changes likewise affect future transactions, not existing/pending ones.[1][3] Successful publication is not backlog replay. Enumerate affected records and preserve individual repair receipts.

### Q3: Does editing an expense or matching a company card change travel or justify reimbursement?

Perk explicitly says expense edits **do not affect the travel booking**.[2] Changing Employee does not rename a passenger, cancel a hotel or transfer a ticket; those require separate native booking authority.

Preserve payment/billing semantics. Immediate integrated company-card expenses can match transactions; one transaction with multiple invoices can need manual multi-match. Periodic billing imports lines and may have no integrated card transaction. Missing card-match data is not permission to create employee cash reimbursement.[1]

Missing VAT can reflect disabled company tax, absent rate mapping or country applicability—not zero tax or deductible tax. A draft invoice not yet issued may have no attached PDF.[1]

Ramp distinguishes transaction/reimbursement and out-of-pocket/mileage routing. Certain entity/accounting conditions require Plus, unlike amount/user-role conditions.[3] Business owners control separation-of-duties configuration and its fallback. The Agent does not acquire approval by adding itself to a chain; review/export and payment remain separate.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Travel expense ownership exception] --> B{Company booking invoice line matched}
 B -->|Unknown or ambiguous| C[Travel spend processor review]
 B -->|Matched| D[Inspect Draft or Travel draft and strategy]
 D --> E[List owner visibility and backlog differences]
 E --> F[Authorized per-record repair approval]
 F --> G[Read expense and review routing]
 G --> H[Separate booking refund and payment authority]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 I[Company employee and delegated task] --> A[Agent ownership and granularity proposal]
 A --> H[Processor and finance approval]
 end
 subgraph DP[Data plane]
 B[Perk booking invoice and card data]
 P[Perk native expense import and state]
 R[Ramp native transaction reimbursement routing]
 E[Per-record expense receipt and review]
 end
 B --> P --> A
 H --> P --> E
 H --> R --> E
 E --> F[Separate finance export and payment]
```

```mermaid
sequenceDiagram
 participant A as Expense-assignment Agent
 participant P as Authorized processor
 participant N as Native expense system
 participant F as Finance
 A->>N: Read company booking invoice line and status
 A->>A: Map actual strategy and identify backlog
 A->>P: Proposed assignment or visibility repair
 P->>N: Execute supported record action after approval
 N-->>A: Expense owner and status receipt
 A->>N: Read routing and unchanged booking
 P->>F: Submit through native review or export
 F-->>A: Finance result not new reimbursement authority
```

## 4. Platform paths and TCO

| Path | Fit/integration | Reliability/boundary | Ownership/ecosystem | TCO units |
|---|---|---|---|---|
| Perk native import/processor | Existing travel/spend ownership repair; medium | Draft visibility, line granularity, group exceptions, new-booking-only strategy | Company processor; no assumed public expense-write API | Bookings/expense lines, matching/reassignment, review minutes, licenses |
| Ramp expense policy | Native transaction/reimbursement review; medium | Future-only changes, Plus conditions and duties configuration | Qualified policy administrators and separate approvers | Card/expense records, workflows, Plus licensing, operations |
| Custom cross-system Agent | Multi-source difference lists and controlled handoff; high | Do not conflate owner/payer/traveler; retain unknowns | Enterprise identity mapping/adapters; native records are authoritative | Model/retrieval, import cases, readback and people |

No identical import/API or module eligibility is claimed. Verify deployed features, version and region. `official_list_price=null`; no universal rate was verified. Measure actual booking-to-expense fanout before estimating review workload or savings.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/travel-expense-import-assignment/architecture.en.svg)

Synthetic cases cover assistant bookers, external-company travelers, group bookings, multi-traveler invoices, periodic fee lines, processor-only Travel draft, old records after strategy changes, missing card data and unmapped VAT. Verify differences/handoff only, without submitting or deleting actual expenses.

An authorized pilot could measure misassignment, unauthorized visibility, missing/duplicate lines, card matching and review time. Current numerators, denominators, success, latency and savings are `null / not_measured`. The `volume * (primary + operations)` study is planning, not reimbursement calculation. Missing stays missing; checkboxes authorize no reassignment, submission or payment.

## 6. Launch checklist and official evidence

- [ ] Preserve real company, booking/invoice/line/expense and payment-type mappings.
- [ ] Check booker/traveler/processor strategy and group exceptions; owner is not payer.
- [ ] Verify Draft/Travel draft visibility without widening company data access.
- [ ] Separate new defaults from backlog repair; approve and read back individual changes.
- [ ] Do not treat expense edits as booking changes; retain missing card/PDF/VAT information.
- [ ] Separate transaction review, employee reimbursement and finance export/payment.
- [ ] Verify plan/region/actual APIs and duties separation; perform no business writes in this research.

Official bodies retrieved 2027-01-01 BJT:

1. [Perk Travel booking expenses: official public article API body](https://support.perk.com/api/v2/help_center/en-us/articles/22004055638172.json)
2. [Perk travel spend processor: official public article API body](https://support.perk.com/api/v2/help_center/en-us/articles/22004060444444.json)
3. [Ramp review policies: types, conditions, future-only and duties separation](https://support.ramp.com/setting-up-expense-review-policies-for-transactions-and-reimbursements/)

AI-assisted research, `synthetic`, `independently_reproduced=false`. Not verified expense import, tax judgment or payment.
