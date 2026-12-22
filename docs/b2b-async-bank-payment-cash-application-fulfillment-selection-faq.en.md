# Asynchronous B2B bank payments: cash application before fulfillment release

[中文](b2b-async-bank-payment-cash-application-fulfillment-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/async-bank-fulfillment/index.en.html)

## ① Summary: checkout completion, received cash and this order being paid are different facts

**Separate bank-debit authorization, asynchronous payment status, cash allocation and fulfillment authority.** Shopify ACH Direct Debit B2B orders stay payment-Pending while processing. Stripe delayed methods can complete Checkout before payment succeeds. Stripe bank-transfer cash balance can receive money that is not yet applied to the intended invoice. An agent must not translate any one of these events into an unconditional “paid; ship now.” [S1–S5]

The **synthetic case** is a wholesaler selling ordinary office/retail supplies. A buyer places an ACH order and asks for immediate dispatch; another sends one bank transfer for several invoices, including an older debt. Support needs to explain the status and route an approved release decision without inventing a bank guarantee or reallocating cash on its own.

This topic addresses **order-level cash application and fulfillment release**. It does not repeat bank-fraud scoring, instant-payment rebates, credit underwriting/factoring or supplier-bank-change approval. No bank account, payment, invoice or shipment was operated. `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`, not a model benchmark.

Evidence accessed **2026-12-23 BJT**. Sources are rolling official documentation; this study establishes no new launch/GA date. Shopify's cited ACH route requires a US store, USD, a US buyer bank account, active post-trial subscription, completed Shopify Payments verification and **more than 100 fulfilled orders**. Do not copy those merchant requirements onto Stripe: its ACH guide lists a different supported-business-location matrix, with Canada explicitly private preview. Verify actual entity/account access separately. [S1][S2]

## ② Q1 / Q2 / Q3: name the state and the party authorized to release goods

### Q1: does a linked bank account, accepted mandate or completed checkout prove funds are available?

**No.** Bank verification establishes an account-verification result; the debit mandate authorizes collection under agreed terms. Neither proves successful collection, irrevocability or shipment authority. Shopify says vaulted bank use still needs the required customer approvals, including draft-order debits. Stripe similarly requires payment authorization and verification. Keep sensitive bank details in approved provider flows, not chat. [S1][S2]

Shopify documents up to **four business days** for ACH success/failure confirmation and Pending payment status until fully processed; payout follows the merchant's separate schedule. Stripe ACH is also delayed and non-guaranteed, with standard and eligible faster settlement options. Those are provider timing descriptions, not an agent latency result, universal payout SLA or proof that late disputes cannot happen.

For Stripe Checkout, read the current Session and `payment_status` server-side. The fulfillment guide distinguishes `checkout.session.completed` from `checkout.session.async_payment_succeeded` / `async_payment_failed` for delayed methods. The same idempotent fulfillment evaluator can receive multiple/concurrent triggers; it must inspect current state before releasing once. A browser success URL alone is insufficient and may never be visited. [S3]

### Q2: if cash arrived in a virtual account, why might the new order still be unpaid?

Stripe bank transfer is a **customer push** into a virtual account/cash balance; ACH Direct Debit is an authorized **pull**. A buyer can push too much, too little or a batch amount. Incoming cash is not automatically proof that the selected order is fully paid, and the same money cannot be applied twice. [S4]

The cash-balance reconciliation guide documents automatic matching by references, then other matching/funding rules. Available same-currency balance can include previous transfers, and later steps can allocate to older invoices/PaymentIntents rather than the newest cart. Partial funding and invoice behavior differ by settings; Connect invoices have their own limitations. A remittance note or model inference does not override actual allocation. [S5]

Record customer/legal entity, currency, incoming transaction, invoice/PaymentIntent allocation and remaining due. For manual mode, require authorized cash-application decisions and refreshed balances; choosing manual reconciliation is a finance-policy change, not an agent convenience. A missing reference, intermediary-fee deduction, wrong customer, ambiguous batch or overpayment goes to finance review. Never copy account details from untrusted remittance text into a new payment instruction.

### Q3: when should the order be released, and what if a return/dispute arrives later?

Define a merchant-approved release policy based on **current payment evidence plus residual-risk acceptance**. “Wait for succeeded” can reduce pending-payment exposure but is not a guarantee of no later return/dispute. Shipping while Pending is a separately approved credit/exposure decision; model confidence, available-balance snapshots and a customer promise do not authorize it.

