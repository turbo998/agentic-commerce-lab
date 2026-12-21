# Enterprise procurement cards: composing Stripe Issuing, Lithic, Marqeta and SPTs

**Language**: English | [中文](enterprise-agent-virtual-card-spend-controls-selection-faq.md)  
**Shift**: December21,2026 · Round20  
[H5](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/index.en.html)

## ① 📌 Conclusions

**Virtual cards and Shared Payment Tokens are not mutually exclusive.** Card programs govern funding/cards/authorization; SPTs constrain seller credentials. Commerce protocols, network tokens and enterprise approval occupy other layers.

| Need | Preferred path | Gate |
|---|---|---|
| Existing Stripe card program | Issuing controls/real-time auth | Program/region/balance/control/fallback |
| Custom issuing rules/authorization | Lithic Rules/ASA | New versus legacy semantics/scope/windows/balances |
| Card program/JIT funding | Applicable Marqeta model | Gateway versus Managed JIT/defaults/timeouts/recovery |
| Compatible programmatic sellers | Issuing→PaymentMethod→SPT | Private-preview conversion/access; both card and SPT controls |

No actual cards/card data/tokens/authorizations/payments. Correctness/latency/fees/gains `not_measured`.

## ② 🎯 Q&A

### Q1: Does a seller-limited SPT replace issuing controls?

No. In Stripe's documented combination, Issuing funds the purchase, the buyer-owned PaymentMethod stays with the buyer, and the seller redeems a scoped SPT. Charges still traverse Issuing authorization before capture/settlement.[S1]

Card policies govern ongoing spend/category/lifecycle; SPT governs seller/currency/amount/expiry. Both apply. It is not intrinsically single-use: the guide says usable until expiration/revocation or **cumulative captured payments reach max**.[S1]

This requires Issuing, buyer/seller profiles, compatible programmatic sellers, private-preview conversion and the specified version prerequisites.[S1] A card-entry form does not establish SPT support; do not hand PAN/CVC to models as a generic integration shortcut.

### Q2: Can an LLM read contracts and wait for approval inside real-time auth?

Do not put unbounded reasoning/human approval on this synchronous path. Stripe requires a response within2 seconds, then applies configured timeout/Autopilot behavior; native controls or insufficient balance may decline before a custom request.[S2][S3]

Lithic recommends3 seconds, with no-response decline at6. The documented Marqeta Gateway JIT standard deadline is3 seconds, subject to its configured fallback modes.[S4][S5] **These are documented windows, not comparative p95 or SLAs.**

Prepare procurement/approval first; deterministic services read trusted policy/state during authorization, then reconcile actual events. Stripe approved=true can coexist with webhook timeout/error and fallback approval, not proof your custom engine ran.[S2] Preserve decision origin.

### Q3: Do MCC/monthly limits establish SKU approval and exact balances?

No. MCC is merchant category, not approved SKU/vendor/PO scope. Enterprise systems must map the transaction to actual approved suppliers/orders. Stripe merchant-ID controls remain private preview.[S3]

Stripe documents best-effort aggregation delays and later tips/fees exceeding limits; Lithic velocity is eventually consistent and not balance/reconciliation-grade.[S3][S6] Reconcile approvals/holds/clearing/refunds/budgets separately. One velocity rule is not an absolute zero-overrun promise.

Migrations differ: Lithic's new Velocity Limit zero blocks applicable authorizations, unlike legacy zero semantics; new programs should use new rules, not assume historical defaults.[S6][S7] Verify scopes/timezones/currency/refund counters per product.

## ③ 🧭 Architecture

Separate issuer/funding, scoped credentials and seller interfaces.

```mermaid
flowchart TD
    A["Enterprise agent purchase"] --> B["Approved vendor/PO/budget/role"]
    B --> C{"Issuing program"}
    C --> S["Stripe Issuing"]
    C --> L["Lithic Rules/ASA"]
    C --> M["Applicable Marqeta JIT/controls"]
    S --> D{"Compatible seller/conversion access?"}
    D -->|Yes| T["Issuing→PaymentMethod→SPT"]
    D -->|No| H["Approved secure payment/human step"]
    T --> P["Card policy AND token scope"]
    L --> P
    M --> P
    P --> R["Original auth/capture/clearing/refund reconciliation"]
```

The model is not the synchronous authorization SLA.

```mermaid
flowchart LR
    Agent["Procurement proposals/evidence"] --> Approval["Enterprise approval/deterministic policy"]
    Approval --> Ledger["Trusted budget/in-flight/card lifecycle"]
    Ledger --> Auth["Synchronous decision service"]
    Issuer["Issuer requests/native checks"] --> Auth
    Auth --> Issuer
    Issuer --> Events["Original decision/source/clearing/refunds"]
    Events --> Reconcile["Funds/PO/AP reconciliation"]
    Reconcile --> Ledger
```

Late local approval is not necessarily network approval.

