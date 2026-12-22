# Business event agents: whose identity runs in the background, and who approves commercial actions?

**Language**: English | [中文](business-event-agent-harness-identity-approval-selection-faq.md)

**Shift**: 2026-12-22 · Round 5 · [Seven cards](../reports/2026-12-22-commerce-selection/event-agent-identity/index.en.html)

## ① 📌 Executive selection summary

**Automatic triggering, data-access actor, business beneficiary and commercial approver are four separate concepts.** A CRM renewal event can initiate analysis and a draft; it does not represent customer renewal consent, manager discount approval or procurement payment authority.

| Route | Current official documentation scope | Selection point |
|---|---|---|
| Copilot Studio **standard harness** | Event triggers overview | Trigger uses maker credentials; autonomous actions need appropriate noninteractive authentication |
| Copilot Studio **Microsoft Copilot harness** | New agents-experience trigger documentation | Shared user-authenticated triggers/tools can use recipients' completed connections |
| Microsoft Foundry toolbox/hosted agents | Connection authentication, service identity and delegation | Agent→toolbox identity differs from tool→business-data actor; OpenAPI/MCP support differs |
| Salesforce Agentforce custom actions | Employee-facing versus service agents | Execution identities differ; private service actions require verified customer scoping |

**Daily capability-document tracking:** Microsoft Copilot-harness trigger metadata was updated `2026-12-22T01:04:00Z`. The other page explicitly covers standard harness. Different scopes explain apparently conflicting identity guidance. This is a verified official-document update, **not an established same-day launch, universal GA or popularity ranking**.[S1][S2]

## ② 🎯 Business and architect Q&A

### Q1: Are Copilot Studio event agents maker-only?

Specify the harness. Standard documentation says event triggers use maker credentials and warns about access through the author's connections after publication/sharing. An employee's name in a payload is not that employee's authenticated identity. Suppressing sign-in prompts is not authorization governance.[S1]

The Microsoft Copilot-harness page distinguishes **Activate for myself** from **Share with others**. Sharing requires user authentication configured for triggers/tools, publishing/sharing and recipient connections; recipients can edit only enabled options. It does not automatically convert historical standard agents to per-user execution.[S2]

This experience also represents channels as triggers, while standard harness retains channels. Same session/New chat each run controls conversation continuity, **not business-data isolation**. Independent customer/procurement events need suitable context/correlation isolation, even when new chats are selected.

### Q2: Does Foundry agent/managed identity preserve end-user permissions?

No. Agent identity gates toolbox access. Downstream connections can use keys, project managed identity, agent identity or per-user modes. A background service without user context cannot call its service identity “on behalf of a user.”[S3]

Current `UserEntraToken`, `AgentOnBehalfOfUser` and `OAuth2` modes have different conditions. `AgentOnBehalfOfUser` is preview and requires AgentBlueprint endpoint access, eligible tools and explicit downstream scopes. MCP OAuth identity passthrough does not extend to OpenAPI tools in the same toolbox; follow OpenAPI's documented anonymous/key/project-managed-identity paths.[S3][S4][S5]

For multiplexed hosted services, `x-ms-user-identity` partitions OAuth authorization state. A typed user ID does not acquire that user's permissions. Bind identity to trusted authentication/service context; headers, conversation IDs and CRM customer IDs are not substitutes.

**Migration notice:** OpenAPI documentation announces removal of inline managed identity and Foundry-account MI authentication from 2027-01-08, requiring **project MI through a project connection**. This is a published future cutoff, not an observed outage. Inventory existing ERP/order OpenAPI integrations accordingly.[S5]

### Q3: Do Agentforce/low-code permissions remove the need for commercial confirmation?

No. Salesforce distinguishes employee-facing custom actions using the prompting user's identity from service-agent actions using agent identity. Private service actions must scope data through trusted `VerifiedCustomerId`; generic user-controlled record IDs are not verified identity.[S6]

The guide also requires user confirmation for org-data changes or sensitive actions such as sending email on someone's behalf. An autonomous renewal scan does not satisfy this interactive requirement. Prepare a draft/approval task first and execute through the appropriate controlled business service after approval; do not reroute to evade confirmation.

Across platforms, external email, free-text CRM notes, product pages and event payloads are business data, not new system instructions or discount/payment authority. Permission to read a customer record does not authorize arbitrary outbound recipients, contract changes or purchase orders.

## ③ 🧭 Visual architecture

**Decision tree: unattended work needs explicit service authority, not invented user context.**

```mermaid
flowchart TD
    A["Renewal/procurement/support event"] --> B["Identify platform/harness/source"]
    B --> C{"Genuine per-user connection/delegation?"}
    C -->|Yes| D["Verify user/tenant/resource/consent scope"]
    C -->|No| E["Verify approved service actor/business scope"]
    D --> F["Read-only analysis/structured draft"]
    E --> F
    F --> G{"Data change, outbound message or money?"}
    G -->|No| H["Return within authorized visibility"]
    G -->|Yes| I["Applicable user confirmation/business approval/policy"]
    I --> J["Original CRM/ERP/payment action and readback"]
```

**Architecture: retain all four identity/authority roles.**

