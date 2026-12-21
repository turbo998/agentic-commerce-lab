# B2B order-status agents: Copilot Studio, Agentforce or LangGraph?

**Language**: English | [中文](b2b-order-status-agent-end-user-permissions-selection-faq.md)  
**Shift**: December21,2026 · Round13  
[H5](../reports/2026-12-21-commerce-selection/order-status-auth/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/order-status-auth/index.en.html)

## ① 📌 Conclusions

**Talking to an agent, a Connected connector and a backend that can find an order do not independently establish customer access.** Trusted identity must map to business account/role/order/field permissions. Models explain only authorized data.

| Existing foundation | Preferred path | Responsibility |
|---|---|---|
| Microsoft/Power Platform/D365 | Copilot Studio + supported user-auth tools/channel | Client-to-agent, tool identity and OMS permissions separately |
| Salesforce customer service/orders | Agentforce service agent/private Action | Verified customer context; agent execution identity is not customer identity |
| Own identity/cross-system orchestration | LangGraph + explicit deployment/AuthN/AuthZ | User authentication/resource/OMS authorization and operations |

Read-only status, not address changes, cancellations, refunds or payments. No real orders; accuracy/leakage/latency/actual costs `not_measured`.

## ② 🎯 Q&A

### Q1: Why does connecting Copilot Studio to ERP not settle user access?

Connections distinguish author from user authentication. Use appropriate user identity/authorization for user-specific data. Connected establishes a usable connection, not access to every record. Tool user auth supports channels such as Custom Website/Teams, not Demo Website; custom canvases also implement connection popups and continuation.[S1][S2]

Admins can control maker/end-user credentials. Both are selectable by default; enforcing end-user-only affects tools across the environment/group and can break unattended triggers that lack live user authentication.[S3] Neither use maker/admin credentials for every external customer nor change an environment policy without impact review.

Approved service identities still require trusted customer/business/order ACLs in the backend. “Only show their orders” in a prompt is not authorization.

### Q2: Does Agentforce inherently run as the external customer?

Not universally. Employee-facing Actions use the initiating user; service-agent Actions use the agent identity. Service Actions must additionally verify and scope the end customer.[S4]

The official order example takes `VerifiedCustomerId` from controlled context—not user-controlled generic record IDs—then validates identity, scopes related records, matches the order number and enforces CRUD/FLS/sharing.[S4] B2B also requires actual company-role authorization; verified Contact does not grant every company order.

Authorized read-only status can execute without a redundant human approval per lookup. Sensitive/mutating extensions require separate scope and platform confirmation rules; they are outside this topic.

### Q3: Does a LangGraph deployment API key isolate customers? Does Copilot multitenant preview solve it?

No. LangSmith's custom-auth guide says the default generally sees the API-key owner, not individual end users. Resource authorization can constrain threads, but OMS/database tools must separately enforce trusted customer/business scope. Do not store secrets in graph state.[S5][S6]

These deployment docs apply to its cloud/self-hosted services, **not an isolated LangGraph OSS library automatically installing authentication in your server**. Own APIs, sessions/caches/retrieval, queues and business access all need acceptance.

Copilot multitenant mode remains public preview with documented lack of **downstream end-user authentication**.[S7] Opening an agent cross-tenant does not establish delegated ERP access. Do not use the preview as a production shortcut where that delegation is required; choose a validated channel/deployment/identity design.

## ③ 🧭 Architecture

Select by system/customer identity/supported channel, not a successful chat demo.

```mermaid
flowchart TD
    A["B2B order-status service"] --> B{"Identity/business foundation"}
    B -->|Power Platform/D365| C["Copilot user-auth tools/supported channel"]
    B -->|Salesforce service| D["Agentforce private Action/verified customer"]
    B -->|Custom cross-system| E["LangGraph service/AuthN/AuthZ"]
    C --> F["Trusted customer→business role→order/fields"]
    D --> F
    E --> F
    F --> G["Authorized OMS/logistics fields"]
    G --> H["Explain state/time/limitations"]
```

Model-generated customer IDs do not authorize access.

```mermaid
flowchart LR
    U["Customer client/identity"] --> I["Authentication/trusted business mapping"]
    I --> A["Session/resource authorization"]
    A --> P["Tool/order ACL/field scope"]
    P --> O["Original ERP/OMS/logistics"]
    O --> M["Minimal authorized result/source time"]
    M --> L["Status answer"]
    P --> H["Denied/connection failure→explicit recovery/human"]
```

Accept login, connection, resources and business reads separately.

