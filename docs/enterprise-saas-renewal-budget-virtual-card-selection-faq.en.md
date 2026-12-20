# Enterprise SaaS renewals: purchasing authority, budgets and virtual cards

**Language**: English | [中文](enterprise-saas-renewal-budget-virtual-card-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 12  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/enterprise-renewal/index.en.html)  
**Evidence**: Official sources and `synthetic` procurement cases; costs, approval efficiency and payment success are `not_measured`.

## ① 📌 Selection conclusions

**Purchasing approval, enterprise budgets and card controls are different authorities.** Bind renewal to supplier, contract version, period, seats, currency and amount scope. A chargeable card is not renewal permission.

- **ERP procurement**: Keep agreements, PO and AP; inherited-price requisitions are not commitment reservations.[S1]
- **Recurring operational spend**: Consider purchasing cards/shared funds and separate continuity from personal employee permissions.[S2][S3]
- **Custom Issuing**: Verify controls, previews and aggregation; retain independent contract/budget ledgers.[S4]
- **Standing authority**: Explicitly approved periods/scopes can renew; changes outside scope require policy-defined approval, not model discretion.

**Capability watch**: Dynamics docs, updated November 12, 2026, state that Max is enforced applies to PO lines, not requisitions; requisitions do not reserve commitment quantity/value.[S1] Brex currently documents a P-card Budgets limitation; limits do not imply every budget feature.[S3]

## ② 🎯 Business and architect Q&A

### Q1: Can last year's software approval cover this year's price increase?

Only if valid authority covers the current entity, period, items/seats and amount. A prior payment, old employee card or familiar vendor is not unlimited authority.

Check contract and budget separately. Dynamics agreements have validity and commitments; configured Max rules govern related POs, while requisitions can inherit prices without reserving capacity.[S1] Broken fixed-price agreement links must not silently escape commitment tracking.

### Q2: How do Ramp, Brex P-cards and Stripe Issuing differ?

Ramp funds/Spend Programs organize team and card controls, with roles/company approval governing requests and changes.[S2] Brex P-cards target recurring vendor/department spend and ownership-transfer continuity, distinct from employee and limit cards.[S3]

Stripe provides card/cardholder controls with merchant-ID preview and best-effort aggregation up to 30 seconds.[S4] MCC is not supplier legal identity; card limits are not atomic concurrent budgets. Choose by access/control model, then confirm commercial costs—not assumed global equivalence.

### Q3: How do offboarding and card expiry preserve both security and continuity?

Revoking personal access and honoring approved corporate procurement are separate. Use departmental ownership, purchasing cards/funds and contract accountability rather than one employee login as the only renewal dependency.

Follow provider rights for transfers/replacements/locks/termination. An agent cannot raise limits or change merchants to avoid declines. Unknown outcomes read original payment/order/invoice, preserving consistent reservations. Card termination is not supplier cancellation.

## ③ 🧭 Visual architecture

Verify authority and contract before funding tools.

```mermaid
flowchart TD
    A["Enterprise renewal"] --> B{"Valid approval covers current scope?"}
    B -->|No| C["Procurement/finance reapproval"]
    B -->|Yes| D["Contract, seats, period and budget checks"]
    D --> E{"Supplier payment path"}
    E -->|Invoice terms| F["ERP PO/AP"]
    E -->|Online card| G["P-card / funds / Issuing"]
    F --> H["Order, invoice and money readback"]
    G --> H
```

Budgets and card controls supply independent evidence.

```mermaid
flowchart LR
    A["Renewal proposal"] --> C["Supplier/contract/period authority"]
    C --> H["Standing approval or human signoff"]
    H --> B["Budget reservation ledger"]
    B --> P["PO / P-card / funds"]
    P --> V["Supplier subscription/invoice"]
    V --> R["Money/entitlement reconciliation"]
    R --> E["Department owner / finance / support"]
```

Unknown payments do not release and repurchase automatically.

```mermaid
sequenceDiagram
    participant Agent
    participant Policy as Contract/approval
    participant Budget
    participant Pay as Funding tool
    participant Vendor
    Agent->>Policy: Current entity, seats, period and amount
    Policy->>Budget: Reserve approved scope only
    Budget->>Pay: Bounded renewal operation
    Pay->>Vendor: Supported payment
    alt Unknown result
        Budget->>Pay: Original payment readback
        Agent->>Vendor: Original subscription/invoice readback
        Note over Budget: No duplicate release/purchase
    else Verified result
        Pay-->>Budget: Settle or policy-governed release
        Vendor-->>Agent: Actual subscription/entitlements
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration effort | Authority boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Dynamics agreement/PO/AP | Contract commitments/invoice terms | ERP maps and approval | Effective agreement, commitment and PO policy; not requisition reservation | ERP/supplier AP | License + integration/review, unverified |
| Ramp funds/programs | Team online/shared spend | Qualification, roles and policy | Funds/cards/users/approval; not ERP contract replacement | Eligible businesses and spend paths | Agreement, FX and operations, `not_measured` |
| Brex P-card | Recurring vendor/department spend | Card type, owner and accounting | Distinct employee/limit cards; documented Budgets limitation | Account/product-specific | Agreement/operations, unmeasured |
| Stripe Issuing | Custom procurement controls | Program, funding and authorization | Caps, merchant preview and delayed aggregation; separate atomic budgets | Issuer/region/merchant eligibility | Issuing/funding/FX/operations, unmeasured |
| Copilot Studio / Foundry | Requests/explanation/orchestration | Platform/models/connectors | Cannot widen approval, raise limits or change supplier | Configured ERP/card/vendor APIs | Platform + models + tools, unmeasured |

Purchasing/funding architecture, not credit underwriting or personal card advice.

## ⑤ 🧪 Cost and seven cards

```text
Renewal TCO = software + platform/card/funding/FX fees
            + review/integration/operations + interruption/duplicate compensation
Safe completion = verified approved renewals without duplicate charges / eligible requests
Count requisition, reservation, payment, invoice and entitlement separately
No full ledger/denominator: not_measured, not zero cost/risk
```

Stratify vendors, periods, methods and approval scope; retain increases, seat/owner changes, declines and humans. UI limits/alerts are not measured safety scores.

The [seven cards](../reports/2026-12-20-commerce-selection/enterprise-renewal/index.en.html) define standing-approval, commitment and card-control checks. No cards, limit increases or payments were executed.

## ⑥ 🛠️ Launch checklist

- [ ] Bind approval to supplier, contract, period, seats and amount.
- [ ] Distinguish standing authority from out-of-scope reapproval.
- [ ] Requisitions are not contract/department reservations.
- [ ] Verify agreement linkage, expiry and price policies.
- [ ] Separate department ownership and personal permissions.
- [ ] Verify card/fund/budget features and account/region access.
- [ ] Card limits/MCC do not replace supplier/atomic-budget checks.
- [ ] Separate card termination and SaaS cancellation.
- [ ] Read original objects before release or repurchase.
- [ ] Include interruption, FX, review and compensation in TCO.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Dynamics agreements](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-agreements), updated November 12.
- [S2 Ramp card management](https://support.ramp.com/ramp-card-management/).
- [S3 Brex cards](https://www.brex.com/support/brex-card-overview.md).
- [S4 Stripe controls](https://docs.stripe.com/issuing/controls/spending-controls?locale=en-US).

AI-assisted research; verify actual eligibility, company policy, contracts and geography.
