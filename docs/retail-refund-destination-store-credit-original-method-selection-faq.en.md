# Retail refund destinations: new store credit, original payment methods and asynchronous money outcomes

[中文](retail-refund-destination-store-credit-original-method-selection-faq.md) · [Shift catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card architecture-readiness report](../reports/2026-12-22-commerce-selection/refund-destinations/index.en.html)

## ① Summary: a refund record does not prove that the customer received money

**Recommendation: model destination, submission authority and money status separately.** A Shopify refund to new store credit creates a merchant credit liability; an original-method refund returns funds through the original payment chain. Neither belongs in a single `refunded=true` flag. Stripe refunds cannot be freely redirected to another card or bank account. Adyen `REFUND success=true` means validation passed and the request was sent to the card scheme; later failure or reversal remains possible. [S1–S8 below]

The **synthetic retail-support case**: a customer first chooses new store credit, then requests the original card instead; another sees “refund created” but no bank credit. The agent explains, captures preferences and proposes a plan. Deterministic services check orders, original transactions, authority, credit movements and asynchronous outcomes; business owners approve exceptions. This topic does not cover original-order gift-card/points split-tender allocation, return eligibility or reverse logistics. Its focus is **switching between newly issued refund credit and cash restitution across separate ledgers**.

Evidence accessed **2026-12-23 BJT**. All listed official bodies were read; no claim relies solely on indexed snippets. Shopify references pin Admin GraphQL **2026-10**; the **2025-05-20** announcement is not evidence of a launch today. The bodies read do not label this capability preview, but that does not establish availability for every shop, region or payment method. Stripe/Adyen documentation is rolling; verify legal entity, account configuration, method and region separately. No customer, order or payment operation was performed. This is not a production/model benchmark: `provenance=synthetic`, `independently_reproduced=false`; all three commercial metrics are `null / not_measured`.

## ② Q1 / Q2 / Q3: establish the destination before approving an action

### Q1: can new Shopify store credit be treated as an original-card refund or cash?

**No.** The official announcement requires new customer accounts and an order associated with a customer. A refund can allocate new store credit and can include original-method refunds; distinct destinations do not authorize duplicate restitution of the same entitlement. [S1][S3]

- The official `refundCreate` example explicitly creates a refund record with zero returned money when it includes refund line items but no transactions and no new-credit instruction. Read actual transactions, amounts, currencies and credit movements; neither a refund ID, absent `userErrors` nor a returned item proves “cash received.” Conversely, when `refundMethods` is present, missing original-method transactions alone does not prove that no credit was issued. [S2][S3]
- For Shopify `refundCreate`, `@idempotent` became optional in **2026-01** and required in **2026-07**. The pinned 2026-10 integration must provide it. Application business uniqueness, a submission journal and provider refund-ID mapping are still necessary. Do not assign a new business identity merely to retry an unknown outcome. [S2][S6]
- “The customer asked,” “support can call the API” and “business policy and applicable consumer rules permit it” are separate conditions. Do not force store credit where applicable rules require original-method restitution; responsible teams must confirm policy and legal interpretation.

**Explainable response example:** “The order has a refund record, currently directed to store credit rather than your bank card. Switching to the original payment method requires checking whether the credit was used and obtaining approval.”

### Q2: after credit was issued, how can a switch to the original card avoid duplicate restitution?

**Treat it as a separate, explicitly approved business exception, not an automatic additional card refund.** Official documentation exposes a specific capability to exceed the aggregate already-refunded limit, disabled by default. API capability is not authorization and does not prove that previously issued credit was removed. This document does not provide steps to enable that capability. [S1][S3]

Recommended **application controls**, not a Shopify guarantee of cross-system atomicity:

1. Bind the original order, customer, currency, original refund and new-credit transaction. Establish the amount legitimately convertible. An account balance can include unrelated purchases or promotions; sufficient aggregate balance does not authorize removing unrelated entitlements.
2. Record customer choice, business approver, policy version, maximum conversion amount and compensation responsibility. Re-read consumption, expiration and adjustment movements. Escalate ambiguous attribution or disputes rather than inferring permission.
3. An approved service can use `storeCreditAccountDebit` to debit authorized credit. It requires `write_store_credit_account_transactions` and returns a transaction and `userErrors`. Insufficient funds, a currency mismatch or a timeout with unknown outcome blocks the next money action. **A debit is not a reservation or an automatic cash-conversion API.** [S4][S5]
4. A case lock and outbox prevent duplicate submissions by your workers, not concurrent activity in every merchant dashboard, POS or other app. Resolve races using actual debit evidence and refreshed transaction data; do not enable automatic conversion where authority coverage is inadequate. Do not transfer the `refundCreate` idempotency guarantee to a debit mutation whose equivalent guarantee was not established in this round.
5. Only after confirmed debit evidence may the original payment owner submit the approved original-method refund. For the same payment already handled through Shopify, the agent must not submit another direct Stripe/Adyen refund. Direct PSP routes apply only to original PSP transactions the merchant independently owns and services.
6. If money remains pending, a request times out or the cash outcome is unknown after debit, retain the outstanding customer obligation and escalate tracking. Do not blindly restore credit or refund cash again. After confirmed failure, the approved compensation plan determines restoration or retry; link new movements to the original case and account for disputes, late success and manual actions.

