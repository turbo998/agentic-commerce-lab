# Retail service routing: Flow confidence, probability and refund authority are different contracts

[中文](retail-flow-evaluation-confidence-vs-transaction-authority-selection-faq.md) · [Seven cards](../reports/2026-12-31-commerce-peer/flow-evaluation-authority/index.en.html) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2026-12-31 BJT. Multilingual order notes, service requests and review routing. `synthetic` architecture; outcomes `not_measured`; no Flow or model calls executed. Not a model benchmark.

## 📌 Executive selection

**Text that resembles a refund request determines a queue, not refund eligibility or amount.** Shopify Flow Evaluate data suits free text that deterministic rules cannot describe. Backend services still verify order ownership, refundable balance, payment status, policy and approval authority.[S1][S2]

Output semantics are easy to miswire: Single answer / Score use **confidence** gates; Multiple answers / Yes or no use **probability**. In Score, `score` can remain available while low confidence leaves `answer` empty. A money-moving condition on `score` can bypass the `answer` gate the designer thought existed.[S2]

Use ordinary Conditions for explicit amount/time rules, Evaluate data for permitted in-store text routing, and Copilot Studio or professional-code orchestration for cross-CRM/ERP, multistep approval. Platform selection never replaces backend authorization.

## 🎯 Q&A: how should classifications enter business workflows?

### Q1: Can all four outputs share a “score above threshold means execute” handler?

No. Single-answer confidence measures how clearly the chosen answer stands out, not its probability. Its `probabilities` sum to one. The string `"None"` is an intentional category, not an empty low-confidence result.

Multiple answers evaluates options independently; probabilities need not sum to one. Read `answers_above_minimum` for all qualifying topics: `answer` represents only the most likely qualifying one. Yes/no is a fixed choice, not keyword matching. Score is a position on ordered levels; `score` is a probability-weighted position, not “percentage correctness.”[S2]

### Q2: How can urgent, uncertain complaints reach people without triggering unauthorized refunds?

Separate two action domains. **Service routing** may escalate a low-confidence but high-urgency message. **Transaction execution** separately requires verified identity/order, current balance, refund cap, payment route and approval evidence. Escalation is neither failure nor payment consent.

An empty answer, empty input, over-limit error and throttled run differ. None should default to “no complaint” or “refund allowed.” Record answer type, threshold configuration, action revision and returned `model` identifier. Flow chooses the model and can change it; users cannot select it. Revalidate routing quality after model changes.[S2]

### Q3: When should Flow become Copilot Studio or LangGraph?

Keep Flow for a permitted, in-store, single-step classification. Copilot Studio suits conversational workflows and multiple tools across CRM/ERP. Its documented standard-harness generative orchestration selects tools/topics/knowledge automatically; selection does not establish financial authority.[S3]

For custom durable approval and recovery, LangGraph `interrupt()` checkpoints and waits for external input; production requires a durable checkpointer and the same `thread_id`. **Resuming restarts the interrupted node, so side effects before the interrupt can run again.** Isolate and deduplicate refunds/coupons, bind approvals to exact order/amount/revision, and authenticate the approver in the service. `resume=True` is not identity evidence.[S4]

## 🧭 Decision, architecture and authorization diagrams

