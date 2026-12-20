# Commercial human approval: durable resumption and orchestration selection

**Language**: English | [中文](commercial-human-approval-durable-orchestration-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round27  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/durable-approval/index.en.html)  
**Evidence**: Official runtimes + synthetic approval; execution/payments/latency/TCO `not_measured`.

## ① 📌 Conclusions

**Pause/resume is not valid approval, and timeout is not stopped payment.** Bind decisions to requests/roles/quotes/scopes/expiry.

- LangGraph requires durable checkpointers/same thread; interrupted nodes restart before the interrupt.[S1]
- Copilot native gates and agent-flow async have distinct harness/channel contracts.[S2][S3]
- Durable Functions/Task supports long event/timer waits; applications validate decisions/instances.[S4]
- SK orchestration is experimental; timeout/cancel does not stop all work.[S5]

**Capability watch**: LangGraph≥1.2.12 typed versus dictionary response schemas differ. Copilot new-infrastructure async extends normal two-minute flows with channel limits.[S1][S3]

## ② 🎯 Q&A

### Q1: Why persist an approval snapshot after “yes”?

Replies can target old requests while quotes/accounts/contracts change. Persist request/quote/scope/role/expiry/decision and correlate the correct instance.

Synthetic q1 approved/current q2 is not automatic q2 approval. Revalidate permitted standing-scope changes; reject/reconfirm expired/out-of-scope decisions. Business services verify authorization, not LLM chat interpretation.

### Q2: Do interrupts/typed forms guarantee no duplicate charges?

No. Resumption reruns pre-interrupt node code; move/idempotently isolate financial side effects and use durable storage.[S1]

Typed schema validation differs from JSON Schema dictionaries, which are exposed but not validated. Pydantic coercion is not identity/role/currency/scope verification.[S1]

Copilot designed gates differ from agent-requested help; permitted policy automation is not fabricated buyer consent.[S2]

### Q3: Can completed/timeout responses safely trigger a retry?

No. Unsupported Copilot async environments can report “flow completed” while background work continues. Teams callbacks are supported; Microsoft Copilot/telephony are not, other channels untested.[S3]

SK timeout leaves invocation running; cancel stops future messages, not current agents/runtime.[S5] Read original payments before any retry.

Durable timer expiry closes/rejects per policy; late approvals cannot reopen terminal requests. Pause does not hold prices/stock or eliminate hosting costs.

## ③ 🧭 Architecture

Choose channels/persistence.

```mermaid
flowchart TD
    A["Commercial approval"] --> B{"Runtime"}
    B -->|Custom graph| C["Durable LangGraph checkpoints"]
    B -->|Copilot| D["Native gates/async channel contracts"]
    B -->|Long events/deadlines| E["Durable Functions/Task"]
    B -->|SK orchestration| F["Experimental lifecycle/callback"]
    C --> G["Snapshots/auth/idempotent transactions"]
    D --> G
    E --> G
    F --> G
```

Separate UI, state and funds.

```mermaid
flowchart LR
    Q["Original quote/request"] --> A["Durable snapshot"]
    A --> U["Controlled reviewer UI"]
    U --> V["Identity/role/request/expiry"]
    V --> S["Resume/deduplicate"]
    S --> R["Current quote/stock/account/scope"]
    R --> T["Idempotent transaction gates"]
    T --> P["PSP/ERP original objects"]
    P --> L["Funds/order ledger"]
```

Rejected/expired decisions do not pay.

```mermaid
sequenceDiagram
    participant Agent
    participant State
    participant Reviewer
    participant Gate
    participant PSP
    Agent->>State: Original request/quote/scope
    State->>Reviewer: Authorized review/expiry
    Reviewer-->>State: Correlated decision
    State->>Gate: Resume instance, not payment
    Gate->>Gate: Identity/expiry/quote/original transaction
    alt Rejected/expired/out-of-scope/unknown
        Gate-->>Agent: No execution; reason/new approval
    else Valid
        Gate->>PSP: Bounded idempotent operation
        PSP-->>Gate: Actual original status
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| LangGraph | Custom commerce graphs | Checkpoint/thread/UI/service | Node restarts; schema not auth | Hosting/DB/tools/models/review |
| Copilot native HITL | Specified Copilot harness | Gates/Teams/Outlook/review | Harness-specific/design versus judgment | License/channel/runtime |
| Agent-flow async | New infra/supported channels | Trigger/settings/callback/state | Two-minute baseline not all paths; channel limits | Flows/background/review |
| Durable | Long events/approval | Instance/auth/timer/transactions | Persistence not money authority; late events | Runtime/storage/scheduler |
| SK orchestration | Supported custom agents | Runtime/callback/business persistence | Experimental; timeout/cancel limits | Models/tools/runtime/DB |

All costs unmeasured. Message callbacks are not durable approval ledgers.

## ⑤ 🧪 Synthetic snapshot/cost

Approved q1/current q2/yes resumes the runtime but doesn't prove payment conditions. Revalidate scope; expired/outside decisions need new approval.

```text
Execution = authorized decision/request/scope + current checks + nonterminal + idempotency
UI timeout/runtime cancel != PSP void/refund
TCO = platform/hosting/DB + models/tools + review/recovery
Pause costs verified independently
```

[Cards](../reports/2026-12-20-commerce-selection/durable-approval/index.en.html) contain no actual approval/restart/payment/p95 tests or exactly-once claims.

## ⑥ 🛠️ Checklist

- [ ] Request/quote/scope/roles/expiry binding.
- [ ] Durable production storage/correct instance.
- [ ] No unauthorized pre-interrupt side effects.
- [ ] Schema/display/coercion/domain checks distinct.
- [ ] Actual decisions, not LLM consent.
- [ ] Harness/flow/channel contracts verified.
- [ ] Late/duplicate/terminal decisions handled.
- [ ] Revalidate prices/stock/accounts/scopes.
- [ ] Timeout/cancel/PSP lifecycle distinct.
- [ ] Unknown money: readback before retry.
- [ ] No zero-cost pause assumptions.
- [ ] Experimental/version/production claims scoped.

**Official sources, retrieved December21,2026 BJT**

- [S1 Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts).
- [S2 Native HITL](https://learn.microsoft.com/microsoft-copilot-studio/guidance/workflows-human-in-the-loop), specified harness.
- [S3 Async](https://learn.microsoft.com/microsoft-copilot-studio/flow-asynchronous-response).
- [S4 Durable interaction](https://learn.microsoft.com/azure/durable-task/common/durable-task-human-interaction), distinct pivots.
- [S5 SK](https://learn.microsoft.com/semantic-kernel/frameworks/agent/agent-orchestration/advanced-topics), experimental.

AI-assisted architecture, not execution/security/payment certification. Verify versions/licenses/[Azure costs](https://azure.microsoft.com/pricing/calculator/).