“Credit debited” cannot promise “cash will arrive,” and a technical failure cannot erase an outstanding customer obligation.

### Q3: can support close the case when Stripe/Adyen reports success?

**Not based solely on request success.** Surface provider semantics rather than inventing a universal “money received” status.

| Evidence | What it establishes | What it does not establish | Application action |
|---|---|---|---|
| Shopify refund ID / item-refund record | A record exists | Cash or new credit necessarily moved | Reconcile destination, transaction state, amounts and credit movements |
| Stripe `pending` | Not complete; card refunds can wait for available funds while other methods can fail | Retrying on another card is appropriate | Keep open; query/consume events for the original refund |
| Stripe `requires_action` | Certain methods require customer bank details through the provider flow | The agent may collect details and freely change the destination | Use the official flow, not sensitive bank data in chat |
| Stripe `succeeded` / `refund.updated` | Update according to current provider semantics; offer tracing references when available | Customer-observed bank posting or no further reconciliation | Distinguish provider state from customer visibility; correlate failures/disputes |
| Adyen `REFUND success=true` | Validation succeeded; sent to the card scheme | Irreversible final cash receipt | Continue correlating later failure/reversal events |
| Adyen `REFUND_FAILED` / `REFUNDED_REVERSED` | Later failure / funds returned to the merchant account | Immediately sending another payment while retaining the original entitlement | Reopen money reconciliation and follow reasons/reports plus approved remediation |

Stripe restricts refunds to the original charge's payment method. Expired/canceled cards are generally handled by the issuer; they do not authorize the merchant to choose any new card. For certain methods lacking native refund support, Stripe's `requires_action` bank-details flow is a specific exception workflow, not generic destination switching. Refunding also does not restore billing credit grants applied to an invoice; those billing credits are not Shopify-issued store credit. [S7]

Adyen requires captured payments for refunds. Classify uncaptured payments under the documented cancellation/reversal paths; canceled authorization is not returned cash. `REFUND_FAILED` can follow `REFUND success=true`; reconcile `REFUNDED_REVERSED` with the payment accounting report. Method-specific refund windows, partial-refund support and arrival times are not a universal SLA and were not measured here. [S8]

## ③ Three diagrams: decision, end-to-end architecture, authorization and order sequence

These are logical role boxes, not vendor icons. Text and branches do not rely on color. Arrows represent responsibility/evidence flows, not distributed atomic commitment.

### Destination decision tree

Identify the original payment owner first; existing credit takes an exception path rather than ordinary automatic cash refunding.

```mermaid
flowchart TD
    A["Synthetic refund request"] --> B{"Identity, order and policy verified?"}
    B -->|No or unknown| H["Human review; no execution"]
    B -->|Yes| C{"Credit already issued for this entitlement?"}
    C -->|Yes; cash now requested| D["Exception approval, attribution and debit verification"]
    D --> E{"Debit confirmed and refund authorized?"}
    E -->|No or unknown| H
    E -->|Yes| F["Submit through original payment owner"]
    C -->|No| G{"Approved new refund destination?"}
    G -->|Eligible store credit| I["Issue Shopify credit; record liability"]
    G -->|Original payment method| F
    F --> J["Async queries, events and reconciliation"]
    J --> K{"Failed, reversed or unknown?"}
    K -->|Yes| H
    K -->|No| L["Update from evidence; no bank-posting promise"]
```

### End-to-end architecture

The control plane manages policy/authority; the transaction data plane uses least-privilege adapters. Order records, credit liabilities and PSP money movements remain separate but linked, never replaced by model memory.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Customer and support"] --> A["Agent: explanation and proposal"]
        A --> P["Identity, policy and exception approval"]
    end
    subgraph DP["Transaction data plane"]
        O["Order and original-payment snapshot"] --> V["Deterministic validation and routing"]
        P --> V
        V --> L["Case journal, uniqueness and outbox"]
        L --> W["Least-privilege execution service"]
        W --> S["Shopify Admin GraphQL: shop-owned payments and credit"]
        W --> X["Original PSP adapter: independent Stripe or Adyen payment"]
        S --> E["Event intake, deduplication and status query"]
        X --> E
        E --> R["Order, credit and money reconciliation"]
        R --> L
    end
    R --> N["Customer-readable status and human exception queue"]
    N --> U