[Interactive typed-output cases and budget calculator](../reports/2026-12-31-commerce-peer/study.html#flow-evaluation-authority) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/flow-evaluation-authority/architecture.svg). No model or transaction API calls.

```mermaid
flowchart TD
    A["Retail event / message"] --> B{"Deterministic condition available?"}
    B -->|Amount/time/status| C["Flow Condition + native facts"]
    B -->|Text semantics| D{"Permitted external AI processing?"}
    D -->|No| E["Minimize/review or human; no covert external rerouting"]
    D -->|Yes, one store step| F["Evaluate data → typed parsing and thresholds"]
    D -->|Cross-system multistep| G["Copilot Studio / code + durable approval"]
    F --> H["Tags / queues / human priority"]
    G --> I["Independent transaction authority service"]
    C --> I
```

```mermaid
flowchart LR
    U["Customer message: untrusted content"] --> R["Minimize inputs and prefilter"]
    R --> AI["Evaluate data: bounded options/levels"]
    AI --> V["Type checks: null / None / list / score / confidence"]
    V --> Q["Service queue: tags / people"]
    Q --> P["Control plane: identity/order/balance/approval"]
    P --> T["Data plane: merchant refund API with backend credentials"]
    T --> L["Native readback / ledger / exceptions"]
```

```mermaid
sequenceDiagram
    participant C as Customer
    participant F as Flow / Agent
    participant P as Authorization service
    participant H as Approver
    participant M as Merchant system
    C->>F: Multilingual request
    F->>F: Minimize, classify and parse typed result
    F->>P: Refund proposal, not authority
    P->>M: Read ownership, payment, previous refunds and policy
    P->>H: Exact order/amount/currency/expiry/revision
    H-->>P: Authenticated approval or rejection
    P->>M: Revalidate facts and execute authorized operation once
    M-->>P: Native state; reconcile unknown outcome
    P-->>F: Verified result, not classification-as-transaction
```

## 📊 Four-path selection matrix

| Path | Fit / ecosystem | Integration and operation | Risk / authority | Fees / API cost |
|---|---|---|---|---|
| Flow Condition | Explicit rules over Shopify fields | Conditions, event deduplication and policy revisions | No model needed for amount comparison; verify transaction rights | Numeric contract unverified; workflow operation is not assumed free |
| Flow Evaluate data | In-store free-text routing | Four response types, empty results, rate limits and model drift | Third-party AI processing; no For each placement; no direct refund approval | Rate limiting documented, numeric allowance/price unverified |
| Copilot Studio standard harness | Conversations, tools and CRM/ERP collaboration | Connection governance, tool/topic design and exceptions | Tool selection is not business approval; separate execution service | Applicable capacity, connector and backend terms; no numeric price verified |
| LangGraph professional code | Custom state, durable approval and recovery | Own checkpointer, thread lifecycle, deployment and operation | Resume can repeat pre-interrupt code; application owns identity/idempotency | Model+storage+compute+engineering; open source is not free operation |

Sources [S1]–[S4]. No assumption of identical models, accuracy or financial compliance scope.

## 🧪 Service quality, cost and seven-card report

Define labeled intent/language cohorts, low-confidence coverage and the loss of wrong refunds or missed escalation before setting thresholds. **A platform default is not a calibrated store financial-risk threshold.** `precision = correct_routes / routed_samples`; state the multilabel calculation. Assess transaction correctness separately against actual refund ledgers.

`C = platform terms + effective AI calls + retries/queue + connectors/backend + human review + remediation`. Data minimization means more than removing names: notes, Liquid-expanded Question/Data and configured option descriptions may disclose customer information. The official page explicitly describes those outgoing fields.[S2]

| Item | Result / provenance |
|---|---|
| Routing precision, review rate, saved effort, conversion/retention lift | `not_measured`; no labeled set or run |
| P50/P95, throttling throughput, actual unit bill | `not_measured`; not zero |
| Deterministic rules and four typed AI contracts | Official mechanisms, not measured outcomes |
| Prices | No verified numeric `official_list_price`; no invented unit rates |

[Seven cards and report.json](../reports/2026-12-31-commerce-peer/flow-evaluation-authority/index.en.html) preserve synthetic contracts and planned tests: language changes, None/empty results, low-confidence Score, multiple topics and repeated recovery. **Reordering Score levels changes meaning; it is not an invariance test equivalent to reversing categorical options.**

**Capability watch**: official announcement dated 2026-12-09, rechecked on 2026-12-31. Neither same-day launch nor a popularity ranking is established. Initial help-page content was retrieved successfully; subsequent pagination returned 403. Later limitations rely only on the official announcement and attributable search extracts, not a claimed complete reread.

## 🛠️ Production review checklist

- [ ] Keep amount/status logic deterministic and classification separate from transaction gates.
- [ ] Parse all answer types; distinguish null, string None, empty list and execution failure.
- [ ] Never substitute weighted Score position for confidence or normalize independent multilabel probabilities.
- [ ] Review purposes and minimize expanded Question/Data and option descriptions.
- [ ] Do not put Evaluate data in For each; prefilter and explicitly queue throttled/failed work.
- [ ] Record configuration, types, model ID and review revision; revalidate model changes.
- [ ] Bind approvals to exact order/amount/currency, authenticate people and reread before execution.
- [ ] Prevent repeated refunds/coupons on LangGraph resume; reconcile unknown transactions.
- [ ] Use approved synthetic/minimized test data and make no unmeasured production promises.

### Official sources

- [S1 · Flow Evaluate data, 2026-12-09](https://changelog.shopify.com/posts/flow-new-evaluate-data-task)
- [S2 · Evaluate data response types, thresholds and third-party processing](https://help.shopify.com/en/manual/shopify-flow/reference/actions/evaluate-data)
- [S3 · Copilot Studio standard-harness generative orchestration](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-generative-actions)
- [S4 · LangGraph interrupt/resume semantics](https://docs.langchain.com/oss/python/langgraph/interrupts)

Original AI-assisted architectural synthesis, not vendor certification or legal/financial compliance advice.
