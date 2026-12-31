# Renewal-event agents: the event's employee name is not the tool's execution identity

[中文](saas-renewal-agent-event-runtime-principal-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic` architecture only. No trigger, shared agent, identity grant, CRM quote, subscription or payment was created. Commercial KPIs and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business workflow**: A contract-expiry event arrives from a business system. An agent reads the customer's contract/CRM account, proposes a renewal quote, obtains the authorized account owner's approval, then hands a narrowly scoped change to billing. The **event subject**, **trigger connection**, **runtime/tool principal**, **human approver** and **billing customer** must not collapse into one identity.

A concrete platform distinction:

- **Copilot Studio standard harness** event connectors authenticate with the maker's credentials. A payload naming a salesperson does not run as that person.[1]
- **Microsoft Copilot harness** has a separate autonomous-sharing path using recipients' connections; the sharing feature is explicitly **preview** and requires personal setup.[2][3]
- **Foundry toolbox** separates agent-to-toolbox authentication from downstream user/service authentication. A managed/agent identity is not automatically user delegation.[4][5]
- **Agentforce Agent API** explicitly selects agent-assigned versus token-associated user with `bypassUser`; even `false` can represent an integration user, not the employee named in the message.[6][7]

Choose the supported principal model before the low-code/pro-code interface. Do not promise universal end-user delegation or blanket autonomous renewal authority.

**Update/availability note**: The Microsoft Copilot trigger guide's metadata was updated December 29, 2026 UTC, and sharing guidance December 21 UTC. Foundry's cited toolbox guides were updated December 16 UTC. These are documentation updates, not same-day releases or production eligibility tests. Validate the actual harness, tenant, channel, licenses, preview features and tool support.

## 2. Business and architect Q&A

### Q1: Do the two Copilot Studio trigger guides contradict each other?

They describe different harnesses. The standard-harness guide limits trigger connections to maker authentication. Its overview says an autonomous action requiring interactive user authentication cannot simply continue without that input.[1][8]

The Microsoft Copilot harness guide instead distinguishes **Activate for myself** using maker credentials from **Share with others** using recipients' configured credentials. The separate sharing page marks autonomous sharing preview, requires every dependent connection, and says workflows used as tools in this preview accept only end-user credentials—not maker-only workflow credentials.[2][3]

For renewal preparation, identify whether this is an account manager's personal helper or a centrally operated service. Do not copy a standard-harness workaround into the other experience or broaden connection permissions just to eliminate a consent interruption.

Conversation state is another boundary: the current Microsoft Copilot guide defaults new triggers to **Same session**, with one conversation per such trigger. Independent customer renewals should not rely on residual conversational memory as their commercial record. Use the supported new-chat option when appropriate and a separate tenant/account/renewal operation ledger.[2]

### Q2: Does Foundry agent identity or a tool's approval flag solve execution authority?

No. Foundry connection `authType` determines whether a downstream tool sees an API key, project-managed identity, agent identity, OAuth-authorizing user or signed-in Entra user. OAuth passthrough requires the documented caller context, downstream consent/permissions and same-tenant conditions. Current hosted Agent Framework/LangGraph integrations forward that context; a hard-coded caller ID or prompt-supplied email is not delegation.[4][5]

The cited OpenAPI tool path does not support `oauth2` passthrough, even inside a toolbox. For a required per-user OAuth API, the documented alternative is a supported remote MCP connection. `AgentOnBehalfOfUser` is separately preview; not every tool/path supports every authentication model.[4]

Tool approval is also separate from billing authority. The hosted toolbox guide says `require_approval=always` is metadata the **runtime must enforce before every call**; the MCP endpoint itself does not block `tools/call` based on that setting. A prompt instruction alone is not enforcement.[5] Keep a server-side renewal/business gate even when a tool confirmation UI exists.

### Q3: What does Agentforce's event/session identity mean for a renewal?

Agent API `bypassUser=true` uses the agent-assigned user; `false` uses the user associated with the API token. The onboarding example uses client credentials with a configured Run As user. An account-owner email in variables does not turn that integration token into the account owner's authority.[6][7]

The current Agent API guide excludes agents of type **Agentforce (Default)** and requires an activated agent plus appropriate external-client-app setup. Do not assume every active chat agent supports this API.[7]

Salesforce platform events can invoke agents via Flow/Apex; successful publish means the event reached the Event Bus, not that billing or another subscriber completed the renewal. Replays are possible, so subscriber operations must be idempotent and correlated to the actual renewal.[9]

Across all paths, the agent proposes account-specific terms. The commercial backend validates tenant/account/subscription, contract version, quote validity, amount/currency, effective date and authorized approver. A stale/duplicate event or expired approval must not create another quote, change a subscription or collect funds.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Contract-expiry event] --> B{Operating model}
    B -->|Personal or shared Microsoft agent| C[Verify actual harness and recipient connections]
    B -->|Central service| D[Explicit least-privilege service principal and record scope]
    B -->|Foundry per-user workflow| E[Supported connection and caller-context delegation]
    B -->|Agentforce API| F[Explicit token-user or agent-user mode]
    C --> G[Read scoped contract and propose renewal]
    D --> G
    E --> G
    F --> G
    G --> H[Authorized human approves exact quote]
    H --> I[Separate billing operation and business receipts]
```

```mermaid
flowchart LR
    V[Business event and record references] --> A[Agent renewal preparation]
    A --> C[Control plane<br/>Harness Principal Tenant Account Contract Approval]
    C --> M[Copilot Studio<br/>Maker or recipient connection model]
    C --> F[Foundry toolbox<br/>Agent boundary and downstream identity]
    C --> S[Agentforce<br/>Session principal Flow or Apex]
    M --> D[Data plane<br/>Contract CRM Quote Approval record]
    F --> D
    S --> D
    D --> B[Controlled billing adapter]
    B --> R[Applied subscription Invoice Payment receipts]
    R --> L[Renewal ledger and exception owner]
    L --> C
```

```mermaid
sequenceDiagram
    participant E as Event source
    participant A as Renewal agent
    participant C as Commercial control
    participant R as Contract and CRM
    participant U as Authorized owner
    participant B as Billing
    E->>C: Contract event with original operation reference
    C->>C: Deduplicate and validate tenant/account scope
    C->>A: Bounded preparation under explicit principal
    A->>R: Read permitted contract and current quote facts
    A-->>U: Renewal proposal and unresolved conditions
    U->>C: Approve exact terms and effective date
    C->>C: Recheck current approval and billing authority
    C->>B: One associated approved operation
    C->>B: Read applied change invoice and payment outcome
    C-->>U: Business result or reconciliation pending
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Copilot standard harness + CRM backend | Existing structured internal flow; maker-scoped events | Maker trigger is not event employee; actions needing sign-in interrupt autonomy | D365/Power Platform connections and policies; retain actual backend scope | Trigger payloads, agent/flow execution, connectors and review |
| Microsoft Copilot harness autonomous sharing | User-operated multi-step renewal preparation | Preview; recipients must connect all dependencies; workflow credential limits | Harness/channel/recipient setup and hosted-environment usage | Copilot Credits, per-user connection support, repeated runs and business review |
| Foundry + Agent Framework/LangGraph toolbox | Pro-code multi-system preparation with explicit actor model | Two authentication boundaries; OpenAPI OAuth limit; runtime approval enforcement | Supported hosting integration, per-tool connection and downstream rights | Models, hosting/tool calls, identity lifecycle, durable state and operations |
| Agentforce + Flow/Apex/Agent API | Existing Salesforce CRM/event estate | Agent/token user choice explicit; publish is not downstream completion; duplicate events | Activated eligible agent, external app and actual record permissions | Agent/API/event contract units, CRM integration, replay handling and finance review |
| Separate billing execution service | Required monetary/contract commitment boundary | No arbitrary trigger/prompt can bypass quote/approval/current-state checks | Existing billing authority and auditable business receipts | Adapter development, reconciliation, exceptions and collection operation |

No numerical vendor fee or uniform USD/renewal was verified. One platform's successful tool call is not a comparable denominator for a completed paid renewal.

## 5. Measurement plan and visual study

Planned cases: maker versus event owner; shared recipient missing a connection; same-session events for different accounts; delegated call with missing context; Agentforce token-user versus agent-user; replayed event; and billing timeout after approval.

| Measure | Value | Evidence class |
|---|---|---|
| Correct principal/account scope and approval binding | `null` | `not_measured` |
| Paid renewals, preparation time, P95 | `null` | `not_measured` |
| Unified per-renewal platform price | Unverified | Not `official_list_price` |
| Event/identity scenarios and budgets | Architectural | `synthetic` |

`C_renewal = trigger/runtime + model/tools + connection/identity operation + approval + billing reconciliation`. Record event received, prepared quote, approved quote, applied change, invoice and collected payment separately.

[Interactive H5](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/renewal-event-execution-principal/index.en.html). No evidence toggle creates delegation or financial permission.

## 6. Commercial launch checklist

- [ ] Identify actual harness, trigger connection and downstream tool principal.
- [ ] Keep event subject, runtime identity, approver and billing customer distinct.
- [ ] Validate personal-helper versus centrally operated service scope.
- [ ] Verify autonomous-sharing preview dependencies and recipient setup.
- [ ] Do not use shared conversation memory as the renewal ledger.
- [ ] Use supported Foundry caller-context/connection combinations and tenant boundaries.
- [ ] Enforce tool approval in the runtime and business approval in the backend.
- [ ] Set Agentforce user mode deliberately; a token user may be an integration user.
- [ ] Validate agent type/API eligibility and event replay behavior.
- [ ] Bind current quote/contract, amount, date and authorized approver.
- [ ] Reconcile original billing attempts before replaying or charging again.
- [ ] Verify applied changes, invoices/payment and customer communication separately.

### Official evidence

1. [Copilot standard-harness event trigger](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-trigger-event)
2. [Microsoft Copilot harness triggers and run context](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-add-event-trigger)
3. [Microsoft Copilot autonomous sharing, preview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-share-agent)
4. [Foundry toolbox authentication and tool limitations](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/tool-authentication)
5. [Foundry hosted toolbox context and runtime approval](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/use-toolbox-hosted-agent)
6. [Agentforce explicit session user mode](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-api-examples.html)
7. [Agentforce Agent API onboarding and agent-type limitation](https://developer.salesforce.com/docs/ai/agentforce/guide/agent-api-get-started.html)
8. [Copilot standard-harness event overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-triggers-about)
9. [Agentforce platform events and downstream/replay boundaries](https://developer.salesforce.com/docs/ai/agentforce/guide/platform-events.html)

AI-assisted synthesis. No identity, approval or renewal path was executed. Platform, identity and billing owners must validate the deployed path; feature names do not establish commercial delegation.