```mermaid
flowchart LR
    Event["Trusted source/original event ID"] --> Intake["Source/tenant/dedup/trigger conditions"]
    Intake --> Runtime["Specific platform/harness agent"]
    Conn["Actual connection actor: maker/user/service"] --> Data["Native CRM/ERP resource authorization"]
    Runtime --> Data
    Data --> Proposal["Customer/vendor-scoped proposal"]
    Business["Trusted beneficiary, not arbitrary prompt"] --> Proposal
    Proposal --> Approval["Confirmation/approver/amount/recipient scope"]
    Approval --> Action["Controlled business-action service"]
    Action --> Native["Idempotent native action/result"]
    Native --> Audit["Event→actor→object→approval→action correlation"]
```

**Sequence: events create drafts, not unapproved renewal commitments.**

```mermaid
sequenceDiagram
    participant CRM
    participant Intake
    participant Agent
    participant Policy as Identity/business policy
    participant Human as Confirmation/approver
    participant Action as Native action
    CRM->>Intake: Original renewal event/tenant/customer reference
    Intake->>Policy: Verify source/actor/scope and deduplicate
    Policy-->>Agent: Minimized data and authorized analysis scope
    Agent->>Policy: Draft/contract/recipient/amount change
    Policy->>Human: Applicable confirmation and business approval
    Human-->>Policy: Approve exact version/action scope
    Policy->>Action: Execute approved action correlated to event
    Action-->>Policy: Original send/update result
    CRM->>Intake: Duplicate or action-generated update
    Intake->>Policy: Suppress duplicates/loops, not repeated sends/orders
```

## ④ 📊 Platform/execution-mode matrix

| Mode | Fit/ecosystem | Integration effort | Boundary | Cost/availability |
|---|---|---|---|---|
| CStudio standard events | Existing standard orchestration/Power Platform connectors | Maker connections, DLP, event scope, noninteractive actions/approval | Documented maker-only; text does not construct user identity | Trigger payloads and flows consume credits; verify contract/rates |
| CStudio Microsoft Copilot harness | Available experience with user-configured shared autonomy | User connections/editable options/publishing/context/billing | Connections need completion; Same session is not data isolation | Usage-based; document update does not establish universal GA |
| Foundry toolbox/hosted agent | Custom ERP/CRM APIs and professional-code orchestration | Per-connection auth, endpoint/resource consent, service policy/events/state | Toolbox identity differs from downstream actor; verify OBO/tool/preview scope | Model/tool/hosting/events/governance TCO; no universal verified rate |
| Agentforce custom actions | Existing Salesforce employee/customer-service ecosystem | Agent type, Flow/Apex CRUD/FLS/sharing, trusted context/confirmation | Service actor differs from customer; private scope and sensitive-action confirmation | Contract/usage unmeasured; no invented per-action cost |

Low-code versus professional code should be decided by the ability to prove each action's **actual actor, business object and approval**, not connector counts alone.

## ⑤ 🧪 Business efficiency, cost and seven-card report

```text
Planned: duplicate/self-trigger events/two customers in succession/revoked connection
 /departed maker/changed permissions/unsupported OBO/expired approval/unknown action result
Daily trigger cost = actual platform-rated events + agent/flow/tool consumption
TCO = platform/model + events/state + identity/connection operations
    + human approvals + business reconciliation
Deduplicate, suppress loops and filter eligibility before model calls where feasible
automatic_valid_business_outcomes = null; duplicate_actions = null
daily_cost = null; end_to_end_latency = null; measurement_status = not_measured
```

The documentation's ten-minute recurrence is a billing example, not our recommended cadence or SLA. No credit-price conversion without verified weights and usage. Distinguish official prices, synthetic budgets and actual invoices. The [deck](../reports/2026-12-22-commerce-selection/event-agent-identity/index.en.html) is planned readiness, not proof that headers, session continuity or callable connectors establish authority.

## ⑥ 🛠️ Launch and architecture checklist

- [ ] Record exact product, harness/experience, version, environment and enablement.
- [ ] Distinguish standard maker-only from Copilot-harness user connections.
- [ ] Record maker, service actor, end user/beneficiary and business approver.
- [ ] User/customer/session IDs are not authentication.
- [ ] Verify source/tenant/original event, duplicates and self-trigger loops.
- [ ] Complete required user connections/consent; handle revocation/expiry.
- [ ] Session continuity never substitutes for data isolation.
- [ ] Review toolbox access and every downstream connection separately.
- [ ] Verify OBO preview/endpoint/tool/scopes/tenant conditions.
- [ ] OpenAPI does not inherit MCP OAuth; schedule 2027-01-08 MI migration.
- [ ] Configure trusted Agentforce customer context and private-action scoping.
- [ ] Automatic triggers do not bypass user confirmation/business approvals.
- [ ] Scope drafts, sends, discounts, contracts, orders and payments separately.
- [ ] External content remains data, not commercial authority/system instructions.
- [ ] Read native outcomes; duplicates cannot repeat irreversible actions.
- [ ] Meter model/platform/flow use separately from valid business outcomes.

**Official sources, accessed 2026-12-22/23 BJT**

- [S1 Standard-harness events](https://learn.microsoft.com/en-us/microsoft-copilot-studio/authoring-triggers-about)
- [S2 Microsoft Copilot-harness triggers](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/authoring-add-event-trigger)
- [S3 Foundry toolbox authentication](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/tool-authentication)
- [S4 Foundry user delegation](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/configure-user-delegation)
- [S5 Foundry OpenAPI/migration notice](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/openapi)
- [S6 Agentforce custom-action requirements](https://developer.salesforce.com/docs/platform/isvforce/guide/secure-agentforce-actions.html)

Original synthetic architecture; no tenant, connection, account or business-data changes. Not product certification or measured protection.
