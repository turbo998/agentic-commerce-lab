# Retail service handoff: a transfer request is not human engagement—who should answer now?

[中文](retail-service-human-queue-control-handoff-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Actual queues, conversation control and outstanding returns/order obligations, not handoff-as-completion. `synthetic`, business `not_measured`; no actual queues, tickets or refunds.

## 📌 Executive selection

**A transfer request, hub control, human engagement and commercial completion are four facts.** Ticket creation or “transferring you” text does not establish a human or settle an unknown refund.

Current Copilot Studio documentation scopes this to the standard harness. Without a connected hub, Escalate can be a simple message; real handling requires the hub, Transfer node and compatible client/adapter. Analytics marks Transfer-node sessions Escalated, not measured human engagement.[S1][S2]

Zendesk passControl immediately makes a target integration active and Agent Workspace tickets eligible for assignment, **not necessarily answered by a person**. Control status is signaling, not API permission isolation; applications must honor ownership despite receiving standby events.[S3][S4]

## 🎯 Q&A: avoid unattended queues and simultaneous bot/human actions

### Q1: Does one Copilot Escalate/Transfer node complete the handoff?

Not necessarily. Unlinked Escalate can only provide contact instructions. Agents created in Copilot Studio versus Dynamics Customer Service have different default Transfer configuration. Generic hubs need programmable APIs/SDKs and an adapter; the current documented handoff path is Direct Line, not automatic support for every channel.[S1][S2]

Full history and merged topic variables can transfer, including latest same-name variables. Distinguish summaries, utterances, verified facts and pending business references. “Refund recorded successful” in an AI note is not a native receipt. Minimize upstream sensitive context rather than promise automatic privacy from a node.

### Q2: Can offerControl wait until Agent Workspace accepts for a two-phase human handoff?

**Protocol possibility is not product support.** Zendesk supports offer/accept between custom integrations, but its own systems do not use it; Agent Workspace will not accept that offer. Use documented passControl and obtain separate assignment/human-engagement evidence.[S3]

One integration is active, but standby/non-switchboard listeners can receive events. `deliverStandbyEvents=true` is not reply permission; follow current control. A `business` author alone is not universal proof of a human responder.[S3][S4]

### Q3: May timeout/no webhook trigger repeated next or automatic bot restoration?

Read the original conversation. Explicit-target passControl can return200 no-op without another webhook if already active. Idempotency for `next` depends on integration-scoped identity; repeated app-scoped next can move multiple hops. Use actual scopes, targets and readback, not fresh conversations.[S3]

Release clears active/pending assignment, with a default selected on the next interaction under then-current configuration; it is not immediate restoration of the previous bot. Neither handoff nor UI closure cancels running merchant work: retain original intents/unknown outcomes and [independently reconcile tool/business receipts](retail-voice-agent-function-vs-remote-mcp-execution-selection-faq.en.md).

## 🧭 Ownership, human engagement and outstanding obligations

[Handoff preflight](../reports/2026-12-31-commerce-peer/study.html#human-queue-control) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/human-queue-control/architecture.svg)

```mermaid
flowchart TD
    A["Customer requests human order-exception support"] --> B{"Actual handoff path configured?"}
    B -->|Message/ticket only| C["Explain actual async contact, not human engagement"]
    B -->|Copilot standard harness + hub| D["Verify client/adapter, queue and staff"]
    B -->|Zendesk Messaging| E["Supported passControl, not Workspace offer/accept"]
    D --> R["Read current owner and actual engagement"]
    E --> R
    R -->|Hub active, no human| Q["Truthful queue status; bot does not compete"]
    R -->|Human engagement proven| H["Continue with pending business references"]
    R -->|Failure/unknown/conflict| F["Owned recovery, no automatic commercial writes"]
```

```mermaid
flowchart LR
    U["Customer / service request"] --> B["Bot/agent"]
    B --> C["Handoff control adapter"]
    C --> M["Dynamics hub / Zendesk switchboard"]
    M --> Q["Queue / assignment / human evidence"]
    M --> O["Current control owner"]
    O --> D["One message dispatcher; no non-owner replies"]
    Q --> D
    B --> L["Durable original order/refund intent"]
    L --> H["Authorized native readback/recovery"]
    D --> U
    H --> U
```

```mermaid
sequenceDiagram
    participant U as Customer
    participant B as Bot/control adapter
    participant H as Engagement hub
    participant M as Merchant backend
    U->>B: Human please; refund still uncertain
    B->>M: Preserve/read original intent, no duplicate refund
    B->>H: Supported transfer, necessary context and pending refs
    H-->>B: Routing/control outcome, not necessarily a human
    B->>H: Original-conversation owner/assignment readback
    B-->>U: Accurate queue/failure status
    H-->>U: Verified human engages in the same conversation
    H->>M: Query original business references
    M-->>H: Actual order/refund outcome
    H-->>U: Proven facts; further actions separately approved
```

## 📊 Platform/path matrix

| Path | Fit/integration | Control/engagement boundary | TCO/readiness |
|---|---|---|---|
| Copilot Studio + Dynamics hub | Existing Microsoft service, actual harness/channel/Transfer | Escalated analytics is not human engagement; govern full context | Agent/hub/channel licenses, staff, client/integration [S1] |
| Copilot generic hub adapter | Programmable existing hub, custom Direct Line integration | Adapter owns bridging/context/available-staff routing | Bidirectional messages, mappings, retries/history/privacy [S2] |
| Zendesk Messaging switchboard | Agent Workspace/multiple bots | Signaled active is not permission; pass makes assignment eligible; no native offer/accept | Scope/idempotency, actual owner, queue, webhooks/licenses [S3][S4] |
| Async ticket/support link | Business accepts asynchronous handling | Explicitly async/owned, not live transfer or settled refund | Tickets, notifications, staffing and service commitments measured separately |

Explicit-target no-op produces no new event; repeated passes do not guarantee updating prior ticket custom-field metadata. Separate control changes from context/ticket updates.[S3]

## 🧪 Human engagement, duplicate replies and recovery cost

Measure actual engagement/wait, multilingual context, simultaneous replies, duplicate commercial actions and unowned exceptions. Use actual handoff/engagement facts, not Escalated-node analytics or ticket creation as universal successes.

`C = agent + hub/staff licensing + channels + adapters/events/persistence + queues + context governance + unknown-business recovery`. One fewer bot message is not a measured saved refund or staff hour.

| Data | Status/provenance |
|---|---|
| Actual engagement/wait/P95, duplicate replies/refunds/orders and TCO | not_measured / JSON null |
| Local preflight | Synthetic application states, not native enums, hub or production authorization |
| Numeric official_list_price / SLA / success rankings | Unverified / not provided |

[Seven cards](../reports/2026-12-31-commerce-peer/human-queue-control/index.en.html) preserve missing data. The lab separates unknown owner, pending bot, queued hub, confirmed human, released control and business uncertainty. Dropdown choices are not real staff evidence.

**Capability watch**: current standard-harness and Zendesk component-support boundaries; schema existence does not establish component support or same-day release. Account/channel enablement and popularity unverified.

## 🛠️ Production checklist

- [ ] Separate escalation text, request, hub control, queue, human engagement and business completion.
- [ ] Validate actual harness/channel/client/adapter and staffed hub.
- [ ] Use supported Zendesk-system flows, not Workspace offer/accept.
- [ ] Read native conversation ownership; standby listeners do not compete.
- [ ] Keep signaling separate from API/business authority; enforce one reply owner.
- [ ] Match scope/target retry semantics, including no-op without a webhook.
- [ ] Correlate request generations/current owner/engagement before reacting to late failures.
- [ ] Treat release using native subsequent-assignment rules, not old-bot assumptions.
- [ ] Do not equate business authors/tickets/Escalated metrics with human engagement.
- [ ] Persist original commercial requests/results; handoff does not cancel/repeat them.
- [ ] Carry sourced/timed necessary context, not summaries as native receipts.
- [ ] Own failed/unavailable/timeout cases with truthful customer status and measured outcomes.

### Official sources

- [S1 · Copilot handoff, standard harness and Escalated semantics](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-hand-off)
- [S2 · Generic hub adapter/Direct Line](https://learn.microsoft.com/en-us/microsoft-copilot-studio/configure-generic-handoff)
- [S3 · Zendesk switchboard support/idempotency/release](https://developer.zendesk.com/documentation/conversations/messaging-platform/programmable-conversations/switchboard/)
- [S4 · Routing, active integration and standby delivery](https://developer.zendesk.com/documentation/conversations/messaging-platform/programmable-conversations/receiving-messages/)

Original AI-assisted study, not real human engagement, privilege escalation or refunds.
