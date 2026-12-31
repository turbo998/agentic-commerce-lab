# One Copilot Studio brand: should customer voice/chat and procurement-file agents use the same runtime?

[中文](commerce-customer-conversation-harness-runtime-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Retail/SaaS service and procurement runtime architecture. `synthetic`, business `not_measured`; no actual agents, private knowledge, phones or tenant validation.

## 📌 Executive selection

**Choose journey, channel/identity and harness—not merely low-code versus code.** Microsoft Copilot, Customer Conversation and standard runtimes differ in context, tools, orchestration and consumption.[S1]

Evaluate Customer Conversation/Customer Assist for customer voice/chat and specialist escalation, Microsoft Copilot for longer file-heavy/multi-output work, and preserve/evaluate standard for bounded established journeys. **External publishing alone does not uniquely select Customer Conversation, and new is not mandatory migration.**[S1]–[S3]

Customer Conversation **Voice does not support end-user sign-in**; knowledge requiring end-user credentials is Chat-only. Caller authentication does not automatically delegate private-source permissions.[S2]

## 🎯 Q&A: actual journeys, not newest-runtime assumptions

### Q1: Can website service, telephone order lookup and procurement analysis share one configuration?

Not unchanged. Customer Conversation specializes in voice/chat with per-specialist escalation; only primary instructions can separately guide Voice/Chat. Private-source voice identity gaps require approved lookup, secure Chat or humans, not global-service credentials.[S2]

Microsoft Copilot handles longer tasks/files/outputs, native document editing, skills/memory and a task sandbox, with internal or external publishing. Sandboxing is not ERP/payment authority or external atomicity.[S1]

Standard still supports tools, flows/retries and bounded reasoning. “Not a focus” is not universal unsupported; stable service/routing can remain there.[S3]

### Q2: How does a billing/RMA sub-agent differ from a connected Foundry agent?

Customer Conversation sub-agents share primary configuration/deployment/ALM; connected agents retain independent configuration/ALM and reuse. Update/regression/identity/case boundaries are not automatically shared.[S2]

Carry stable business case/intent, explicit scopes and owners across agents. Memory/skills/delegation do not replace [commercial command admission/recovery](saas-renewal-multi-agent-case-ledger-outbox-selection-faq.en.md).

Prebuilt Escalate can target Teams Phone/email/Customer Engagement routes. Do not copy standard Transfer/Direct Line assumptions unchanged or call email handoff live human engagement.[S2]

### Q3: Can migration inherit standard pricing, free tests and guaranteed savings?

No. Customer Conversation authoring/testing/evaluation can consume credits. Recheck each runtime; do not generalize the [standard reasoning estimator/USL rules](saas-service-agent-reasoning-credits-license-context-selection-faq.en.md).[S1][S2]

Choose task weight/context/tools/channels/governance. A larger runtime can overwork simple journeys, increasing latency/consumption; measure outcomes. Migration is rearchitecture and journey regression, not mechanical topic conversion.[S3]

Documentation scope differs: S3 calls reasoning models exclusive to Microsoft Copilot, while S4 describes standard-harness reasoning meters/examples. [Preserve the gap](../reports/2026-12-31-commerce-peer/customer-runtime-selection/capability-evidence.json), not universal model availability/unavailability or account enablement claims.

## 🧭 Journey→runtime→identity/tools→actual outcomes

[Interactive runtime cases](../reports/2026-12-31-commerce-peer/study.html#customer-runtime-selection) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/customer-runtime-selection/architecture.svg)

```mermaid
flowchart TD
    A["Retail/SaaS service or procurement"] --> B{"Core journey?"}
    B -->|Customer voice/chat and human escalation| C["Evaluate Customer Conversation"]
    B -->|Long tasks/files/multiple outputs| M["Evaluate Microsoft Copilot"]
    B -->|Bounded/established channels| S["Evaluate/preserve standard"]
    C --> V{"Voice requires end-user-credential knowledge?"}
    V -->|Yes| H["Unsupported sign-in path; approved lookup/Chat/human"]
    V -->|No or suitable Chat| G["Verify identity/data/tools/channel"]
    M --> G
    S --> G
    G --> R["Runtime-specific billing/governance and regression"]
    R --> P["Native commercial backend and receipts"]
```

```mermaid
flowchart LR
    U["Chat / Voice / procurement user"] --> R["Journey/runtime selection"]
    R --> C["Customer Assist primary"]
    C --> S["Sub-agents: shared deployment/ALM"]
    C --> X["Connected agents: independent ALM"]
    R --> M["Microsoft Copilot / standard path"]
    S --> A["Actual data/tool/commercial authority"]
    X --> A
    M --> A
    A --> E["ERP/CRM/orders/payment state"]
    E --> F["Proven outcomes and human recovery"]
```

```mermaid
sequenceDiagram
    participant O as Architecture/business owner
    participant A as Runtime/agent
    participant B as Knowledge/business backend
    O->>A: Journey, channel, identity, data and authority scope
    A->>A: Verify harness capability, not brand inheritance
    A->>B: Supported identity and minimum scope
    alt Voice lacks required end-user sign-in
        A-->>O: Capability gap; approved Chat/lookup/handoff
    else Actual path supported
        B-->>A: Evidence or controlled execution result
        A-->>O: Regress core journeys and exceptions
    end
    A-->>O: Runtime-specific actual consumption/deployment evidence
```

## 📊 Runtime/implementation matrix

| Path | Fit | Verify | Migration/TCO |
|---|---|---|---|
| Customer Conversation | Website/phone support, specialist escalation | No Voice end-user sign-in; knowledge credentials and actual targets | Authoring/tests/evaluation can consume; channels/service/governance extra [S2] |
| Microsoft Copilot | Longer reasoning/file/multi-output coordination | Actual internal/external channels; sandbox/skills are not commercial authority | Justify complexity, no assumed cheaper runtime [S1][S3] |
| Standard | Established channels, explicit topics/stable tools | Flows/tools/bounded reasoning remain; verify gaps | No forced migration; dedicated licensing [S3][S4] |
| Connected professional backend | Independent reusable services/agents | ALM, identity/tools, case/versions/receipts | Interface/runtime/model/operation remain |

Runtime, model, channel, identity and financial control are separate choices.

## 🧪 Validation and cost

Compare common correctly completed journeys, scopes, actual human engagement, output fidelity, uncertainty and cost. RMA advice, creation and refund completion are different facts.

`C = author/test/evaluate/run consumption + models/tools/knowledge + channels/service + integration/ALM + regression/recovery`. Do not price only generated replies or reuse standard units globally.

| Data | Status/provenance |
|---|---|
| Account channels/model picker/identity/billing | Not executed / not_measured |
| Resolution/conversion/P95/access errors/cost/savings | not_measured / JSON null |
| Runtime/sub-agent/voice boundaries | Official texts, not account/SLA validation |
| Numeric official_list_price / best-runtime ranking | Unverified / not provided |

[Seven cards](../reports/2026-12-31-commerce-peer/customer-runtime-selection/index.en.html) and cases exercise scope inferences only, no agent/phone creation. Public docs do not establish tenant/region/GA/entitlement coverage.

**Capability watch**: current three-runtime architecture, Customer Assist identity and ALM. Page dates are not launch dates; model-scope discrepancy and popularity remain unverified.

## 🛠️ Production checklist

- [ ] Select by actual journey/task weight/channel, not internal/external alone.
- [ ] Do not turn standard's not-focus into prohibition or mandate migration.
- [ ] Handle Voice identity gaps without global credential fallbacks.
- [ ] Separate caller authentication, knowledge delegation, tool scope and approval.
- [ ] Verify primary Voice/Chat guidance and specialist escalation.
- [ ] Govern shared sub-agent versus independent connected-agent ALM.
- [ ] Keep case/intent/idempotency outside memory/orchestration assumptions.
- [ ] Do not port standard handoff/billing code mechanically.
- [ ] Account for authoring/testing/evaluation/run consumption and conditions.
- [ ] Sandbox is not financial authority or an external transaction.
- [ ] Preserve documentation gaps and validate actual models/channels in an authorized account.
- [ ] Migration completes when real core/exception journeys work.

### Official sources

- [S1 · Three harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [S2 · Customer Assist/Customer Conversation](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/overview-customer-conversation)
- [S3 · Selection/migration/task-weight guidance](https://learn.microsoft.com/en-us/microsoft-copilot-studio/guidance/choose-harness)
- [S4 · Standard reasoning rates/examples](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)

Original AI-assisted study, not deployment, phone calls, access authority or provider performance.
