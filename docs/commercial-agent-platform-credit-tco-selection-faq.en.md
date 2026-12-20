# Commercial agent platforms: credits, actions and complete TCO

**Language**: English | [中文](commercial-agent-platform-credit-tco-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 16  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/platform-tco/index.en.html)  
**Evidence**: Official meters/rates and `synthetic` workload; actual costs, delivery speed and conversion are `not_measured`.

## ① 📌 Selection conclusions

**Map business work to meters before platform selection. A conversation is not an action, credit or model call.** Low-code entries, custom orchestration and native apps can combine; business services retain transaction authority.

- **Copilot/Dynamics**: Existing employee/connectors with verified harness, identity and triggers; M365 licensing is not universal free usage.[S1][S2]
- **Foundry/custom code**: Custom states/access/Sagas with separate models, tools, resources and session compute.[S3]
- **Agentforce**: Existing CRM with distinct Flex, Conversations and user licenses; $5 access still requires Flex Credits.[S4]
- **Sidekick**: Merchant assistance/review, not every buyer's multi-merchant payment agent.[S5]

**Capability/meter watch**: December docs distinguish standard-harness reasoning tokens, flows and included usage. Foundry model-cost/cost controls are not full hosted compute/tool caps.[S1][S2][S3]

## ② 🎯 Business and architect Q&A

### Q1: Why not compare $2/conversation with $/million tokens?

One session can retrieve, plan, call tools/models repeatedly, wait for people and run flows. Agentforce Conversations is a specific pricing mode; Flex actions are another.[S4]

Copilot feature/reasoning charges can coexist, BYOM differs and flows have meters.[S2] Preregister actual steps, failures and retries; unlike meters do not represent equivalent work.

### Q2: Can M365, free maker access or prepaid capacity ensure zero cost?

No. Included usage depends on employee context, authenticated identity, harness and triggers, with autonomous/event/CUA exceptions.[S1][S2] Authoring/trial access is not unlimited production publication.

Packs, annual prepurchase, PAYG and unused capacity differ. Some fetched prices had dynamic placeholders. `$-`/`¤` is not zero or a confirmed cash quote; verify SKU, licensing and contract rates.

### Q3: Why can Foundry model controls miss total spend?

Hosted costs include allocated session compute, model, tools and resources, with idle time before suspension/stop.[S3] Model preview views/controls do not cover every meter.

Control concurrent sessions, tools, retrieval and review separately. Alerts are not blocking or purchasing approval. Platforms cannot widen ERP/PSP authority; low-code entry can call a deterministic quote/approval/idempotency/reconciliation service.

## ③ 🧭 Visual architecture

Choose by ecosystem and transaction complexity.

```mermaid
flowchart TD
    A["Commercial agent build"] --> B{"Primary business/ecosystem?"}
    B -->|M365/Dynamics staff| C["Copilot plus controlled services"]
    B -->|Custom transactions| D["Foundry plus durable orchestration"]
    B -->|Salesforce CRM| E["Agentforce current licenses/meters"]
    B -->|Shopify admin| F["Sidekick merchant review"]
    C --> G["Authority, eligibility and full TCO"]
    D --> G
    E --> G
    F --> G
```

Meters and transaction ledgers are independent.

```mermaid
flowchart LR
    U["User/staff intent"] --> A["Platform/model"]
    A --> T["Retrieval/connectors/tools"]
    T --> P["Quote/access/approval service"]
    P --> O["ERP/merchant/PSP"]
    O --> R["Order/money readback"]
    A --> B["Platform/model meters"]
    T --> C["Tools/resources/hosting meters"]
    B --> F["Complete cost view"]
    C --> F
    R --> F
```

Licensing does not authorize transactions.

```mermaid
sequenceDiagram
    participant Entry
    participant Billing
    participant Gate as Business control
    participant Tool as ERP/PSP
    Entry->>Billing: Harness, identity, trigger and work
    Billing-->>Entry: Applicable metering, not transaction authority
    Entry->>Gate: Structured proposal
    Gate->>Gate: Quote/approval/downstream checks
    alt Invalid or unknown
        Gate-->>Entry: Reject/human
    else Conditions satisfied
        Gate->>Tool: Bounded idempotent operation
        Tool-->>Gate: Original-object readback
    end
```

