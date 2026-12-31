# Procurement-approval Agent: two approval slots do not prove two distinct human reviewers

[中文](procurement-agent-approval-quorum-actual-human-actors-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no approval, policy, award, PO or payment executed. Metrics: `null / not_measured`.

## 1. Executive selection

**Case:** a procurement Agent proposes a supplier award. Company policy requires two distinct people representing procurement and finance. Two displayed approvers or Require multiple=2 is insufficient evidence.

- **Ramp Require multiple (Beta):** directly/group-selected duplicates count once, but a **shared delegate can satisfy multiple selected approvers**. The documented count does not guarantee different people each click.[1]
- **Power Automate groups:** one member represents a whole group. Everyone for two groups requires group representatives, not every member, and does not establish a distinct-human rule across overlapping membership.[2]
- Select a path retaining native responses and trusted actual-actor evidence. If the requirement cannot be verified, keep human handling rather than letting an LLM invent votes.

The native engine owns its approval state. An additional enterprise control checks **request revision, roles, actual respondents and business authority**. This does not change vendor counting semantics or make model agreement employee authorization.

**Eligibility/date:** Ramp Require multiple, Randomly assign and Assign approver are Beta; approval matrix is Alpha. Delegation requires Plus.[1][3] Verify actual Power Automate connections/licensing and policy. No January1 release or live tenant validation was verified.

## 2. Business and architect questions

### Q1: Why are Require multiple and Everyone not automatically two-person control?

Ramp supports a2–99 threshold, capped by selected approvers who can approve. The same person selected directly and via groups counts once; a shared delegate has different semantics. Slots therefore are not independent respondents.[1]

For individual Power Automate assignments, Everyone waits for all assigned approvals, while one rejection can reject the request. Group assignments let one member represent a group. First to respond and custom-response types have other completion conditions.[2][4]

A proposed enterprise policy explicitly requires sufficient **distinct trusted actual actors**, required procurement/finance roles and separation of duties for the current request revision, supplier and approved amount/currency. This is a policy example, not a claim that the native products automatically enforce it. Test overlapping groups/delegates rather than assume behavior.

### Q2: Does Assigned to or a random owner make that person the only approver?

Ramp Randomly assign gives a task an owner, but other eligible pool members can still approve. Assign approver chooses the next reviewer; **selection is not approval**, and other eligible destination-group members can complete the resulting approval.[1]

A Ramp delegate covers the delegator across approval areas, not expenses alone while excluding procurement. Adding/removing delegates affects existing/pending and future chains.[3] That differs from expense-policy changes affecting only future transactions.[5]

The Agent must not interpret “please ask A” as revoking others' native eligibility, or assume a requester/Admin can complete an assignment restricted to designated people. Read actual state and delegation; preserve who acted for whom rather than only the displayed owner.

### Q3: How does approval connect to award/PO execution without treating notifications as votes?

Bind company, request revision, supplier, amount/currency, policy version, required roles, native approval ID and actual responses. The Agent reads scoped task context and proposes actions. Authorized people separately approve submission or policy changes; model/tool identities are not human actors.

Ramp activity displays the delegate acting for the original approver, but these sources do not establish sufficient unambiguous actor fields in a public API. If trusted actor evidence is unavailable, obtain human verification instead of counting names or generated “approved” messages.[3]

Power Automate exposes native Responses/Outcome, but group approvals do not support Teams notifications. Supported groups are mail-enabled M365/security groups; email receipt requires external-sender allowance.[2][4] Missing Teams reminders mean neither rejection nor approval. Separate notifications, native outcome, enterprise actor conditions and the actual business-tool receipt.

Recheck authority when supplier, amount or revision changes. Approval does not grant bank-payment rights. Read unknown execution results before repeating an award/PO action.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Agent supplier-award proposal] --> B{Current revision natively approved}
 B -->|Pending or rejected| C[Wait or human handling]
 B -->|Approved| D{Actual actors and roles verified}
 D -->|Unknown or insufficient| C
 D -->|Enterprise policy satisfied| E{Separate business execution authority}
 E -->|Missing| C
 E -->|Present| F[Supported action and receipt readback]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 R[Request revision and procurement finance policy] --> A[Agent review proposal]
 A --> G[Trusted actors roles and duties gate]
 end
 subgraph DP[Data plane]
 P[Ramp native quorum delegates and activity]
 M[Power Automate individual or group approvals]
 B[Authorized business system]
 O[Execution receipt]
 end
 A --> P --> G
 A --> M --> G
 G --> B --> O
 O --> H[Separate approval and execution reconciliation]
