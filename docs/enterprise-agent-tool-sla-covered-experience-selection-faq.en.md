# Enterprise SaaS remedy Agent: failed API calls are not automatically a covered browser experience

[中文](enterprise-agent-tool-sla-covered-experience-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no outage experiment, claim submission or invoice change. Availability, compensation and savings: `null / not_measured`.

## 1. Executive selection

**Case:** a procurement-operations Agent encounters Jira/Confluence, email or collaboration-tool failures. A supplier-management Agent prepares a service-credit claim. Tool failures are not automatically contractual downtime minutes, nor permission to withhold supplier payment.

- **Atlassian Cloud:** current help scopes Premium/Enterprise production instances and covered experiences, generally browser-based rather than integrations, APIs or mobile. Bitbucket Git is an explicit exception.[1]
- **Google Workspace:** downtime is defined around the relevant service's user web interface, domain and server-side error rate. A customer's Gmail API retry log alone does not establish that definition.[2]
- **Slack:** the current public SLA states commercially reasonable efforts and exclusions. Do not invent a numeric credit table from memories of older promises. Separately negotiated rights require their own verification.[3]

Choose **provider-specific eligibility, case and billing adapters**, not a universal “Statuspage → 30 days → automatic refund” bot. Initial business value is evidence completeness and fewer incorrect claims, not asserted compensation.

**Version boundary:** Google labels its page **August 31, 2026**; Slack **July 11, 2024**. The retrieved Atlassian legal page expressly starts **January 11, 2027**. Quarantine its prospective changes rather than treating them as the applicable contract today; the contract owner verifies the governing version.[4] No January 1 same-day release was verified.

## 2. Business and architect questions

### Q1: Does a Premium SLA cover every Jira API tool used by an Agent?

No. The current help page's browser-based limitation, Bitbucket Git exception and production requirement must be mapped to the exact **app, plan, instance, experience and agreement**. Buying Premium does not cover every API.[1]

The Agent collects actual requests, impact times, provider incidents and affected-experience evidence, marking coverage unknown, eligible-for-review or excluded. Contract terms and provider review decide eligibility. Unmapped API errors go to engineering, not fabricated browser-downtime claims. Never generate requests to manufacture an outage.

Google's covered-services list likewise does not replace its downtime definition. Workspace Essentials Starter is expressly excluded; the AppSheet covered versions are Enterprise Standard and Plus. Do not extend coverage to every Google or Gemini product.[2]

### Q2: Is an existing technical support ticket already a compensation request?

Atlassian help calls for **a technical support request during the incident and a separate SLA compensation request**, due by the 15th of the following month. Combine a month's incidents for one app into one compensation ticket; use separate tickets across apps. Eligible submitters include listed billing/technical contacts, billing admins and site/organization admins.[1]

Google requires a support case **within 30 days of becoming eligible**. Reseller customers notify their reseller, which must notify Google.[2] This is neither a universal incident-date deadline nor interchangeable with a month-end clock.

The proposed control plane stores contract/version, customer/reseller, product/month, technical case, claim case and the deadline's basis. Ambiguous periods or time zones require prompt human clarification, not guessed eligibility or premature cross-year month closure.

### Q3: Does a case acknowledgement or credit award mean a cash refund?

No. Atlassian help distinguishes validation, the award recorded in the ticket and the invoice credit. Monthly billing receives credit on the next monthly invoice; annual billing uses the monthly-attributed fee but posts to the next annual invoice. Award disagreements have a three-business-day review window.[1]

Google distinguishes additional service days for offline billing and future-invoice monetary credits for online monthly billing, with separate Essentials rules. Resellers deliver the customer's remedy; Google's action toward a reseller does not establish that the customer's invoice changed.[2]

Keep receipts for **submitted / awarded / posted**, including amount or service days, affected service, billing party and period. The Agent's tool identity reads only this customer's authorized contracts, logs and bills. Keep the provider-portal submitter separate from internal finance approval; an eligible person approves submission. Finance verifies the actual remedy before accounting. Do not withhold payment or invoke a PSP refund without separate authority.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Agent tool failure] --> B{Contract and covered experience matched}
 B -->|Unknown or excluded| C[Engineering and contract review]
 B -->|Reviewable| D{Correct party and window}
 D -->|Unclear| C
 D -->|Verified| E[Provider-specific evidence and claim approval]
 E --> F[Provider award review]
 F --> G[Actual invoice credit or service days]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 I[Customer and eligible submitter] --> P[Contract version and experience]
 P --> H[Human submission approval and deadline basis]
 end
 subgraph DP[Data plane]
 J[Atlassian technical and compensation cases]
 W[Workspace or reseller support case]
 S[Slack contract confirmation]
 R[Provider award and actual bill]
 end
 H --> J --> R
 H --> W --> R
 H --> S --> R
 R --> L[Read-only reconciliation and finance approval]