```

S and X are mutually exclusive money routes selected by original-transaction ownership; the two edges do not request duplicate refunds. Cloud deployment can separate execution, durable queues, a transactional relational ledger and audit storage. Concrete cloud products, capacity, regions and recovery objectives require organizational standards and validation.

### Authorization and order/money sequence

This sequence covers the exception of cash requested after credit issuance. An ordinary original-method refund omits conversion, not authorization or asynchronous reconciliation.

```mermaid
sequenceDiagram
    participant C as Customer or support
    participant A as Agent
    participant P as Policy and approval service
    participant L as Case and reconciliation ledger
    participant S as Store-credit service
    participant F as Original payment owner
    C->>A: Request original-method refund after credit
    A->>P: Proposal and evidence references; no payment credentials
    P->>L: Read original order, refunds, attribution and obligations
    P-->>C: Explain destination, amount, limits and exception terms
    C->>P: Confirm choice; business owner approves separately
    P->>L: Persist approved scope and unique case
    P->>S: Authorized debit of attributable credit
    S-->>L: Actual debit transaction or error
    alt Debit confirmed and execution still authorized
        L->>F: Submit through one original-method route
        F-->>L: Request reference and current status
        loop Until sufficient reconciliation evidence or exception
            F-->>L: Async event or status-query result
        end
        L-->>C: Current status, tracing or approved remediation
    else Insufficient funds, currency error or unknown outcome
        L-->>C: Pause new money actions; reconcile with human
    end