```

```mermaid
sequenceDiagram
 participant A as Procurement Agent
 participant W as Native approvals
 participant H as Eligible humans
 participant C as Enterprise authority control
 participant B as Business system
 A->>W: Authorized current-revision request
 W->>H: Native or delegated tasks
 H->>W: Actual responses
 W-->>C: Native state and available audit evidence
 C->>C: Verify actors roles revision and execution rights
 C-->>A: Unknown requires human handling not invented votes
 C->>B: Supported action only after gates
 B-->>C: Independent business receipt
```

## 4. Selection matrix and TCO

| Path | Fit/integration | Reliability/boundary | Ownership/ecosystem | TCO units |
|---|---|---|---|---|
| Ramp native approvals | Existing procurement/expense routing; medium | Multiple Beta and shared delegates; assignment is not exclusive authority | Native policy administrators/eligible users; Plus delegation | Licenses, requests/steps, activity review, people |
| Power Automate individuals | Explicit-person cross-system approval; medium | Everyone/First/custom differ; native response and tool rights required | Authorized maker/connections distinct from respondents | Flow/connector licenses, runs/actions, waits and operations |
| Power Automate groups | Team representation, not every member; medium | One represents group; overlapping membership and notification limits | Mail-enabled group owners/members | Flows, group maintenance and exception notices |
| Enterprise actor-verification layer | Explicit distinct-human/role policy; high | Depends on trusted audit; missing evidence stops automation | Enterprise identity/business mappings, not LLM adjudication | Audit/readback, case verification, manual checks |

Do not confuse distinct humans with checkbox counts or approval wait with model latency. `official_list_price=null`; no uniform price, savings or completion SLA was verified.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/approval-quorum-actual-human-actors/architecture.en.svg)

Synthetic cases cover direct/group duplicates, shared delegates, overlapping groups, another eligible person approving a randomly owned task, assignment without approval, delegation changes while pending, revision changes and absent Teams notifications. Verify evidence routing only; issue no actual approvals.

An authorized pilot could measure missing actor/role evidence, incorrect release, review time and native-outcome/execution differences. All current numerators, denominators, rates, latency and savings are `null / not_measured`. The `volume * (primary + operations)` budget is planning; checking study stages creates no real approval.

## 6. Launch checklist and official evidence

- [ ] Define group representation/slots versus distinct actual humans and roles.
- [ ] Verify Beta/Alpha/Plus, licensing, group types, step compatibility and notifications.
- [ ] Bind revision, amount/currency, supplier and policy; recheck after changes.
- [ ] Record trusted actor/on-behalf-of provenance, not names, messages or model assertions.
- [ ] Test shared delegates, duplicates/overlapping groups, pending changes and duties separation.
- [ ] Never let the Agent modify policy, invent approval or acquire payment rights; escalate missing evidence.
- [ ] Retain native approval, enterprise policy and execution receipts separately; read unknown results.

Official bodies retrieved 2027-01-01 BJT:

1. [Ramp assignment and Require multiple counting](https://support.ramp.com/assign-approvers-in-workflows/)
2. [Power Automate group approvals](https://learn.microsoft.com/en-us/power-automate/group-approvals)
3. [Ramp Plus delegates: scope, pending and activity](https://support.ramp.com/delegate-approvers/)
4. [Power Automate all-assigned behavior](https://learn.microsoft.com/en-us/power-automate/all-assigned-must-approve)
5. [Ramp expense policy, duties and future-only changes](https://support.ramp.com/setting-up-expense-review-policies-for-transactions-and-reimbursements/)

AI-assisted research, `synthetic`, `independently_reproduced=false`. Not verified authorization, two-person-control effectiveness or legal compliance.