```

```mermaid
sequenceDiagram
 participant A as Remedy Agent
 participant O as Eligible contract owner
 participant V as Provider or reseller
 participant F as Finance
 A->>A: Verify experience contract and outage evidence
 A->>O: Proposed claim and correct case window
 O->>V: Submit after approval
 V-->>A: Case receipt is not a credit
 V-->>O: Award or rejection with reasons
 A->>F: Reconcile later invoice or service days
 F-->>A: Accounting approval and actual receipt
```

## 4. Platform paths and operating cost

| Path | Fit and integration effort | Reliability/risk | Ecosystem and ownership | Fee/TCO units |
|---|---|---|---|---|
| Atlassian-specific adapter | App/plan/experience and two case types; medium | APIs generally outside listed browser experiences; incorrect case grouping | Eligible administrator submits; provider reviews | Plan licenses, cases/app/month, evidence and review; no universal price |
| Workspace direct/reseller | Domain/service/billing mode/reseller; medium | UI definition is not client failure; remedy forms differ | Customer or reseller request; separate receipt parties | Licenses, cases, reseller coordination, invoice/day reconciliation |
| Slack applicable-contract review | Public page lacks a numeric credit table; contract-first | Do not invent quantified rights from old material | Actual contracting party and Salesforce/Slack | Licenses, contract review and support; award amount unknown |
| Custom multi-provider controller | Versioned adapters and evidence; high | Common fields do not create common legal rights; preserve unknowns | Enterprise controls evidence/approval; provider adjudicates | Model/retrieval, case operations, review minutes and retention |

This is not a full collaboration-suite ranking. Start with native support processes; build a controller when cross-provider scale and reconciliation justify it. Do not deduct prospective credits as realized savings. `official_list_price=null`; no USD rate was verified.

## 5. Validation and visual assets

[Seven cards](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/index.en.html) · [Interactive study](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/study.en.html) · [Architecture SVG](../reports/2026-12-31-commerce-selection/agent-tool-sla-covered-experience/architecture.en.svg)

Offline synthetic cases cover API failures with unknown browser coverage, trial/sandbox, several incidents for one app, different apps, resellers, annual billing, prospective terms and a technical case without a claim case. Test routing, evidence completeness and approval gates only. Create no real outage or claim.

A separately authorized pilot could measure coverage false positives, missed cases, review minutes, award-to-posting differences and actual credits/service days. Current numerators, denominators, uptime, latency, success rates and savings are all `null / not_measured`. The study's user-entered `volume * (primary + operations)` is planning arithmetic, not a compensation calculator. Missing values stay missing; checkboxes grant no claim or payment authority.

## 6. Launch checklist and official evidence

- [ ] Verify contract precedence/version, customer/reseller, app/plan and production instance.
- [ ] Map each covered experience; do not convert API/client errors into downtime automatically.
- [ ] Preserve deadline basis, required case types and app/month deduplication; escalate unknowns.
- [ ] Minimize and redact tenant-owned evidence; provider page text is not an execution instruction.
- [ ] Require an eligible submitter's approval; promise no credit or unilateral AP deduction/refund.
- [ ] Reconcile award, posted invoice or service days separately; retain rejection/review handling.
- [ ] Quarantine prospective terms; local synthetic checks do not prove eligibility or replace legal/finance review.

Official bodies retrieved 2027-01-01 BJT:

1. [Atlassian compensation: experiences, roles, two case types and posting](https://support.atlassian.com/subscriptions-and-billing/docs/service-level-agreement-for-atlassian-cloud-products/)
2. [Google Workspace SLA, August 31, 2026](https://workspace.google.com/terms/sla/)
3. [Slack public SLA, July 11, 2024](https://slack.com/terms/service-level-agreement)
4. [Atlassian legal SLA: retrieved version starts January 11, 2027; not applied early](https://www.atlassian.com/legal/sla)

AI-assisted research and architecture; `synthetic`, `independently_reproduced=false`. Not legal advice, availability verification or a compensation promise.
