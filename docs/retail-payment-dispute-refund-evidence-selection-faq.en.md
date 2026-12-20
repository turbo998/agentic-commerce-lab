# Retail payment disputes: evidence assistance, refund coordination and authority

**Language**: English | [中文](retail-payment-dispute-refund-evidence-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 13  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/fund-disputes/index.en.html)  
**Evidence**: Official sources and `synthetic` cases; wins, duplicate compensation, costs and latency are `not_measured`.

## ① 📌 Selection conclusions

**Agents can assemble evidence; accepting claims, final responses and refunds are separately authorized money actions.** Closed chats, customer withdrawal claims and Under review are not terminal case outcomes.

- **Direct Stripe payments**: Use specific dispute IDs, deadlines and existing refunds. Smart Disputes does not guarantee wins.[S1][S2]
- **PayPal**: Follow lifecycle, allowed response options and case deadlines, not copied card-network states.[S3]
- **MoR**: Platforms can accept/counter cases themselves; coordinate/read back rather than compensate twice.[S4]
- **Evidence**: Cite real orders, fulfillment, contracts and communications. Flag missing facts; never manufacture delivery, usage or authorization records.

**Capability watch**: Stripe separates Smart Disputes eligibility, available responses and auto-respond configuration.[S2] PayPal indexed guidance notes that messaging may not satisfy seller-evidence requirements.[S3] No same-day release or merchant activation is claimed.

## ② 🎯 Business and architect Q&A

### Q1: Can a customer's “I withdrew it” close the case or trigger a refund?

Not from chat alone. Stripe says evidence is still needed by the deadline to recover funds even after a withdrawal claim.[S1] Read actual case state, original payment and existing refunds.

One payment can have multiple partial disputes with separate IDs.[S5] Do not discard them by payment-level deduplication or refund again for repeated notifications.

### Q2: Why not refund again when a pending refund is disputed?

Bank-debit methods can create duplicate reimbursement. Stripe's pending-refund-disputed guidance recommends handling the dispute instead of another refund.[S6]

Record unique actual refunds, dispute debits and recoveries. Repeated notifications do not duplicate entries; two real losses cannot be hidden because they share one payment.

### Q3: Can AI-prepared evidence automatically submit or accept?

Verify model summaries against orders, original fulfillment and issuer documents. Stripe acceptance is irreversible; the initial response cannot be amended after submission. Choosing Smart Disputes and enabling auto-respond differ.[S1][S2] Approved authority/policy governs actions, not model confidence.

PayPal acceptance closes in the buyer's favor with a refund; inspect allowed types.[S3] Some methods are limited release. Stage, review omissions/deadlines, then perform only the approved action. Unknown submission reads back before another attempt.

## ③ 🧭 Visual architecture

Identify case and money authority first.

```mermaid
flowchart TD
    A["Dispute/refund request"] --> B{"Original transaction authority?"}
    B -->|Direct Stripe| C["Dispute and original refund readback"]
    B -->|PayPal| D["Lifecycle and allowed options"]
    B -->|MoR| E["Platform case/money state"]
    C --> F["Real evidence and current deadline"]
    D --> F
    E --> F
    F --> G["Authorized submit/accept/human"]
```

Separate evidence and fund actions.

```mermaid
flowchart LR
    O["Orders/fulfillment/contracts/communications"] --> A["Assembly and missing-fact flags"]
    A --> V["Fact/policy verification"]
    V --> H["Money-action approval"]
    H --> P["PSP/MoR case operation"]
    P --> R["Original case/payment/refund readback"]
    R --> L["Unique money-event ledger"]
    L --> C["Auditable CRM state"]
```

Unknown submission does not create a second money action.

```mermaid
sequenceDiagram
    participant Agent as Evidence agent
    participant Gate as Verification/approval
    participant PSP
    participant Ledger
    Agent->>PSP: Read case, deadline and original refund
    Agent->>Gate: Real references and omissions
    Gate->>Gate: Review facts, permissions and action
    Gate->>PSP: Approved response or acceptance
    alt Unknown result
        Gate->>PSP: Original dispute-ID readback
        Gate-->>Ledger: Unknown, no duplicate refund/submission
    else Verified terminal result
        PSP-->>Ledger: Unique debit/refund/recovery events
        Ledger->>Ledger: Idempotent entries, no hidden real losses
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration effort | Irreversible boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Direct Stripe API | Original Stripe transactions | Cases, evidence and events | Deadline/submission/original-refund state; final response locks | Actual transaction/API support | Case/tool/submission contract, unverified |
| Smart Disputes | Eligible card cases | Configuration/evidence review | Accuracy remains required; separate auto-respond; issuer decision | Actual qualification/response availability | Tool fee on wins per docs; other fees separate |
| PayPal Disputes | Original PayPal payments | Lifecycle/options adapters | Acceptance refunds; messages not complete evidence; limited methods | Account/case/method-specific | Agreement/operations, `not_measured` |
| MoR disputes | Managed transactions | Platform/product-support coordination | Platform can act; no duplicate compensation | MoR agreement | Received/prevention fees may remain, unverified |
| CRM + Copilot/Foundry | Explanation, drafts and handoff | Platform/connectors/fact sources | No false evidence or widened submit/refund authority | Configured order/CRM/PSP APIs | Platform + models + review/operations, unmeasured |

Service resolution is not money safety; AI preparation is not legal/network adjudication.

## ⑤ 🧪 Cost and seven cards

```text
Case TCO = dispute/prevention/submission tools + review/models/documents
         + fulfillment and actual money losses - verified recoveries
Idempotent unique events; distinct losses sharing a payment remain counted
Measure cases, refunds, recovery and recontacts separately
Missing evidence/denominator: not_measured; Under review is not a win
```

Stratify reason, platform, amount and existing refunds, retaining omissions, humans, timeouts and losses. Use actual deadlines, not typical published days as universal SLAs.

The [seven cards](../reports/2026-12-20-commerce-selection/fund-disputes/index.en.html) define planned draft, approval and duplicate-compensation checks. No customer data, upload or case operation occurred.

## ⑥ 🛠️ Launch checklist

- [ ] Correlate original payment, each dispute and existing refunds.
- [ ] Preserve legitimate multiple partial disputes.
- [ ] Read current deadlines and allowed actions.
- [ ] Never manufacture delivery/usage/authorization evidence.
- [ ] Verify summaries against original records/issuer documents.
- [ ] Separately authorize acceptance, final response and refunds.
- [ ] Read unknown submissions before retrying.
- [ ] Coordinate pending refunds/disputes.
- [ ] Reconcile MoR actions and unique money events.
- [ ] Record actual wins/refunds/recovery/full costs.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Stripe response](https://docs.stripe.com/disputes/responding?locale=en-US).
- [S2 Smart Disputes](https://docs.stripe.com/disputes/smart-disputes?locale=en-US).
- [S3 PayPal](https://developer.paypal.com/api/disputes/), indexed official excerpt; direct body unavailable.
- [S4 MoR disputes](https://docs.stripe.com/payments/managed-payments/how-it-works?locale=en-US).
- [S5 Stripe API](https://docs.stripe.com/disputes/api?locale=en-US).
- [S6 Refunds](https://docs.stripe.com/refunds?locale=en-US).

AI-assisted research; professional operational/legal review remains necessary. Not a win guarantee or actual case handling.