Track `order`, `payment`, `cash_allocation`, `inventory_reservation`, `fulfillment_release`, `shipment` and `payout` separately. A payment wait does not automatically reserve inventory or extend a supplier quote. Define reservation expiry, customer communication, cancellation and reapproval when stock/price changes. SaaS entitlement provisioning follows an equivalent explicit release policy, not a generic Checkout-completed trigger.

If failure arrives before release, keep the financial hold and offer an approved retry/payment choice after checking the original attempt. After shipment, retain the receivable and escalate collections; do not mark shipped goods “unfulfilled” to erase exposure or debit a saved account again without authority. Coordinate refunds with disputes to avoid double credit. Stripe says ACH disputes invalidate the associated mandate and final ACH disputes cannot be contested through the network; late-return authorization inquiries are a distinct workflow. Shopify has its own evidence/deadline flow. Do not transfer a card dispute playbook or a provider-specific process across routes. [S1][S2]

## ③ Three diagrams: release decision, architecture and authorization/order sequence

These are logical responsibility boxes, not vendor icons. Every branch is expressed in text.

### Payment and fulfillment decision tree

Check payment type and order allocation before applying an approved release rule.

```mermaid
flowchart TD
    A["Synthetic B2B order"] --> B{"Bank debit or buyer-push transfer?"}
    B -->|Debit| C["Verify mandate and current asynchronous status"]
    B -->|Push| D["Verify incoming cash and actual invoice allocation"]
    C --> E{"This order has sufficient valid payment evidence?"}
    D --> E
    E -->|No or unknown| H["Financial hold and finance review"]
    E -->|Yes| F{"Residual risk, stock and scope approved for release?"}
    F -->|No or changed| H
    F -->|Yes| G["Unique fulfillment release"]
    G --> I["Continue return/dispute and receivable monitoring"]
```

### End-to-end architecture

Payment truth, cash application and fulfillment authority are independent services with a shared order correlation.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer and operations"] --> A["Agent explains status"]
        A --> P["Mandate, policy and release approval"]
    end
    subgraph DP["Payment and order data plane"]
        C["Checkout or invoice"] --> O["Order and attempt ledger"]
        B["Bank debit or transfer provider"] --> E["Verified events and status queries"]
        E --> L["Payment and cash-allocation ledger"]
        F["Finance reconciliation"] --> L
        L --> V["Deterministic release evaluator"]
        P --> V
        S["Stock reservation and current order scope"] --> V
        V --> Q["Unique release outbox"]
        Q --> W["Warehouse or entitlement service"]
        W --> O
        E --> R["Returns, disputes and receivables"]
    end
    O --> U
    R --> U
```

### Authorization and order sequence

An asynchronous event prompts re-evaluation; it does not carry a free-standing instruction to ship.

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant P as Policy and approval service
    participant X as Payment provider
    participant L as Cash and order ledger
    participant F as Fulfillment service
    B->>A: Place order and choose bank payment
    A->>P: Current order and payment proposal
    P-->>B: Mandate/payment terms and processing expectations
    B->>X: Authorize debit or initiate approved transfer
    X-->>L: Checkout complete or incoming-cash evidence
    L->>L: Record pending state; verify order allocation
    X-->>L: Later success/failure and current state
    L->>P: Re-evaluate payment, allocation, stock and risk
    alt Current policy authorizes release
        P->>F: Unique authorized release
        F-->>L: Release/shipment evidence
    else Pending, underpaid, ambiguous or changed scope
        P-->>B: Explain hold and approved next steps
    end
    X-->>L: Possible later return/dispute
    L-->>P: Preserve receivable and route human exception
```

## ④ Comparison matrix: collection, allocation and release are different integration choices

| Route | Fit | Integration | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Shopify ACH Direct Debit B2B | Eligible US Shopify merchant and US-bank/USD buyer | Shopify Payments eligibility, approved mandate, order payment state and fulfillment hold | Non-guaranteed; Pending processing; refunds/disputes can overlap | Shopify order/payment workflow, not generic bank-transfer cash application | Processing terms, retained fees, failure/dispute costs and support |
| Stripe ACH Direct Debit | Eligible Stripe entity collecting authorized US-bank payments | Verification/mandate, PaymentIntent/Checkout state, delayed events and deduplication | No manual capture; processing and later disputes; business-location eligibility differs from Shopify | Pull collection, not instant guaranteed payment or trade-credit underwriting | Method/entity contract, verification/operations, returns and reconciliation |
| Stripe bank-transfer cash balance | Buyer-push and batched B2B invoice payments | Virtual-account instructions, customer/currency ledger, actual automatic/manual allocations | Over/underpayment, incorrect references, previous funds, USD reversals and international-wire limits | Received cash, allocated payment and payout remain distinct | Rail/cross-border terms, intermediary deductions, finance workload and refunds |
| Merchant-approved early release | Existing commercial credit policy permits shipment before final collection evidence | Explicit approver, exposure limit, receivable and exception process | Merchant accepts risk; not a PSP guarantee or model discretion | Separate fulfillment/credit decision layered over payment collection | Working capital, expected loss and collections; all require actual inputs |

