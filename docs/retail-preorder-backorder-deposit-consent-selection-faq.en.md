# Retail preorders: backorders, deposits and deferred-delivery consent

**Language**: English | [中文](retail-preorder-backorder-deposit-consent-selection-faq.md)  
**Shift**: December21,2026 · Round3  
[H5](../reports/2026-12-21-commerce-selection/preorder/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/preorder/index.en.html)

## ① 📌 Conclusions

**Overselling permission is not a deposit contract or delivery/payment consent.**

- Shopify selling plans define billing/delivery/inventory/prices and checkout agreement; app/scopes/channels matter.[S1][S2]
- Adobe backorders expand salable stock; documented immediate collection is not Shopify deposits.[S3]
- commercetools modes control checking/reserving, not complete deferred financial agreements.[S4]
- ERP/OMS retains delivery evidence and money authority.

No actual orders/payments/models; outcomes `not_measured`.

## ② 🎯 Q&A

### Q1: Does a saved method authorize arbitrary later charges?

No. Shopify checkout confirms the purchase option and policies.[S1][S2] Bind products/total/deposit/balance/timing/expiry/cancellation. Synthetic100=20+80 is not a20% discount or proof of cash20. Delays follow real terms/policy/law.

### Q2: Does salable75 mean75 ready to ship?

No. Adobe's25 physical minus threshold-50 yields75 orderable capacity, not physical stock. Backorder threshold0 can be unlimited, not zero capacity.[S3]

commercetools TrackOnly can oversell; ReserveOnOrder has restock exceptions; expired cart reservations can fail renewal at ordering.[S4] Preserve actual modes/lines/channels.

### Q3: Can each preorder item keep an independently promised due date?

Use actual checkout rules. Shopify earliest specific due date applies, fulfillment terms take precedence and deposits combine; payment customizations have mixed-cart limits.[S2]

Payment methods/channels/Shop Promise restrictions matter. Promised delivery needs reasonable basis and delays need revised dates/cancel-refund explanations; the guide's30-day wording is not universal legal advice.

## ③ 🧭 Architecture

Inventory capability and purchase agreements differ.

```mermaid
flowchart TD
    A["Preorders/backorders"] --> B{"Need"}
    B -->|Deposits/deferred| C["Shopify selling plans"]
    B -->|Overselling| D["Adobe backorders"]
    B -->|Custom inventory| E["commercetools plus agreements"]
    C --> F["Delivery evidence/amounts/timing/consent"]
    D --> F
    E --> F
    F --> G["Orders/funds/delays/cancellation"]
```

Thresholds do not authorize money.

```mermaid
flowchart LR
    P["Product/restock evidence"] --> O["Purchase eligibility"]
    O --> T["Price/deposit/balance/delivery terms"]
    T --> H["Buyer/merchant approval"]
    H --> I["Inventory commit/reserve"]
    H --> B["Mandate/deposit/balance"]
    I --> F["Fulfillment/delays"]
    B --> L["Cash/receivable/refunds"]
    F --> L
```

Delays do not expand charge authority.

```mermaid
sequenceDiagram
    participant Agent
    participant Merchant
    participant Buyer
    participant Billing
    Agent->>Merchant: Current plan/delivery evidence
    Merchant-->>Buyer: Complete terms/options
    Buyer-->>Merchant: Corresponding consent
    Merchant->>Billing: Bounded original authority
    alt Delayed/changed/unknown
        Merchant-->>Buyer: Revised information/cancel-refund choices
        Billing->>Billing: Verify terms, no arbitrary charge
    else Valid
        Billing->>Billing: Idempotent original payment readback
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Shopify deferred | Prelaunch/deposits | Approved apps/scopes/checkout | Methods/channels/combined due dates | Plan/apps/payments/operations |
| Adobe | Existing overselling | Thresholds/notifications/PSP/OMS | Salable not physical; product override | Hosting/license/funding/recovery |
| commercetools/custom | Headless/multi-channel | Modes/agreements/payment | None/Track/Reserve differ; line precedence | Platform/tools/DB/review |
| ERP/OMS/manual | Uncertain restock/high value | Evidence/terms/approval | No invented dates/consent | ERP/review/refunds |

All costs unmeasured. Line quantity limits and Order Edits/Imports differ; not a universal customer cap.[S4]

## ⑤ 🧪 Illustration/cost

Synthetic100=deposit20+balance80, no actual cash/stock. Compare unlike payment timing explicitly, not as equivalent conversion/rates.

```text
Plan missing consent/expired reservation/delay/due-date/repeated balance/cancel
TCO = platform/apps/payments + ERP/operations + funding/evidenced recovery
No duplicate cash/revenue from deposits and balances
Conversion/delivery/refunds/p95: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/preorder/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/preorder/index.en.html) declare cases, not benchmarks.

**Daily watch**: Current Shopify scopes/Dev Dashboard, Adobe October8 docs and current reservation rules verified. No same-day December21 launch/popularity evidence.

## ⑥ 🛠️ Checklist

- [ ] Preorder/backorder/subscription/TBYB distinct.
- [ ] Evidence-based delivery, no invented dates.
- [ ] Bound price/deposit/balance/timing/consent.
- [ ] Methods/channels/apps/merchant eligibility.
- [ ] Combined due dates/deposits disclosed.
- [ ] Salable/physical/reserved distinct.
- [ ] Mode/line/channel/restock/expiry checked.
- [ ] Customer caps separate from line limits.
- [ ] Delays preserve choices/authority.
- [ ] Original money/receivables/fulfillment/refunds.
- [ ] Idempotent charges/read unknown results.
- [ ] No fabricated metrics/legal guarantees.

**Official sources, accessed December22 BJT**

- [S1 Options](https://shopify.dev/docs/apps/build/purchase-options)
- [S2 Setup](https://help.shopify.com/en/manual/products/purchase-options/pre-orders/setup)
- [S3 Backorders](https://experienceleague.adobe.com/en/docs/commerce-admin/inventory/configuration/backorders)
- [S4 Inventory](https://docs.commercetools.com/commerce/inventory-overview)

AI-assisted architecture, not delivery/legal/payment acceptance.
