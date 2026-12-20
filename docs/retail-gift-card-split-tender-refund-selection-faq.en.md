# Retail gift-card split tender: remaining balances and refund authority

**Language**: English | [中文](retail-gift-card-split-tender-refund-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round24  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/split-tender/index.en.html)  
**Evidence**: Official flows + synthetic same-currency case; payments/value/refunds/TCO `not_measured`.

## ① 📌 Conclusions

**Gift cards are tender/value, not product discounts; paid orders do not mean all funds settled.**

- Shopify defaults mixed refunds gift-first, with adjustable available amounts—not every PSP's rule.[S1]
- Square uses actual partial Payment amounts and PayOrder; cross-method refunds have limits.[S3][S4]
- Adyen Sessions/Advanced differ; ORDER_CLOSED true can permit fulfillment before capture, false schedules recovery.[S5]
- Custom controls retain original tenders/consent/readback, not one blended balance.

**Capability watch**: Shopify currency types/new-store gift-tender fees, Square cross-method version support and Adyen flow boundaries need current verification. Gift cards do not automatically eliminate fees.[S2][S4][S5]

## ② 🎯 Q&A

### Q1: Gift balance40/order100: is100 paid?

No. Synthetic actual gift40 leaves60. Square returns actual partial Payment amount, not requested full amount; add remaining payment and complete the order.[S3]

Issuance/loading/redemption/refund differ. Admin-issued Shopify cards need no customer cash; don't assume all value has a cash deposit.[S2] Keep codes/tokens out of models/logs.

### Q2: Does refund30 mean cash30 or require the original card?

No. Shopify default example gift40/card60 refund30 can be gift30/card0; verify choices/access, not proportional allocation.[S1]

Square allows supported cross-method refunds to existing PENDING/ACTIVE cards; pending destinations can activate.[S4] Consent/ownership/law govern customer cash-to-value conversion.

Default automatic refunds stay within actual tender availability. Supported authorized over-refund/compensation is a separate explicit exception.

### Q3: How do closed, completed refund and bank receipt differ?

Adyen authorized full orders can fulfill on ORDER_CLOSED=true before capture, per docs. Capture/settlement remain money states.[S5]

Canceled/expired incomplete orders get ORDER_CLOSED=false scheduling cancel/refund, without separate per-payment cancellation/refund webhooks. Do not wait for nonexistent callbacks.[S5]

Square pending is not failure/receipt; completed funds may appear later. Confirm failures before authorized alternatives; unknown states do not justify duplicate refunds.[S4]

## ③ 🧭 Architecture

Choose ecosystem/flow.

```mermaid
flowchart TD
    A["Gift/card split"] --> B{"Merchant ecosystem"}
    B -->|Shopify| C["Tender/refund allocation"]
    B -->|Square| D["Partial authorization/PayOrder"]
    B -->|Adyen| E{"Sessions/Advanced"}
    E -->|Sessions| F["Components manage flow"]
    E -->|Advanced| G["Orders/latest orderData/payments"]
    C --> H["Original tenders/consent/readback"]
    D --> H
    F --> H
    G --> H
```

Separate payments, stored value and refunds.

```mermaid
flowchart LR
    Q["Current total"] --> P["Actual gift authorization/redemption"]
    P --> R["Remaining"]
    R --> C["Other payment/order completion"]
    C --> O["Original tender allocations"]
    O --> H["Consent/refund plan"]
    H --> G["Gift/value refund"]
    H --> F["Original/cross-method refund"]
    G --> L["Actual value/funds readback"]
    F --> L
```

Unknown results do not create duplicate money.

```mermaid
sequenceDiagram
    participant Buyer
    participant Gate
    participant Gift
    participant Card
    participant Order
    Buyer->>Gate: Approve total/split
    Gate->>Gift: Bounded payment
    Gift-->>Gate: Actual amount
    Gate->>Card: Remaining amount
    Card-->>Gate: Actual status
    Gate->>Order: Provider completion
    Buyer->>Gate: Refund/destination choice
    Gate->>Gate: Original tender/availability/access/dedup
    Gate->>Gift: Approved refund allocation
    Gift-->>Gate: Actual balance/refund
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Shopify | Gift/card/refunds | Orders/access/allocations | Default gift-first/currencies | Plans/tender/PSP/operations |
| Square | Seller gift/multiple payments | Tokens/partial auth/PayOrder | Actual not requested; cross-method limits | Payment/value/compliance |
| Adyen Sessions | Standard components | Sessions/support | Components manage flow, not extra Advanced | Contract/transactions/refunds |
| Adyen Advanced | Custom split | Orders/orderData/events | Authorized close permits fulfillment; failure schedules recovery | Processing/integration/reconciliation |
| Custom | Multi-channel ERP | Durable allocation/consent/readback | Different vendor semantics/cards not interchangeable | Tools/storage/review/value risk |

All costs unmeasured. Shopify cards are store-specific/currency-dependent. Shopify facts use official indexes; refund direct403 is not API acceptance.[S1][S2]

## ⑤ 🧪 Synthetic allocation/cost

Same-USD order100=gift40+card60, refund30. Declared Shopify default gives gift30/card0, remaining refund capacity gift10/card60. Modeled zero is explicit allocation, not unknown actual funds.

```text
Remaining = current due - nonduplicated confirmed tenders
Refund = originals + availability + supported destination + consent/approval
Separate new cash/value redemption/restoration/product revenue
TCO = platform/payment/value + compliance/operations + recovery/review
```

Accounting policy governs issuance/redemption/revenue; do not double-count loading/redemption as new cash. [Cards](../reports/2026-12-20-commerce-selection/split-tender/index.en.html) have no actual balances/refund rates/latency.

## ⑥ 🛠️ Checklist

- [ ] Separate gift/discount/store credit/cash.
- [ ] Actual partial amounts determine remaining.
- [ ] Original tender/payment/refund IDs.
- [ ] Square completion/Adyen flows distinct.
- [ ] Latest orderData/version/status.
- [ ] Closed not captured/settled.
- [ ] Destinations/availability/currency/choice auditable.
- [ ] Explicit value conversion/over-refund approval.
- [ ] No codes/tokens in models/logs.
- [ ] No nonexistent compensation-webhook waits.
- [ ] Pending/failed/completed/receipt distinct.
- [ ] No double-counted loading/redemption/cash.

**Official sources, retrieved December21,2026 BJT**

- [S1 Shopify refunds](https://help.shopify.com/en/manual/fulfillment/managing-orders/refunding-orders), indexed/direct403.
- [S2 Gift cards](https://help.shopify.com/en/manual/products/gift-card-products/overview), indexed.
- [S3 Square partial](https://developer.squareup.com/docs/web-payments/gift-card-walkthrough).
- [S4 Refunds](https://developer.squareup.com/docs/payments-api/refund-payments).
- [S5 Adyen](https://docs.adyen.com/online-payments/partial-payments/).

AI-assisted architecture, not payment/value/accounting acceptance. Verify fees/account eligibility.