## ④ 📊 Platform/meter matrix

| Path | Fit | Integration effort | Operating boundary | Ecosystem | Meter / cost |
|---|---|---|---|---|---|
| Copilot/Dynamics | Staff/low-code entry | Licensing/harness/connectors/services | Conditional included usage; autonomous/events/exceptions | Supported tenant/channels | Credits, reasoning/flows/BYOM; cash quote incomplete |
| Foundry/custom | Heterogeneous Sagas | Highest; states/deployment/operations | Three identity boundaries; compute/tools not model cap | Configured APIs | Models/tools/resources/session compute; unmeasured total |
| Agentforce Flex | CRM actions | CRM/licenses/actions/access | Actions/voice/conversations/users differ | Configured Salesforce | $500/100K Flex; standard action 20 |
| Agentforce Conversations | Specific customer-facing mode | Contract/session definitions | Not every action costs $2; verify SKU combinations | Applicable mode | $2/conversation list, not observed bill |
| Sidekick | Merchant operations | Store ecosystem/review | Merchant scope, not general buyer payment | Shopify | Plan/usage limits, no generic token quote |
| Hybrid entry/services | Delivery with explicit control | Integration/states/team governance | Platform proposes, services verify | Supported combinations | Contract meters plus operations/review, no duplicate items |

Custom code is not automatically safer; low code is not inherently incapable of compensation.

## ⑤ 🧪 Meter illustration and seven cards

**Synthetic subtotals, not equivalent-task prices**:

Agentforce public USD rates are `official_list_price`; work is `synthetic`; actual complete cost remains `not_measured`.

| Work | Official rate input | Subtotal |
|---|---|---:|
| 1 generative answer + 10K billed reasoning tokens | 2 credits + 10/1K | 102 Copilot Credits |
| 1 standard Agentforce action | 20 × ($500/100K) | $0.10 |
| 1,000 standard actions | Same | $100 |

Copilot only includes specified feature/token items; other actions/flows remain, and cash rate is unverified. Do not double-add provided-model charges; BYOM/tools follow contracts. These workloads cannot rank platform cost.

```text
TCO = contractual platform meters + external models/tools/retrieval
    + hosting/storage/monitoring + integration/review + recovery
Include all resource/provider bills
No full ledger/qualified-order denominator: not_measured
```

The [seven cards](../reports/2026-12-20-commerce-selection/platform-tco/index.en.html) seal meter assumptions, not bills or speed rankings.

## ⑥ 🛠️ Launch checklist

- [ ] Verify harness, channel, identity and trigger.
- [ ] Separate authoring/trial/included/production access.
- [ ] Map work to credits/actions/tokens/flows.
- [ ] Distinguish packs, prepurchase, PAYG and contract.
- [ ] Placeholders are not zero/cash quotes.
- [ ] Include BYOM/tools/compute/resources/review.
- [ ] No duplicate included model/processing charges.
- [ ] Model budget is not total hard cap.
- [ ] Licensing does not replace transaction authority.
- [ ] Match tasks/outputs/channels and retain failures/orders.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Copilot licensing](https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing), December 14.
- [S2 Rates](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management), December 4.
- [S3 Hosted costs](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/manage-hosted-agent-costs), December 6.
- [S4 Agentforce pricing](https://www.salesforce.com/agentforce/pricing/), public USD rates; contract separate.
- [S5 Sidekick](https://help.shopify.com/en/manual/ai-powered-tools/sidekick.md).
- [Copilot cash pricing](https://azure.microsoft.com/en-us/pricing/details/copilot-studio/), fetched `$-` placeholders.

**Verified December 21, 2026; medium evidence confidence** from official pages, not account contracts. Reconfirm [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/), guides and SKU. AI-assisted research, not invoices or production acceptance.
