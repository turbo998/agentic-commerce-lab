# Retail exchange agents: replacements, balance collection, refunds and fulfillment

**Language**: English | [中文](retail-exchange-replacement-price-difference-selection-faq.md)  
**Shift**: December21,2026 · Round21  
[H5](../reports/2026-12-21-commerce-selection/retail-exchanges/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/retail-exchanges/index.en.html)

## ① 📌 Conclusions

**An RMA alone does not complete a size/color/price exchange.** Read return eligibility, replacement variants/availability, fees/difference, funds and both fulfillment directions separately. Even exchanges must not require invented payments.

| Platform | Preferred path | Gate |
|---|---|---|
| Shopify | Current Return Processing/exchange lines | returnCreate records intent; returnProcess confirms/creates fulfillment orders |
| Adobe Commerce | Native RMA plus applicable fulfillment/finance | Not Magento Open Source; resolution is not actual replacement/refund |
| D365 call center | Linked return/RMA/replacement | Refund then collect, or correctly preconfigured Apply credit |

No actual returns/payments/refunds/shipments. Conversion/success/latency/cost `not_measured`.

## ② 🎯 Q&A

### Q1: Does Shopify OPEN/return ID mean confirmed replacement fulfillment?

No. Current guidance says returnCreate records intent; returnProcess confirms items, creates exchange fulfillment orders and updates merchant reports.[S1] Do not carry forward legacy create-implies-confirm/all-hold assumptions.

Validate returnable fulfilled items, exact variants/quantities/fees/financial suggestions and customer/merchant authority. Scopes, protected-data requirements and versions apply. Unfulfilled changes use appropriate order-edit flows.[S1][S2]

The current guide's @idempotent examples require2027-01 for these mutations; this version remains RC today. Do not copy future-version examples into2026-10.[S1][S6] Accept actual version-specific idempotency, not merely a visible key.

### Q2: Must all exchanges wait for another payment or completed refund?

No. Shopify's current payment hold applies only to net-payable exchanges. Even/refundable exchanges do not get this hold and can proceed after processing under the applicable workflow. Net-payable flows send an invoice, read actual payment, release the specific AWAITING_PAYMENT hold and fulfill.[S1]

Sent invoices are not paid; CLOSED is not a settled bank refund. Read transfers/transactions and fulfillment separately. Unsupported differences or changed variants do not authorize silent replacement purchases/duplicate charges.

Adobe offers Exchange/Refund/Store Credit RMA resolutions and separate authorization/received/approved/rejected states.[S3][S4] This does not guarantee every version reserves replacements or moves funds automatically. Listed virtual/downloadable/gift-card products lack that RMA support.[S3]

### Q3: Can D365 Apply credit be enabled anytime to cancel refunds and settle replacements?

No. Replacement orders are separate sales orders linked to the RMA/returned order. Options include refunding then collecting separately, or using credit vouchers under Apply credit.[S5]

The latter requires correct configuration **before Complete**. Changing afterward does not recalculate existing refund payments, and the financial documents still require applicable manual settlement.[S5] A changed toggle is not proof that earlier funds actions vanished.

Advance-credit policies can legitimately refund before goods return; do not impose universal receive-first. Verify authority/original method/provider/documents rather than having the model change refund accounts or global settings.

## ③ 🧭 Architecture

Choose exchange objects and financial branches, not return labels alone.

```mermaid
flowchart TD
    A["Size/color/price exchange"] --> B{"Platform"}
    B -->|Shopify| S["Processing/exchange lines"]
    B -->|Adobe| C["RMA/replacement/finance"]
    B -->|D365 call center| D["Linked return/replacement"]
    S --> V["Eligibility/variant/quantity/fees/difference"]
    C --> V
    D --> V
    V --> F{"Financial outcome"}
    F -->|Buyer owes| P["Consent/collection/applicable hold"]
    F -->|Even| E["No invented payment"]
    F -->|Refund due| R["Original refund/credit path"]
    P --> O["Both logistics and funds separately"]
    E --> O
    R --> O
```

Model explanations cannot alter return/replacement identities.

```mermaid
flowchart LR
    U["Verified order/exchange intent"] --> E["Original lines/policy"]
    E --> X["Exact replacement/availability/fulfillment"]
    X --> F["Actual difference/tax/shipping/fees"]
    F --> A["Customer/merchant authority"]
    A --> P["Platform processing/RMA/linked order"]
    P --> R["Reverse logistics/disposition"]
    P --> D["Replacement fulfillment/hold"]
    P --> M["Original collection/refund/credit"]
    R --> C["Business-key reconciliation"]
    D --> C
    M --> C
```

