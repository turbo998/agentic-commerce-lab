# Promotion funding after returns: discount allocation, redemption rollback and cash refund are different ledgers

[中文](retail-promotion-funding-return-allocation-redemption-rollback-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/promotion-funding-returns/index.en.html)

## ① Summary: restoring a campaign budget does not reimburse a customer or settle a sponsor

**Reconcile the incentive, customer payment and funding agreement separately.** Talon.One's return tutorial explicitly leaves the actual refund workflow to the ecommerce application. Its cancellation example restores discount-budget impact but does not undo coupon creation. Voucherify rollback returns redemption capacity and, where applicable, gift-card funds or loyalty points; project policy can keep or revert historical discounts. None of those engine effects, by themselves, establishes a bank refund or a supplier's reimbursement liability. [S1–S4]

**Synthetic case:** a retail campaign combines a merchant discount with a supplier-funded offer. A customer returns only one unit. The agent must propose a correct customer adjustment while the retailer independently determines which promotion effects to reverse and which sponsor claim is contractually eligible.

The supplier-funded agreement is an **architecture assumption requiring a separate real contract**, not a verified native funding/settlement feature of the cited engines. This topic is post-purchase allocation and funding responsibility, not the existing coupon-stacking eligibility topic. No campaign, voucher, customer, refund or claim was operated.

Official primary bodies accessed **2026-12-23 BJT**. Shopify allocation/refund references are pinned **2026-10**; Talon.One behavior depends on campaign/application configuration, Voucherify on rollback policy and single/stacked redemption API. Documentation is not new GA, all-plan access or a legal reimbursement guarantee. `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain explicit `null`, not a model benchmark.

## ② Q1 / Q2 / Q3: preserve the original allocation and identify the party that owes what

### Q1: how should a partial-return amount be attributed to discounts?

Capture the actual original order-line/shipping allocations, currency, quantities, applied incentive references and pricing version—not just coupon text or a headline percentage. Shopify distinguishes the discount application's intention/rules from `DiscountAllocation`, the actual line/shipping discount in shop and presentment currencies. Do not divide a cart discount evenly or recalculate an old sale using today's campaign definition unless the approved returns policy requires that treatment. [S5]

In Talon.One's item-return flow, positions/subpositions identify units and the response can contain `rollbackDiscount`; the campaign-budget impact is reverted. The ecommerce application still must apply the proper refund workflow. If **returns reevaluation** is enabled, the campaign is reevaluated without returned items using **currently configured rules**. Preserve both the original effect and reevaluation output; a current rule change is not proof of what the buyer originally paid. [S1]

Customer adjustment must account for the original net paid allocation, applicable shipping/tax/duty rules, exchanges, previous refunds and any other relevant lawful adjustments. Neither restored promotion budget nor supplier funding percentage alone determines the amount a customer should receive.

### Q2: does rollback reverse every benefit or preserve order history?

No universal behavior exists. Talon.One's official cancellation tutorial rolls back discount and redeemed-coupon effects, while a **newly created coupon remains redeemable** and its coupon-creation budget remains consumed. Explicitly decide how any retained follow-on benefit affects campaign operations; do not silently count all creation capacity as restored. [S2]

Voucherify's single-redemption rollback endpoint is for **non-stacked** redemptions; parent stackable redemptions have a separate rollback endpoint. The single endpoint documents an **up-to-three-month** rollback window, a rollback history entry and restoration of one redemption to the pool. Gift-card credit/loyalty-point restoration is not a return to a customer's original bank/card account. Do not apply that single-endpoint window or exact behavior to every other Voucherify API without checking its contract. [S3]

Voucherify project rollback policy can **Revert** applied discounts and set the engine order status to Canceled, or **Keep** them and preserve order history/status. This is the promotion engine's record, not proof that the OMS cancelled the commercial order or the PSP refunded money. Fix the intended policy before integration; reconcile actual effects rather than assuming rollback always destroys or always retains allocations. [S4]

### Q3: how should supplier funding and customer refunds be settled?

Keep a separate approved funding record: sponsor/legal entity, campaign and eligible order lines, covered consideration, tax/currency treatment, claim evidence, return/clawback terms, caps and settlement references. These are **proposed application/contract fields**, not a common vendor API or a claim that the cited engines adjudicate liability.

Customer restitution follows the merchant's obligations and approved returns policy. Sponsor reimbursement follows the actual funding agreement. A returned item might reduce an eligible claim, preserve a fixed marketing contribution or require a later credit memo; the documentation reviewed does not decide which. Use contract evidence and finance approval, not a model-invented sponsor split. Keep disputed sponsor amounts separate from customer-facing refund state.

Reconcile engine rollback, payment refund and funding adjustment with separate unique operation identities. If rollback succeeds and payment is pending/failed, retain the customer obligation; do not replay all effects or restore benefit twice. Shopify's Refund reference warns that object existence is not returned money: inspect associated transactions. A refund-provider result also does not prove a sponsor credit was settled. [S6]

## ③ Three diagrams: funding decision, architecture and authorization/order sequence

These are text-labelled logical roles; no invented vendor icons are used.

### Partial-return allocation decision tree

```mermaid
flowchart TD
    A["Synthetic promotion-backed partial return"] --> B["Read original allocations, paid amounts and prior adjustments"]
    B --> C{"Approved return and original evidence complete?"}
    C -->|No| D["Hold for customer-service and finance review"]
    C -->|Yes| E["Calculate customer obligation under actual policy"]
    E --> F["Choose configured incentive rollback or retention"]
    F --> G["Read engine effects and retained benefits"]
    E --> H["Approve distinct payment refund"]
    B --> I{"Separate sponsor agreement establishes adjustment?"}
    I -->|Yes| J["Approve claim or clawback with evidence"]
    I -->|No or disputed| K["Keep sponsor amount unresolved"]
    G --> L["Reconcile three ledgers independently"]
    H --> L
    J --> L
    K --> L
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Customer service and finance"] --> A["Agent allocation proposal"]
        C["Approved returns policy and sponsor contract"] --> P["Authority and eligibility validator"]
        A --> P
    end
    subgraph DP["Commercial data plane"]
        O["Original order and allocation snapshot"] --> P
        P --> L["Return and adjustment ledger"]
        L --> I["Talon.One or Voucherify incentive adapter"]
        L --> R["Merchant payment-refund adapter"]
        L --> S["Separate sponsor claim and credit workflow"]
        I --> E["Actual rollback and retained-benefit evidence"]
        R --> T["Actual refund transactions"]
        S --> F["Approved claim and settlement evidence"]
        E --> Q["Cross-ledger reconciliation"]
        T --> Q
        F --> Q
        Q --> L
    end
