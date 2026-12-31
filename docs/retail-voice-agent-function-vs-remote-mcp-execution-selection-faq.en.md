# Voice shopping and order-service agents: application functions or API-managed remote MCP?

[中文](retail-voice-agent-function-vs-remote-mcp-execution-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Fashion/accessory discovery, order service and authorized purchase; not a rewrite of legacy CCaaS/DTMF/voice-identity studies. `synthetic`, business `not_measured`; no voice-session, merchant-MCP, order or payment execution.

## 📌 Executive selection

**Choose execution ownership before approvals and success narration.** Narrow remote MCP fits governed catalog lookup. Private commercial writes default to application-owned functions or an equally governed merchant MCP adapter, not browser event observation masquerading as enforcement.

OpenAI Realtime functions are executed by the application returning `function_call_output`; remote MCP is executed by the API against a server. Azure Voice Live likewise separates application functions and service-managed MCP. **A function handler is not automatically an MCP enforcement point.**[S1][S2]

**Track three independent facts: response completion, tool completion and merchant order/payment outcomes.** OpenAI states `response.done` can precede MCP completion; wait for relevant calls before requesting a follow-up that uses their results. Technical completion still does not establish purchase/payment.[S1]

## 🎯 Q&A: turning spoken intent into precise, reconcilable commerce

### Q1: Does moving a governed ordering function into MCP preserve its checks automatically?

No. Function execution belongs to application code; remote MCP runs through the voice API. Logging a rejection after an `in_progress` event cannot undo a remote write.

Enforce merchant/buyer scope, exact goods/options, current quote/currency/total, tool/payload, authority and business intent at the actual backend. For third-party MCP, identify who owns credentials, revalidates policy and can prevent submission. Otherwise expose discovery only or hand off.

MCP servers do not automatically receive the entire conversation, but can see model-supplied arguments. `allowed_tools` does not itself provide customer data-export consent, minimization or business argument validation.[S1]

### Q2: Does one spoken “yes” authorize all later tools on that server?

No. Native protocol approval must match its request ID; commercial consent additionally matches actor, merchant, action, quote/total/currency, beneficiary and effectivity. Lookup approval is not order approval; old quote approval does not cover a new quote.

Voice Live documents default `require_approval=always`, plus `never`/per-tool modes; MCP requires API `2026-04-10` or later. Its voice sample reuses same-server/turn approval to reduce prompts: useful UX illustration, **not a universal purchase mandate**. Unlisted per-tool entries default to always in that guide.[S2]

Application functions lacking this MCP approval surface are not exempt from business authorization. Use governed merchant checkout for necessary authentication/payment confirmation. No card/CVV/OTP collection through the model or automatic compliance/liability guarantees.

### Q3: Which proves no order: completed speech, failed tool or interruption?

None alone. A completed response is a model fact. Tool success may carry business rejection/pending state, while transport failure can leave an unknown committed action.

Keep response/call identities and expected terminal sets, not decrement-only counters vulnerable to duplicates. Reconcile original business identities for order creation, exact quote and payment separately. Not-found does not establish definitive non-creation or justify a new-ID reorder.

Voice Live's sample marks results stale when the user interrupts a running MCP call rather than assuming rollback. Stopping audio, changing topics or closing UI is not cancellation; native cancellation/compensation needs separate state and authority.[S2]

## 🧭 Execution ownership, exact approvals and late receipts

[Event-by-event lab](../reports/2026-12-31-commerce-peer/voice-tools-lab.html) · [Study cases](../reports/2026-12-31-commerce-peer/study.html#voice-tool-execution) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/voice-tool-execution/architecture.svg)

```mermaid
flowchart TD
    A["Voice shopping/order service"] --> B{"Tool purpose and execution control?"}
    B -->|Narrow catalog lookup| R["Restricted MCP; verify data/cost scope and imported tools"]
    B -->|Private rules / order writes| F["Owned backend function or governed merchant MCP"]
    B -->|Insufficient identity/authority/capability| H["Authenticated checkout / owned review"]
    R --> P["Minimize arguments; native approval where required"]
    F --> P
    P --> C["Exact current business authority; execution-boundary recheck"]
    C --> L["Separate response, call, merchant and payment ledgers"]
    L --> D["Narrate proven status; reconcile uncertainty"]
```

```mermaid
flowchart LR
    U["Buyer / voice interface"] --> V["OpenAI Realtime / Azure Voice Live"]
    V -->|Function proposal| F["Application backend: authority and execution"]
    V -->|Remote MCP execution| M["Merchant MCP: equivalent commercial gate"]
    F --> O["Order / ERP + PSP authority"]
    M --> O
    V --> L["Response and call lifecycle"]
    O --> B["Native order/payment receipts"]
    L --> C["Durable intent, deduplication and recovery"]
    B --> C
    C --> U
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Application control
    participant V as Voice API / MCP dispatch
    participant M as Merchant adapter
    U->>A: Approve exact current quote/action
    V-->>A: MCP approval request if required
    A->>A: Match tool, payload, actor and current authority
    A->>V: Approve/reject exact request ID
    V->>M: Authorized merchant tool
    M->>M: Revalidate intent, idempotency and conditions before write
    V-->>A: response.done, possibly before tool completion
    A-->>U: Processing, not a payment claim
    M-->>V: Tool result / business reference
    V-->>A: Corresponding call terminal state
    A->>M: Reconcile original order and payment identities
    M-->>A: Exact quote, order and payment evidence separately
    A-->>U: Proven result or owned uncertainty recovery
```

## 📊 Execution-plane selection matrix

| Path | Execution / fit | Authority boundary | Integration / TCO |
|---|---|---|---|
| Realtime function + owned backend | Application, complex private contracts/order/payment rules | Enforce before execution and return output; no client/model self-approval | Executors, identity, durable idempotency, voice and recovery [S1] |
| Realtime remote MCP | API calls reusable governed discovery/services | Allowlist/protocol approval does not replace merchant rules; results may follow response | Discovery, OAuth/tool governance, data/tool costs and async events [S1] |
| Voice Live function | Application-owned execution in Microsoft backends | No MCP approval event does not remove commercial authority | Executor, Foundry/voice and integration, no measured ranking [S2] |
| Voice Live remote MCP | Service-managed discovery/execution | Default always, never/per-tool modes; sample server/turn reuse is not purchase authority | API/SDK/model/region checks; do not assume merchant/tool costs included [S2] |
| Merchant checkout / human handoff | Insufficient current capability/identity/authority | No assumed payment or bypass | Owned handoff with quote and unresolved intent to avoid repetition |

Current OpenAI documentation has separate legacy connector restrictions for newer models. Do not globalize old `connector_id` examples or mix Realtime and GPT-Live events/endpoints on multi-API pages.[S1][S3]

## 🧪 Executable learning and cost

The offline lab shares runnable state logic for functions, concurrent/late MCP calls, non-inherited consent, quote changes, interrupted unknown outcomes and missing imports. **USD129→139 is authored synthetic input**, not official merchandise pricing. Node checks load the browser's same core; they are not vendor, model, merchant or distributed-system trials.

The example has one merchant/user/intent/response, not a wire parser, authentication system, complete Saga or production authorizer. Real atomic authority/idempotency requires persistent merchant enforcement. Browser state is not transaction authority; native order evidence is not payment evidence.

`C = voice/model usage + telephony/media + MCP/business APIs + identity/approval + durable ledger/reconciliation + human unknown recovery`. Normalize by verified completed commercial intents. Read-only calls can still export data or incur cost; managed MCP is not free execution.

| Data | Status / evidence |
|---|---|
| Actual conversion/order, incorrect/duplicate charge, P95, audio experience and bills | not_measured / JSON null |
| Code/browser behavior | Local synthetic event checks only |
| Numeric official_list_price / latency rankings | Unverified / not ranked |
| Azure contract confidence | Medium: one official full how-to; actual subscription/region not validated |

[Seven cards](../reports/2026-12-31-commerce-peer/voice-tool-execution/index.en.html) preserve missing data without zero-valued latency/cost bars.

**Capability watch**: current managed MCP, approval and async contracts; documented API versions do not prove a same-day release. No evidence-backed “hottest today” ranking.

## 🛠️ Production checklist

- [ ] Assign one actual executor per tool, not duplicate browser/server execution.
- [ ] Verify actual imported tools/failures; no universal fallback executor.
- [ ] Enforce actor/merchant, exact tool/payload, quote/total/currency and effectivity.
- [ ] Match protocol approval request IDs; no inherited server/turn write authority.
- [ ] Review read-only exports, permissions and costs; keep merchant credentials off the model.
- [ ] Put rules at the real adapter; observation/sideband is not rollback.
- [ ] Separate response/call/business facts with identity-based duplicate/late handling.
- [ ] Technical success is not payment; failure/not-found is not zero obligation.
- [ ] Interruptions invalidate unused permission, not running merchant actions.
- [ ] Preserve old-quote late receipts without claiming the new quote executed.
- [ ] Recover original business/idempotency IDs with definitive rejection and compensation evidence.
- [ ] Recheck API/SDK/model/region and Realtime/Live differences; measure real bills/experience separately.

### Official sources

- [S1 · OpenAI Realtime tools: ownership, import, approval and completion](https://developers.openai.com/api/docs/guides/realtime-mcp)
- [S2 · Voice Live MCP: ownership, defaults, API requirement and voice sample](https://learn.microsoft.com/azure/ai-services/speech-service/how-to-voice-live-mcp-server)
- [S3 · Multi-API server controls: choose the correct API's connection/events](https://developers.openai.com/api/docs/guides/voice-server-controls)

> ⚠️ **Verified 2027-01-01.** Azure capabilities/pricing/support change; recheck official documentation and [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/) before commitments. Original AI-assisted study, no voice-session or merchant action execution.