Even exchanges do not invent payments; unknowns do not recreate transactions.

```mermaid
sequenceDiagram
    participant Buyer
    participant Agent
    participant Commerce
    participant Pay as Finance/payment
    Buyer->>Agent: Original order/exact replacement
    Agent->>Commerce: Verify identity/lines/variant/pricing policy
    Commerce-->>Buyer: Current breakdown/difference/fulfillment
    Buyer->>Commerce: Approve current scope
    Commerce->>Commerce: Version-appropriate idempotent processing
    alt Net payable
        Commerce->>Pay: Authorized collection
        Pay-->>Commerce: Actual payment state
        Commerce->>Commerce: Release correct applicable payment hold
    else Even or refundable
        Commerce->>Pay: Only applicable credit/refund, no extra charge
    end
    Commerce-->>Agent: Return/replacement/funds separately
    Agent-->>Buyer: Truthful receipt/recovery route
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Risk/operations | TCO |
|---|---|---|---|---|
| Shopify current returns | Shopify/apps | Returnable lines/Process/financial outcome/holds | Legacy/version/protected data/scopes; actual eligible lines | App/development/reverse logistics/stock/funds/support |
| Adobe RMA | Adobe native service | Eligibility/resolution/received-approved/finance | Commerce-only; RMA not replacement/funds proof | License/extensions/logistics/finance |
| D365 call center | Existing headquarters service | RMA/return/replacement/completion/credit | Setting order/settlement/method/advance policy | Commerce/ERP/roles/inventory/funds |

POS/web/call-center configurations are not universally interchangeable. Verify actual plans/modules/permissions/processors.

## ⑤ 🧪 Evidence plan, TCO and seven cards

```text
Plan:create-without-process/even/payable/refundable/no replacement stock
     /partial return/duplicates/late payment/wrong hold/credit-setting order
TCO = platform/apps + reverse/replacement logistics + stock/adapters
    + fees/tax/collection/refund/credit reconciliation + support/recovery
Conversion/duplicate money/fulfillment errors/refund time/fees:not_measured
```

Closed return, sent invoice and created refund are different completion claims. Use actual discounts/tax/fees/original paid amounts, not list-price subtraction.

[H5](../reports/2026-12-21-commerce-selection/retail-exchanges/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/retail-exchanges/index.en.html) cover intent-only, even-no-hold and late Apply credit. Readiness, not outcome benchmarks.

**Daily watch**: Current Shopify docs separate legacy/current processing and2027-01 idempotency. RC samples and old snippets do not establish current shop migration or a same-day release.[S1][S2][S6] No actual merchant acceptance.

## ⑥ 🛠️ Launch checklist

- [ ] Verify customer/original fulfilled lines/policy.
- [ ] Bind exact replacement variant/quantity/seller/location.
- [ ] Preserve return/replacement/fulfillment/funds relationships.
- [ ] returnCreate/OPEN is not confirmed exchange.
- [ ] Validate legacy/current/version/idempotency separately.
- [ ] Distinguish payable/even/refundable without invented charges.
- [ ] Release only the correct payment hold after actual conditions.
- [ ] Include fees/tax/discounts/original payments in financial outcome.
- [ ] Verify Adobe product/edition/resolution scope.
- [ ] Do not conflate D365 call center with all channels.
- [ ] Test Apply credit/Complete order and document settlement.
- [ ] Advance/refund-method exceptions need actual policy/roles.
- [ ] Recover duplicates/reordered/unknowns without duplicate money.
- [ ] Authorize actual notifications/logistics/payment trials separately.

**Official sources, accessed December22 BJT**

- [S1 Shopify exchanges](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps/manage-exchanges)
- [S2 Returns lifecycle](https://shopify.dev/docs/apps/build/orders-fulfillment/returns-apps)
- [S3 Adobe returns](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/order-management/returns/returns)
- [S4 Adobe edition/customer flow](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/order-management/returns/rma-customer-experience)
- [S5 D365 call center](https://learn.microsoft.com/dynamics365/commerce/call-center-refund-payments)
- [S6 Shopify2027-01 RC](https://shopify.dev/changelog/release-notes/2027-01)

The H5 icon identifies reference inventory/fulfillment ERP Supply Chain Management, not Commerce. AI-assisted research; no actual service/finance actions.