```

### Authorization, order return and funding sequence

```mermaid
sequenceDiagram
    participant C as Customer
    participant A as Agent
    participant P as Policy and finance service
    participant I as Promotion engine
    participant R as Refund adapter
    participant S as Sponsor ledger
    C->>A: Return one eligible order unit
    A->>P: Original allocations and proposed adjustment
    P->>P: Validate buyer obligation and separate funding contract
    P->>I: Approved incentive-specific rollback or retention
    I-->>P: Actual effects, budget impact and retained benefits
    P->>R: Separate approved refund operation
    R-->>P: Current and later transaction evidence
    opt Funding contract requires adjustment
        P->>S: Approved claim reduction or credit evidence
        S-->>P: Actual claim and settlement state
    end
    P-->>C: Customer refund status only from payment evidence
    P->>P: Keep unresolved sponsor and engine exceptions separate
```

## ④ Comparison matrix: select the correct ledger and reversal contract

| Route / ledger | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Original commerce discount allocations | Establish what each line/shipping charge actually received | Original quantities, currencies, application references and allocated amounts | Intention/percentage not actual allocation; stale rules and partial units | Pricing/order evidence, not sponsor liability or PSP transfer | Snapshot/storage, commerce integration and reconciliation |
| Talon.One return/cancellation effects | Reconcile item/session incentives and campaign budgets | Unit identity, original effects, configured returns reevaluation and rollback handling | Current rules can affect reevaluation; coupon creations may survive cancellation | Promotion effects; ecommerce app still executes customer refund | Applicable platform terms, effect processing and retained-benefit cost |
| Voucherify redemption rollback | Restore permitted redemption/gift/loyalty state | Correct single/stacked endpoint, original redemption and project rollback policy | Single endpoint's three-month window; Keep/Revert differ; engine status not OMS status | Incentive balances/history, not original-method cash | Applicable plan/API terms, restoration and exception operations |
| Customer payment refund | Satisfy approved customer restitution | Original payment, actual net obligation, unique refund and transaction evidence | Pending/failure, earlier refunds, tax/shipping and currency; no automatic replay | Merchant/customer financial obligation | Contracted processing/retained fees, finance and support |
| Sponsor claim / funding credit | Reconcile an independently agreed commercial contribution | Signed terms, eligibility, caps, evidence, claim and credit references | No verified universal rule or engine liability adjudication; disputes require finance | Separate commercial contract; not derived solely from campaign name | Funding borne by each party, claim review, settlement and verified losses |

## ⑤ Cost and benefit: distinguish discount face value, customer cash and sponsor recovery

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/promotion-funding-returns/index.en.html) is synthetic; `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned allocation/rollback cases were not executed.

