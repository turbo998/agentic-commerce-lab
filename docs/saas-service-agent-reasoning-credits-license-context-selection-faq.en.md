# Reasoning-enabled service agents: how does one message consume credits, and when is M365 licensing insufficient?

[中文](saas-service-agent-reasoning-credits-license-context-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. SaaS contract/retail service cost architecture, not a generic cheapest-platform ranking. `synthetic`, business `not_measured`; no actual service models, tenant licenses or bills.

## 📌 Executive selection

**Classify harness (agent runtime), identity/trigger and meter before adding feature/model costs.** Applicable Copilot Studio standard-harness managed reasoning incurs feature rates plus premium token rates. One user message can span multiple model calls/features, not a fixed2-credit turn.[S1]

The metered-text reasoning premium is **10 Copilot Credits/1000 billed tokens**. Input/cache writes and output including reasoning count; cache-read input does not under this meter. Do not globalize to BYOM or other providers.[S1]

**M365 inclusion is conditional, not organization-wide free usage.** Verify B2E, the actual licensed authenticated user and flow trigger. Autonomous/other-trigger flows, CUA and other harnesses cannot all inherit No charge.[S1][S2]

## 🎯 Q&A: service capability with explainable budgets

### Q1: Does a low-cost employee demo predict website or background-trigger cost?

No. User subscription license (USL) inclusion requires actual eligible user/context. Agent-flow No charge applies to `When an agent calls the flow` during licensed authenticated interaction; autonomous/other triggers follow applicable rates. CUA is excepted, and the inclusion rule does not cover the Microsoft Copilot harness.[S1]

Eligible use may appear as non-billed credits, so usage is neither automatically additional billing nor universally free. Preserve harness/channel/identity/trigger/meter metadata rather than infer from the maker.[S2]

Tests differ too: AI tools distinguish topic/action prompt tests from prompts/models in agent flows. A free test-panel path is not a blanket flow-testing entitlement; consumption versus billable inclusion still follows the relevant contracts.[S4]

### Q2: How does the reasoning meter work, and why is final-answer length insufficient?

Aggregate applicable orchestration/child-agent calls:

`billed tokens = total input including cache reads − cache-read input + total output including reasoning`

`premium Credits = billed tokens × 10 / 1000`

Add verified feature subtotal. Do not add cache writes again as input or reasoning again as output; independently metered prompt tools must not be duplicated into the orchestration meter.

The official **illustrative** two-call example has92,600 input,80,000 cache read and1,500 output:14,100 billed tokens,141 premium Credits, feature rates extra. A learner-entered toy feature subtotal2 gives143 arithmetically, not a verified feature mapping of that workflow or **an actual complete service bill**.[S1]

### Q3: Does capacity exhaustion stop every service capability together?

No. New metered agent-flow runs can be blocked while the agent still answers questions not requiring a flow. A generated “done” does not prove a return/change flow ran; inspect execution receipts.[S1]

Applicable prepaid enforcement includes a125% threshold, not an approved budget/free-quota guarantee. PAYG overage and admin stop/limits alter behavior. Do not use grace as an infinite retry fund or universal currency cap.

BYOM is not platform-free: specifically for a **BYOM prompt tool**, invocation is an agent action while processing is billed by the Foundry model without an extra native prompt-processing credit charge. Do not extrapolate to all BYOM/harness costs.[S4]

## 🧭 Meter context, models and commercial execution

[Reasoning-credit preflight](../reports/2026-12-31-commerce-peer/study.html#reasoning-credit-accounting) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/reasoning-credit-accounting/architecture.svg)

```mermaid
flowchart TD
    A["Complex SaaS/retail service"] --> B["Harness, actor/identity, channel, trigger and contract"]
    B --> C{"Applicable meter path?"}
    C -->|Standard managed metered reasoning text| R["Feature subtotal + scoped premium tokens"]
    C -->|Verified USL inclusion| L["Reconcile non-billed/actual use, not blanket exemption"]
    C -->|BYOM/voice/other harness| P["Specific model/license meter, not zero or this formula"]
    R --> D["Budget/capability preflight and real flow execution"]
    L --> D
    P --> D
    D -->|Blocked/unknown| H["Actual recovery, no false completion"]
    D -->|Executed with evidence| E["Business/financial receipts, not model text"]
```

```mermaid
flowchart LR
    U["Customer/employee context"] --> C["Orchestration/license classification"]
    C --> M["Model calls / child agents"]
    C --> F["Features / flows / prompt tools"]
    M --> T["Input/cache-read/output meters"]
    F --> B["Native usage and inclusion/billing"]
    T --> B
    F --> X["Native business execution evidence"]
    B --> R["TCO per common verified outcome"]
    X --> R
    R --> O["Operations/budget owner, no invented savings"]
```

```mermaid
sequenceDiagram
    participant U as User
    participant A as Service/cost control
    participant M as Model/platform meters
    participant F as Business flow/backend
    U->>A: Complex contract/order request
    A->>A: Verify harness/identity/trigger, authority and budget
    A->>M: Controlled orchestration with necessary calls
    M-->>A: Scoped token and feature usage
    A->>F: Authorized commercial action
    alt Flow blocked or unknown
        F-->>A: Native failure/uncertainty
        A-->>U: Accurate blocked status and recovery
    else Actual execution evidence
        F-->>A: Independent business receipt
        A-->>U: Proven business state only
    end
    A->>M: Reconcile consumption/inclusion, not from response text
```

## 📊 Execution/billing matrix

| Path | Fit/access | Meter/control | Boundary |
|---|---|---|---|
| Eligible standard B2E interaction | Actual licensed authenticated user/capability/trigger | Non-billed usage may be reported; CUA/other exceptions | Not all visitors/autonomy/harnesses [S1][S2] |
| Managed metered standard reasoning | Applicable external/non-included text orchestration | Features + scoped premium over all relevant calls | Not per user-message/final-answer pricing [S1] |
| Studio BYOM prompt tools | Specific Foundry-backed prompt path | Agent-action invocation and model processing, no duplicate native processing charge | Not blanket platform exemption [S4] |
| Agentforce | Salesforce workflows under chosen commercial model | Public USD500/100k Flex,20/action; alternative USD2/conversation | Different action definitions; do not sum alternative models or equate credits [S3] |
| Professional code/Foundry | Own model/tools/state and engineering | Model, retrieval/tools, runtime, governance and review | No assumed95% saving or universal per-turn cost |

Generic basic/standard prompt-table extraction mixes response/token wording; the dedicated AI tools guide gives capability-specific token/character/image/page units. No forced normalization in this estimator.[S1][S4]

## 🧪 Reproducible arithmetic and evidence boundaries

[Sealed rates/inputs](../reports/2026-12-31-commerce-peer/reasoning-credit-accounting/price-evidence.json) separate official consumption rates/public prices, official illustrative counts and synthetic composition.141 is premium only;143 adds a toy subtotal2 without establishing the original workflow's complete feature charges.

| Data | Status/provenance |
|---|---|
| Copilot consumption/Agentforce public rates | official_list_price; Copilot units are not USD |
| Vendor token example / feature composition | official_illustrative_not_measured / synthetic |
| Merchant calls, conversion, P95, actual usage/bills/savings | not_measured / JSON null |
| USD per Copilot Credit, discounts and complete TCO | Unverified, not zero |

The lab calculates only declared metered-standard reasoning text. Known premium with missing feature cost leaves the combined total unknown. Four-decimal/safe-integer restrictions are demo formatting, not a native bill parser. It needs usage **counts**, not model-internal content.

[Seven cards](../reports/2026-12-31-commerce-peer/reasoning-credit-accounting/index.en.html) show no fabricated latency/cost rankings. Compare common correctly completed business outcomes with full meters/operation, not identically named actions.

**Capability watch**: current standard-harness reasoning/cache/inclusion/flow-enforcement contracts; December document updates are not Jan1 release or all-product price parity. No hottest-today claim.

## 🛠️ Production checklist

- [ ] Classify harness/model/actor/identity/channel/trigger before pricing/inclusion.
- [ ] Do not grant all customers the maker's or some employees' M365 exemption.
- [ ] Separate interactive agent-call flows, autonomous/other triggers, CUA and other harnesses.
- [ ] Aggregate scoped orchestration/child calls, not final answer alone.
- [ ] Avoid double-counting cache writes or reasoning subcounts.
- [ ] Keep cache exemptions scoped; verify BYOM/other-provider pricing.
- [ ] Map feature/prompt meters correctly, not one action/message price.
- [ ] Missing feature subtotal leaves total unknown, not zero.
- [ ] Answering does not prove flow execution; reconcile capacity/stop/PAYG and receipts.
- [ ] Grace is not approved spend; recovery must not depend solely on blocked paths.
- [ ] Keep credits, currency, seats/commitments, external tools and operation separate.
- [ ] Vendor illustrative arithmetic is not actual model/merchant or financial evidence.

### Official sources

- [S1 · Standard-harness rates, token accounting and enforcement](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-messages-management)
- [S2 · Standard-harness licensing/USL conditions](https://learn.microsoft.com/en-us/microsoft-copilot-studio/billing-licensing)
- [S3 · Agentforce commercial models and prices](https://www.salesforce.com/agentforce/pricing/)
- [S4 · AI tools units, BYOM prompt and testing scope](https://learn.microsoft.com/en-us/ai-builder/message-management)

> ⚠️ **Verified 2027-01-01.** High confidence in the quoted clear contracts from multiple official sources; account/composite bills untested. Rates/models/harnesses/licenses change. Recheck guides/native billing and [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/). Original AI-assisted study, no actual service-model or commercial execution.
