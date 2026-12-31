# AP control-change Agent: publishing payment rules does not reroute every pending approval chain

[中文](b2b-agent-payment-release-policy-cutover-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no policy, withdrawal, release or payment executed. KPIs: `null / not_measured`.

## 1. Executive selection

**Case:** finance strengthens payment review and wants existing pending payments covered. The Agent separates **policy definition, approval instance, bill approval, payment release and actual payment**. Publishing a rule is not proof of backlog coverage.

- **Ramp Plus:** drafts use live policy at submission; payments already awaiting release keep their chains. A **default-unchecked** save option can update eligible uninitiated payments on bills still pending approval.[1]
- **Oracle Financials26D:** Withdraw cancels pending workflows/notifications. Resubmit has defined state/changed-attribute eligibility, not a universal rerun-latest-policy API.[2][3]
- **D365 F&O:** activation conditions select a workflow. No match uses the default; a sole configuration is used regardless of its conditions. Nonmatching is not business rejection.[4]

Choose **instance-cohort inventory, approved handling and actual-chain readback**. This does not repeat payable creation, funding/export/delivery or distinct-human quorum.

**Eligibility/date:** Ramp Plus and actual tenant permissions/features; Oracle pinned26D; D365 current general workflow-properties documentation, not a universal running-instance migration rule. No January1 release or production-control verification was established.

## 2. Business and architect questions

### Q1: Does enabling additional approval cover every payment?

No. Eligible Ramp ACH, check, wire, international and card payments still follow branches. A branch without release steps can release automatically after bill approval. Off-Ramp payments, full vendor-credit payments and direct-debit matches do not share the release-approval path; required bill approvals still apply.[1]

Read actual payment route, entity, source account, amount and matching branch, not merely a global toggle. Finance approves rules/exceptions; the Agent must not create no-review branches to hurry payment.

An **intermediate release approval does not release funds**; the final required approval does. Only current-step approvers can act. Release may target today or a scheduled date, not guaranteed vendor bank receipt.[1]

### Q2: Which existing records can actually receive the new rules?

Ramp documents at least these cohorts:[1]

| Current cohort | Verified policy-change behavior |
|---|---|
| Draft bills | Use the live release policy when submitted |
| Bill pending approval; eligible uninitiated payment | The optional “Also apply to bills pending approval” save choice can update eligible payments; unchecked by default |
| Fully approved bill; payment awaiting release | Existing release chains remain, regardless of that optional choice |

Requiring approval for policy changes needs at least two active eligible policy editors. The editor cannot self-approve; another eligible editor approves/rejects before the change takes effect. Turning the requirement off also needs an approved change.[1]

Retain proposal, change approval/live confirmation, cohort inventory, per-instance chain and exceptions separately. Save is not proof that every pending chain changed. Do not delete/recreate an existing payment merely because it retains an older chain.

### Q3: Can Oracle or D365 copy Ramp's cutover semantics?

No. Oracle builds its approver list when approval starts. Withdraw cancels pending processes/open notifications and changes status to Withdrawn, not cancellation of the invoice or bank payment. Hold delays approval and still requires later initiation; it is not the supplier/site payment hold discussed in the separate hold study.[2][3]

Oracle Resubmit supports listed rejected/withdrawn/held states. Workflow/Manually approved invoices also require specified changes to amounts, distribution, tax or lines. Do not falsify fields to trigger review or use Force Approve as Agent recovery.[3]

D365 activation/default rules establish selection only; these sources do not prove automatic migration of running instances.[4] Use actual supported operations/permissions, not an invented cross-platform `reapply_policy` or generic notifications as commercial state.

The Agent reads authorized entities/payments/instances and proposes cutover. Policy administrators, business approvers and treasury execution identities remain separate. Uncertain obligation/funds state needs human verification before native handling.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Strengthen payment controls] --> B[Verify route and policy-change approval]
 B --> C{Instance cohort}
 C -->|Draft| D[Check live policy at submission]
 C -->|Pending bill approval| E[Check eligibility uninitiated state and opt-in]
 C -->|Approved waiting release| F[Existing chain and separate review]
 D --> G[Read actual chains and exceptions]
 E --> G
 F --> G
 G --> H[Separate release approval and payment receipt]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 R[Finance objective and entity scope] --> A[Agent cohort differences]
 A --> P[Policy administrator and finance approval]
 end
 subgraph DP[Data plane]
 M[Ramp release definitions and instance chains]
 O[Oracle26D native approval actions]
 D[D365 activation and default selection]
 S[Actual policy and instance readback]
 end
 P --> M --> S
 P --> O --> S
 P --> D --> S
 S --> T[Independent treasury monitoring]