- `Customer_return_obligation = Policy_approved_adjustment(original_net_allocations, returned_units, tax_shipping_rules, prior_refunds, exchanges)`. This is a decision function, not a fabricated universal prorating rule.
- `Net_campaign_consumption = Applied_engine_budget_effects - Confirmed_reverted_effects`, by budget type. Coupon creation and discount budgets must not be summed as if they were the same unit.
- `Sponsor_receivable = Contract_eligible_approved_claims - Agreed_return_adjustments - Applied_sponsor_settlements`; an engine rollback is not itself a sponsor payment.
- `C_total = Platform_and_integration + Merchant_borne_incentives + Returns_and_payment_operations + Funding_reconciliation + Retained_follow_on_benefits + Exceptions`, avoiding double-counting sponsor-funded amounts.
- `B_net = Verified_incremental_margin + Verified_funding_recovery - Incremental_cost - Verified_loss`; no lift, ROI, adoption or success rate was measured.

**Official price lists:** no numeric Talon.One, Voucherify, Shopify, PSP or supplier-funding tariff was verified/quoted. Obtain the actual plan, API, payment and funding contracts. Official prices, synthetic usage and real claims/statements must stay separate; unknown amounts are not zero.

## ⑥ Launch checklist and official sources

- [ ] Preserve original line/shipping discount allocations and shop/presentment currencies.
- [ ] Link return units to original incentive effects and previous adjustments.
- [ ] Distinguish application intent from actual allocated discount.
- [ ] Approve the customer return calculation under actual tax/shipping/exchange policy.
- [ ] Check Talon.One returns reevaluation and which rule version is used.
- [ ] Preserve original and reevaluated effects rather than rewriting sale history.
- [ ] Track coupon creations and retained follow-on benefits separately from discount budget.
- [ ] Choose Voucherify single or stacked rollback contract explicitly.
- [ ] Verify endpoint-specific rollback time limits and gift/loyalty restoration meaning.
- [ ] Review Keep/Revert policy and engine-order versus OMS-state boundaries.
- [ ] Require actual sponsor terms before calculating funding claims or clawbacks.
- [ ] Use independent unique identities for engine, payment and sponsor adjustments.
- [ ] Reconcile actual refund transactions and retain pending/failed obligations.
- [ ] Plan partial units, rule changes, retained coupons and one-ledger-only success without reporting unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Talon.One: return individual items](https://docs.talon.one/docs/dev/tutorials/partially-return-a-session): unit rollback, campaign impact, current-rule reevaluation and separate ecommerce refund.
- **S2** [Talon.One: cancel a session with campaign budgets](https://docs.talon.one/docs/dev/tutorials/roll-back-effects): discount/redemption rollback versus retained coupon creation.
- **S3** [Voucherify: rollback redemption](https://docs.voucherify.io/api-reference/redemptions/rollback-redemption): single-redemption scope, three-month limit, redemption capacity and gift/loyalty restoration.
- **S4** [Voucherify: stacking rules, rollback policy](https://docs.voucherify.io/orchestrate/stacking-rules): Keep versus Revert; cited for post-purchase record behavior, not a repeated stacking comparison.
- **S5** [Shopify 2026-10 DiscountAllocation](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/DiscountAllocation): actual line/shipping allocations and currencies.
- **S6** [Shopify 2026-10 Refund](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/Refund): financial record versus actual refund transactions.

AI-assisted original synthesis. No bulk copying or financial operations. Customer restitution, sponsor contracts and production accounting require accountable review.