```mermaid
sequenceDiagram
    participant Buyer as Enterprise owner
    participant Agent
    participant Gate
    participant Issuer
    participant Seller
    Buyer->>Gate: Approve supplier/order/budget scope
    Agent->>Seller: Supported purchase request
    Seller->>Issuer: Payment/card authorization
    Issuer->>Gate: Applicable synchronous request
    Gate-->>Issuer: Timely trusted deterministic decision
    Issuer-->>Gate: Original result/fallback source
    Gate->>Gate: Reconcile correct holds/reversals
    Issuer-->>Gate: Later capture/clearing/refund
    Gate-->>Agent: Actual procurement/funds receipt
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Control/operations | TCO |
|---|---|---|---|---|
| Stripe Issuing | Existing card program | Cards/holders/balances/controls/auth/events | Categories not SKUs; MID preview; aggregation/clearing/fallback | Program/cards/processing/FX/funding/reconciliation/support |
| Lithic | Custom program rules/auth | Rules/ASA/scopes/balances/events | Velocity not balance; zero/default/window migration; prechecks | Program/bank/platform/real-time service/balances/disputes |
| Marqeta | Program/JIT funding | Defaults/authcontrols/Gateway or Managed | Timeout/fallback/accounting recovery; modes differ | Program/funding/processing/JIT/recovery |
| Issuing + SPT | Compatible agent procurement | Preview conversion/buyer PM/seller profile/scoped grant | Not card replacement; eligibility; cumulative cap not single-use | Issuing and transaction/integration terms |
| Network token/protocol layers | Network/seller ecosystem | Applicable provider/network/protocol | Visa/Mastercard/SPT/UCP not mutually exclusive peers | Actual network/PSP/platform terms |

Stripe says card SPTs may use Mastercard Agent Pay/Visa Intelligent Commerce network programs on your behalf.[S8] Product names alone do not form a four-way choice or universal availability guarantee.

## ⑤ 🧪 Evidence plan, TCO and seven cards

```text
Plan:unsupported seller/preview missing/vendor mapping/category versus SKU
     /rule migration/timeout-fallback/duplicates/final amounts/refunds/windows-currency
TCO = program/cards/bank/funding + transactions/FX/disputes
    + deterministic low-latency auth + budget/holds/clearing/PO reconciliation + recovery
Actual p95/fallback/overrun/false-decline rates/fees/savings:not_measured
```

Do not chart documented windows as measured latency or copy third-party program prices as global list rates.

[H5](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/procurement-virtual-cards/index.en.html) cover missing conversion access, approved-with-timeout and new-rule zero. Readiness, not payment/security benchmarks.

**Daily watch**: This shift verified Issuing→SPT preview, merchant-ID preview and Lithic new-rule/default changes.[S1][S3][S6][S7] Not a same-day launch or production-onboarding guarantee.

## ⑥ 🛠️ Launch checklist

- [ ] Confirm enterprise/region/program/funding/business admission.
- [ ] MCC/models do not replace vendor/SKU/PO approval.
- [ ] Assign card/budget/SPT/seller-protocol authorities.
- [ ] Verify conversion/seller/preview/version prerequisites.
- [ ] SPT is not intrinsically single-use; keep card/long-lived credentials out of models.
- [ ] Use timely deterministic authorization, not unbounded reasoning/human waits.
- [ ] Observe native declines/balance failures/timeouts/fallback sources.
- [ ] Windows are not p95/end-to-end SLAs.
- [ ] Test zero/null/scope/window/currency semantics.
- [ ] Reconcile budgets/holds/velocity/clearing/refunds separately.
- [ ] Distinguish Marqeta Gateway/Managed/default modes.
- [ ] Recover late/duplicate/reordered decisions/holds idempotently.
- [ ] Hand required customer actions to trusted flows, never bypass them.
- [ ] Authorize actual card/token/transaction/production trials separately.

**Official sources, accessed December22 BJT**

- [S1 Issuing-backed SPT](https://docs.stripe.com/issuing/agents/programmatic-checkout.md?locale=en-US)
- [S2 Stripe auth/fallback](https://docs.stripe.com/issuing/controls/real-time-authorizations.md?locale=en-US)
- [S3 Stripe controls](https://docs.stripe.com/issuing/controls/spending-controls.md?locale=en-US)
- [S4 Lithic ASA](https://docs.lithic.com/docs/auth-stream-access-asa)
- [S5 Marqeta timeouts](https://www.marqeta.com/docs/developer-guides/managing-timeouts); [controls](https://www.marqeta.com/docs/core-api/authorization-controls)
- [S6 Velocity Rules](https://docs.lithic.com/v1.0/docs/velocity-limit-rules)
- [S7 Legacy limits](https://docs.lithic.com/docs/spend-limits)
- [S8 SPT/network programs](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent&locale=en-US)

The official H5 Microsoft icon identifies reference procurement ERP Supply Chain Management, not an issuer/network product. AI-assisted research; no actual cards/transactions.