```mermaid
sequenceDiagram
    participant Buyer
    participant Agent
    participant Identity as Trusted identity control
    participant Tool as Order tool
    participant OMS
    Buyer->>Agent: Query order reference
    Agent->>Identity: Authenticated user/approved business role
    Identity-->>Tool: Controlled context, not chat identity claims
    Tool->>OMS: Scoped order/field lookup
    alt Unauthorized or connection unavailable
        OMS-->>Tool: Explicit denial/connection failure
        Tool-->>Buyer: No private order, recovery/human route
    else Authorized
        OMS-->>Tool: Current status/source time/visible fields
        Tool-->>Agent: Minimum necessary result
        Agent-->>Buyer: Truthful explanation, no changes/payment
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Authorization/operations boundary | TCO |
|---|---|---|---|---|
| Copilot Studio | Power Platform/D365/connectors | Channels/user connections/ERP tools/governance | Maker versus user/connection lifecycle/channel and preview limits | Credits/models/connectors/backend/environments/review |
| Agentforce | Salesforce service/orders | Verification/private Actions/Flow/Apex | Agent versus customer/controlled identity/records/FLS | License/action-or-conversation model/Flow/Apex/OMS |
| LangGraph + LangSmith deployment | Own IdP/cross-system flows | Custom AuthN/AuthZ/resources/tools/deployment | API key not user; resource authorization not OMS ACL | Deployment/model/data/observability/identity/on-call |
| OSS custom service | Full control | Gateway/server/queues/state/access stack | Orchestration library is not a full identity/tenant platform | Infrastructure/security maintenance/models/storage/recovery |

Billing denominators differ: one Action is not necessarily one resolved customer conversation. No unverified unit-price ranking.

## ⑤ 🧪 Business acceptance, cost and seven cards

```text
Plan: authorized business roles/other companies/field limits/expired connections/revocation
      /session switches/scoped caches; no real customer data or permission changes
TCO = platform/model + identity/connectors/OMS + sessions/retrieval/observability
    + implementation/policy maintenance + auth failures/handoffs/recovery
Denominator = authorized resolved conversations, not HTTP success or any model answer
Resolution, access-denial accuracy, p95, labor savings, actual fees: not_measured
```

Reading status is not sending email/changing an order. Distinguish access denial, connection failure and unknown source state without exposing unauthorized details.

[H5](../reports/2026-12-21-commerce-selection/order-status-auth/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/order-status-auth/index.en.html) cover maker identity, service-agent customer scope and API-key-owner-only deployments. Architecture readiness, not a security/model benchmark.

**Daily watch**: This shift verified the December16 maker-credential governance page and its unattended-execution impact. Multitenant documentation still marks preview/no downstream user auth.[S3][S7] Neither preview nor identity propagation is blanket GA/authorization/production security acceptance.

## ⑥ 🛠️ Launch checklist

- [ ] Fix read-only order/logistics scope; no hidden refunds/payment.
- [ ] Separate client/agent/tool/business-system identities.
- [ ] Map trusted identity to actual B2B role; distrust chat customer IDs.
- [ ] Enforce order/record/field permissions before model exposure.
- [ ] Test Copilot channel/SSO/popups/expiry/revocation.
- [ ] Review maker/user connections and environment-policy impact.
- [ ] Design unattended versus live-user workloads explicitly.
- [ ] Bind Agentforce service actions to controlled verified customer context.
- [ ] Enforce Flow/Apex CRUD/FLS/records under actual execution context.
- [ ] Implement service authentication/resource/OMS authorization separately.
- [ ] Keep credentials out of graph state/chat/raw model logs.
- [ ] Scope sessions/caches/retrieval/exports consistently.
- [ ] Give explicit minimal recovery for denied/failed/unknown states.
- [ ] Separate preview/production approval/real-data trials; none executed.

**Official sources, accessed December22 BJT**

- [S1 Copilot connections](https://learn.microsoft.com/microsoft-copilot-studio/authoring-connections), standard-harness scope.
- [S2 Tool user auth/channels](https://learn.microsoft.com/microsoft-copilot-studio/configure-enduser-authentication)
- [S3 Credential governance](https://learn.microsoft.com/microsoft-copilot-studio/configure-no-maker-authentication)
- [S4 Agentforce private Actions/order example](https://developer.salesforce.com/docs/platform/isvforce/guide/secure-agentforce-actions.html)
- [S5 LangSmith custom-auth scope](https://docs.langchain.com/langsmith/custom-auth)
- [S6 Authentication/resource authorization](https://docs.langchain.com/langsmith/auth)
- [S7 Copilot multitenant preview](https://learn.microsoft.com/microsoft-copilot-studio/multi-tenant-overview)

The official H5 Microsoft icon identifies reference order/fulfillment ERP Supply Chain Management, not Copilot/Agentforce. AI-assisted research, no actual customers.