No evidence establishes zero-return bank rails or a universal fastest/cheapest route. A different payment method must not create a duplicate payment while the original is unresolved.

## ⑤ Cost and benefit: include working capital and reconciliation, not just rail fees

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/async-bank-fulfillment/index.en.html) is synthetic architecture review: `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No test payments, cash applications or shipments were executed.

- `C_collection = Fixed_contract + Σ(N_operation × p_operation) + Actual_failure_cost + Actual_dispute_cost + C_verification + C_reconciliation + C_support`. Do not assume one order equals one bank operation or one fee.
- `Exposure_open = Released_goods_or_service_value - Confirmed_recoveries - Approved_adjustments`, by customer/currency and accounting policy. A later payment return can reopen exposure; a shipment record cannot remove it.
- `C_working_capital = Σ(Amount_funded × Annual_funding_rate × Days_funded / Day_count_basis)`. Use finance-approved rates/day count and measured funding intervals, not a fictional settlement guarantee.
- `B_net = Verified_fee_savings + Verified_avoided_work - Incremental_collection_cost - Funding_cost - Verified_loss`. Compare equivalent payment/risk scopes; a cheaper fee does not prove a cheaper fulfilled order.
- Measure buyer submission, provider confirmation, allocated payment, fulfillment release and bank payout separately. Provider “up to” timing is not a measured p95.

**Official price lists:** the accessed Shopify ACH page quotes **USD 4** for a failed debit and **USD 15** when the bank upholds a dispute; processing terms are separate and must be checked for the merchant. These are vendor list terms, not synthetic failure counts or observed losses. This study quotes no numeric Stripe method/verification fee. Obtain current entity/volume terms and keep all usage assumptions separate. [S1]

## ⑥ Launch checklist and official sources

- [ ] Verify actual merchant entity, geography, currency, plan and payment-method eligibility.
- [ ] Distinguish customer-push transfer from mandate-based debit.
- [ ] Keep mandate/account verification separate from payment success and release authority.
- [ ] Use hosted/approved bank flows; do not place bank details in model context.
- [ ] Read current Checkout payment status and handle delayed success/failure events.
- [ ] Verify provider events with established libraries, deduplicate and handle concurrent delivery.
- [ ] Make fulfillment release idempotent by order/payment scope, not only webhook event ID.
- [ ] Confirm actual invoice/PaymentIntent cash allocation and remaining due.
- [ ] Govern manual reconciliation, over/underpayment, wrong references and batch ambiguity.
- [ ] Define stock-reservation expiry separately from payment waiting.
- [ ] Require explicit credit/risk approval for early shipment or entitlement.
- [ ] Retain receivables and customer obligations after late failures/returns.
- [ ] Coordinate disputes/refunds and re-check mandate validity before further debits.
- [ ] Plan duplicate, missing, late and out-of-order events plus underpaid/older-invoice cases; do not report unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Shopify ACH Direct Debit for B2B](https://help.shopify.com/en/manual/payments/shopify-payments/local-payment-methods/ach.md): eligibility, Pending, mandate, timing and separately labeled failure/dispute fees.
- **S2** [Stripe ACH Direct Debit](https://docs.stripe.com/payments/ach-direct-debit): entity/preview qualifiers, delayed non-guaranteed collection, mandates and dispute lifecycle.
- **S3** [Stripe Checkout fulfillment, full-page variant](https://docs.stripe.com/checkout/fulfillment.md?ui=full-page): current-state checks, concurrent/idempotent fulfillment and asynchronous events.
- **S4** [Stripe bank transfer payments](https://docs.stripe.com/payments/bank-transfers): buyer push, customer cash balance, supported routes and reversal/refund qualifiers.
- **S5** [Stripe cash-balance reconciliation](https://docs.stripe.com/payments/customer-balance/reconciliation): actual allocation, automatic/manual behavior, partial funding and Connect qualifiers.

AI-assisted original synthesis. No real financial instructions, customer data or commercial actions. Finance, credit and fulfillment policies require human approval.