```

```mermaid
sequenceDiagram
 participant A as Control-change Agent
 participant P as Policy administrator
 participant N as Native platform
 participant F as Finance and treasury
 A->>N: Read policy route and instance stages
 A->>P: Proposed rules cohorts and unknowns
 P->>N: Authorized publication or change review
 N-->>A: Live or pending-change receipt
 A->>N: Read actual chains per cohort
 A->>F: Uncovered backlog and native handling proposal
 F->>N: Separately approve supported instance/release action
 N-->>F: Actual payment state independently verified
```

## 4. Selection matrix and TCO

| Path | Fit/integration | Reliability/boundary | Ownership/ecosystem | TCO units |
|---|---|---|---|---|
| Ramp Plus release policy | Pre-payment steps and selective pending cutover; medium-high | Route exceptions, unchecked option, retained waiting chains; separate change review | Authorized administrators/current approvers/treasury | Licenses, policy cases, payment instances, readback and people |
| Oracle Financials26D | Native invoice-review handling; medium-high | Withdraw/Hold/Resubmit differ; no proven universal retrospective migration | Business unit, invoice privileges and workflow | Licenses, invoice actions, exception review and audit |
| D365 F&O | Workflow/default selection design; medium-high | Conditions are not rejection; running cutover unknown here | Workflow owner separate from business permissions | Licenses, configuration tests, instances and people |
| Cross-system rollout Agent | Cohort inventory/differences/handoff; high | No invented API or definition-as-instance proof | Enterprise owns policy/readback mapping | Model, change cases, instance verification and review |

BILL candidate pages returned Loading only; snippets were not treated as verified behavior. Verify eligibility/regions, permissions and real APIs before deployment. `official_list_price=null`; no uniform price or savings was verified.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/payment-release-policy-cutover/architecture.en.svg)

Synthetic cases cover all three cohorts, unchecked opt-in, pending policy change, no-release-step branches, direct-debit exceptions, ineligible Oracle resubmission and D365 default selection. Test classification/readback design only, without policy or payment writes.

A separately authorized pilot could measure uncovered instances, duplicate creation, live-policy discrepancies and review time. Current rates, denominators, latency and savings are `null / not_measured`. The `volume * (primary + operations)` budget is not payable calculation or policy/release authority.

## 6. Launch checklist and official evidence

- [ ] Define entity, routes, branches and existing instances, not just the toggle.
- [ ] Obtain independent policy-change approval and verify live, not merely saved/pending.
- [ ] Separate drafts, pending bill approval and approved-waiting-release; record opt-in choice.
- [ ] Read actual chains; finance handles uncovered backlog without duplicate payment creation.
- [ ] Respect native Withdraw/Hold/Resubmit eligibility; no false edits or force-approval recovery.
- [ ] Test nonmatching/default routes; retain unknown running-version cutover.
- [ ] Separate approval, release, funding and vendor receipt; Agent has no self-approval or treasury grant.

Official bodies retrieved 2027-01-01 BJT:

1. [Ramp Plus payment release and policy cutover](https://support.ramp.com/bill-pay-payment-release/)
2. [Oracle26D How Invoices Are Approved](https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/how-invoices-are-approved.html)
3. [Oracle26D Considerations for Approval Actions](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/considerations-for-approval-actions.html)
4. [D365 F&O workflow activation/default properties](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/fin-ops/organization-administration/configure-workflow-properties)

AI-assisted research, `synthetic`, `independently_reproduced=false`. Not verified control coverage, workflow migration, payment or accounting.