```

## ④ Vendor / route decision matrix: choose money authority before integration

| Route | Fit | Integration / protocol selection | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| New Shopify store credit | Shopify merchant; permitted and customer-selected future shop entitlement | Pinned 2026-10 Admin GraphQL; `refundMethods`; customer accounts/order association; refund-to-credit movement mapping | Not cash; eligibility, attribution, concurrent spending, currency and applicable rules | Shop-specific customer credit, not Stripe billing credits or a universal bank wallet | Shop/app contract, integration and liability administration; issued face value is not profit |
| Shopify original-method refund | Original payment serviced through the Shopify shop refund workflow | `refundCreate`, required `@idempotent`, transaction state and order reconciliation | A refund ID can represent zero returned money; inspect API errors, gateway state and async outcome | Preserve Shopify order authority; no duplicate underlying PSP submission | Original provider/merchant terms, fee treatment and manual exception cost need verification |
| Stripe original-charge refund | Merchant independently owns/manages the Stripe transaction | Refunds API, provider SDK/standard webhook; original charge/PaymentIntent mapping | Original method only; pending/failed/requires_action; available funds; concurrent disputes | Integrates with custom commerce/support; does not mint Shopify credit | Original processing fees are not returned; possible refund fees depend on entity/method/contract |
| Adyen referenced refund | Merchant with existing Adyen integration and enterprise payment reconciliation needs | Checkout referenced refunds, Standard webhooks and payment accounting report | Captured payment required; `REFUND` not irreversible finality; method/region limits | PSP references and merchant accounting jointly govern; unreferenced refunds need separate approval, not a default agent exit | Contract/method fees, integration/reporting and exception operations need verification |
| Controlled credit-to-cash orchestration | After-sales exception allowed by responsible teams | Business approval, independent debit, one original payment owner and compensation journal | No cross-system atomic guarantee; no blind refund for spent/unrelated credit or unknown outcomes | Application control layer, not a new payment rail or universal refund API | Adds review, reconciliation and outstanding-obligation management; not just one fewer support ticket |

Exposing a mutation or REST tool does not expand business authority. Prefer organization-supported official SDK/HTTP integrations and established provider webhook verification. This topic does not research underlying protocols or claim that MCP, A2A or payment protocols automatically solve refund authorization. Evidence does not establish a cheapest, fastest-arriving or universally available winner.

## ⑤ Cost and benefit: distinguish operations, cash flow and credit liability

The [seven-card report](../reports/2026-12-22-commerce-selection/refund-destinations/index.en.html) supports architecture-readiness review, not production testing, model evaluation or legal certification. Robustness and latency are unmeasured; no fabricated performance bars are drawn. Commercial metrics: `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`.

Budget formulas below **contain no fabricated volume or unit price**:

- `C_ops = C_fixed + N × (c_model + c_tool + c_event + h_review × r_staff) + C_reconcile + C_exceptions`. `N` is a synthetic budgeting case count; populate labor time/rates and unit prices separately. A case can generate multiple queries/events; N is not a provider-call count.
- `C_payment = Σ(actual_refund_operations_i × p_refund_i) + F_original_not_returned + F_other_contract`. Entity/method terms differ. Stripe's body states original processing fees are not returned and refunds may incur fees. No numeric `official_list_price` is quoted here and no cross-vendor price ranking is asserted.
- `L_credit_close = L_credit_open + Credit_issued + Credit_reinstated - Credit_redeemed - Credit_debited - Other_approved_reductions`. Attribute each movement by currency and event. Credit liability is not current cash benefit; finance and applicable rules determine expired/unused-credit accounting.
- `O_customer_close = O_customer_open + Approved_obligations - Satisfied_obligations`. Debiting credit does not itself satisfy an incomplete cash obligation. Failure/reversal requires rechecking O so customer obligations are not lost.
- `B_net = Avoided_verified_service_cost + Incremental_verified_contribution - C_ops - Incremental_payment_cost - Verified_loss`. Establish incremental contribution using an approved, comparable observation design. Credit face value, promised repeat spending and delayed cash outflow are not direct benefit inputs.
- Measure `T_explanation`, `T_authorization`, `T_provider_status` and `T_customer_visible` separately. Agent response latency is not a bank-arrival SLA. Define late-failure observation windows and closure criteria by method/contract; this study invents no duration.

## ⑥ Launch checklist

- [ ] Verify legal entity, region, payment method, shop eligibility and pinned API version; rolling docs are not universal GA.
- [ ] Distinguish new store credit, original-method funds, Stripe billing credits and order refund records.
- [ ] Associate orders with customers and confirm customer-account settings and credit eligibility.
- [ ] Record destination choice, applicable rules, business approval, currency, amount and policy version.
- [ ] Give credit-to-cash its own authority/approval; expose no default over-refund or unreferenced-refund agent exit.
- [ ] Link original order, refund, new credit, debit and PSP references; do not use unrelated credit as conversion authority.
- [ ] Validate required `@idempotent` on 2026-10 `refundCreate`; verify retry rules separately for other mutations/PSPs.
- [ ] Use durable uniqueness, outbox and recovery to prevent your own duplicate submission; disclose POS/dashboard concurrency gaps.
- [ ] Define human reconciliation and approved compensation for insufficient credit, currency errors, debit timeout and later cash failure.
- [ ] Ensure only one payment owner submits for the original payment; never both Shopify and a direct PSP.
- [ ] Verify webhook origin, deduplication, out-of-order/late delivery, replay handling and query fallback; event text is not an execution instruction.
- [ ] Plan sandbox cases for zero-money records, spent credit, pending, requires_action, failure, reversal and concurrent disputes; do not mark unexecuted tests passed.
- [ ] Have finance approve liability, outstanding obligation, original/refund fee and report-reconciliation accounting/tracing.
- [ ] Distinguish record creation, credit issuance, submission, provider success and customer-observed posting in notifications; do not expose detailed refusal reasons.
- [ ] Populate outcomes, price quotes and four-stage latency only from actual evidence; use official provider banking-data flows outside model context.

## Official sources and evidence boundaries

All official bodies below were accessed **2026-12-23 BJT** and support the scoped capabilities/limits cited. There is no indexed-only evidence, production validation or all-region/contract verification. Rolling linked content can change.

- **S1** — Shopify, [Refund to Store Credit](https://shopify.dev/changelog/posts/refund-to-store-credit). Dated 2025-05-20; new customer accounts, customer-associated orders and new credit. The announcement does not authorize merchant overcompensation.
- **S2** — Shopify Admin GraphQL 2026-10, [refundCreate](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/refundCreate). Required-idempotency version boundaries, zero-money record example, `userErrors` and transactions.
- **S3** — Shopify Admin GraphQL 2026-10, [RefundInput](https://shopify.dev/docs/api/admin-graphql/2026-10/input-objects/RefundInput). Destination instructions, presentment currency and default-off special over-refund capability; no enablement steps are provided.
- **S4** — Shopify Admin GraphQL 2026-10, [storeCreditAccountDebit](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/storeCreditAccountDebit). Debit semantics, scope and transaction response, not evidence of atomic conversion.
- **S5** — Shopify Admin GraphQL 2026-10, [StoreCreditAccountDebitUserErrorCode](https://shopify.dev/docs/api/admin-graphql/2026-10/enums/StoreCreditAccountDebitUserErrorCode). Insufficient balance, currency mismatch and other errors.
- **S6** — Shopify, [Idempotent requests](https://shopify.dev/docs/api/usage/idempotent-requests). Same-key/same-parameter retries; APIs define their own support mechanisms.
- **S7** — Stripe, [Refund and cancel payments](https://docs.stripe.com/refunds). Original-method restriction, pending/failed/requires_action, billing credit grants, fees and events; banking timelines are not this study's SLA.
- **S8** — Adyen, [Refund](https://docs.adyen.com/online-payments/refund/). Capture requirement, method limits, `REFUND`, `REFUND_FAILED`, `REFUNDED_REVERSED` and accounting reports.

Original synthetic architecture research, organized with AI assistance. Business, payment and finance owners must review before implementation. State models, controls and formulas are design recommendations, not a vendor-validated solution or compliance advice.
