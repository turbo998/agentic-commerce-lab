# Cross-border retail landed cost: estimates, DDP and tax-record authority

**Language**: English | [中文](cross-border-retail-landed-cost-tax-duty-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 17  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/landed-cost/index.en.html)  
**Evidence**: Official capabilities/prices plus `synthetic`; conversion, actual customs, receipts and TCO `not_measured`.

## ① 📌 Selection conclusions

**Tax calculation is not a guaranteed delivered price; successful payment is not proof of correct tax recording.** Show merchandise, shipping, duties/tax, carrier terms and difference responsibility.

- **Self-managed Shopify**: Merchant remains MoR; estimated checkout duties need consistent DDP labels/invoices.[S1][S2]
- **Managed Markets**: Eligible merchants use Global-e's scoped MoR responsibilities/duty guarantees, not universal coverage.[S3]
- **Stripe Tax**: Calculations, records and filing are distinct; custom/manual and basic/automatic paths differ, not turnkey customs clearance.[S4][S5]
- **AvaTax**: Temporary SalesOrder, permanent SalesInvoice and commitment differ; Customs types are documented Beta.[S6]

**Current capability watch**: Basic Tax documents specify real tax hooks/deduplication/readback. December 16 pricing separates Tax API from payment transactions and monthly calculation rebates.[S5][S7] Documentation is not measured performance.

## ② 🎯 Q&A

### Q1: Why can the carrier charge duties already paid?

Shopify warns ordinary labels after checkout collection can charge the buyer twice. DDP label/order/invoice data must match; origin, classification, discounted value and quantity matter.[S1][S2]

Self-managed estimates need explicit difference responsibility and approval limits. Managed Markets covers applicable differences, but uncalculable DDU destinations can still charge on delivery.[S3]

### Q2: Is creating a tax transaction after payment always correct?

No. Choose the integration mode: custom/manual records deliberately; basic automatically records transactions/refund reversals. Doing both duplicates records.[S4][S5]

Basic requires the formal tax hook, not just metadata. Cart/address changes require recalculation and updated payment amount/association. Stripe does not automatically recalculate from payment changes or adjust tax records to captured amounts.[S5]

Zero tax without active registration is not legal exemption.[S5] Unknown data, missing registration and actual exemption need distinct states.

### Q3: Does a tax API outsource MoR, filing and customs guarantees?

Not by its name. Basic/Complete/registration/filing scope and regions differ.[S7] AvaTax estimates, saved invoices and committed reporting differ; invoice creation need not mean recognized sale.[S6]

Managed Markets needs eligible merchant geography/plan/Payments/products/markets and an unhideable MoR disclosure.[S3] Tax engines, managed MoR and DDP carriers are separate responsibility layers.

## ③ 🧭 Visual architecture

Choose responsibility before tools.

```mermaid
flowchart TD
    A["Cross-border quote"] --> B{"Responsibility model"}
    B -->|Merchant MoR| C["Tax engine + registration/filing + DDP"]
    B -->|Eligible managed service| D["Managed Markets / Global-e"]
    C --> E["Estimate/difference responsibility/readback"]
    D --> F["Guarantee scope/MoR disclosure/exceptions"]
    E --> G["Buyer confirms price/responsibility"]
    F --> G
```

Keep quote, payment, tax and customs ledgers distinct.

```mermaid
flowchart LR
    A["Buyer/items/address"] --> Q["Merchandise/shipping/tax quote"]
    Q --> H["Price and responsibility approval"]
    H --> P["Idempotent order/payment"]
    P --> T["Single tax-record path"]
    P --> S["Carrier label/commercial invoice"]
    S --> C["Actual customs/carrier charges"]
    T --> R["Order/money/tax/carrier reconciliation"]
    C --> R
```

Do not duplicate automatic records.

```mermaid
sequenceDiagram
    participant Agent
    participant Quote
    participant Buyer
    participant Pay
    participant Tax
    Agent->>Quote: Items/address/responsibility/provenance
    Quote-->>Buyer: Total, estimate/guarantee and DDP/DDU
    Buyer->>Pay: Approve cap/version
    Pay->>Pay: Revalidate amount/association/access
    alt Basic automatic
        Pay->>Tax: Provider record; association readback
    else Custom manual
        Pay->>Tax: Deduplicate original event; record
    end
    Tax-->>Agent: Actual tax record, not customs success
```

## ④ 📊 Platform/responsibility matrix

| Path | Fit/ecosystem | Integration | Boundary | List/API costs |
|---|---|---|---|---|
| Self-managed Shopify | Existing retail checkout | Product/carrier/invoice/reconciliation | Merchant MoR; estimate; matching DDP | Temporary 0.5% calculation fee; zero duties can still bill |
| Managed Markets | Eligible merchants/markets | MoR/shipping/refund/payment | Global-e scoped responsibilities; exceptions | Plus 3.25%; Basic/Grow/Advanced 3.5%; FX/PSP separate |
| Stripe basic API | Automatic PaymentIntent tax records | Registration/codes/amount/hook | Automatic flat reversals; no duplicate manual record | USD $0.50 transaction/$0.05 calculation; allowances/region |
| Stripe custom API | Timing/line-level control | Manual recording/readback/idempotency | Tax/payment/customs not same state | Same documented API mode; contract/region |
| AvaTax and carriers | ERP/store tax workflows | Types/recognition/commit/filing | Orders temporary; Customs Beta | Product/region quote; TCO not_measured |

Rates are `official_list_price`, not customs rates or observed bills. Temporary and ordinary Shopify rates do not sum.[S1][S3][S7]

## ⑤ 🧪 Landed-price and API illustrations

**Synthetic**, tax-exclusive merchandise100 + shipping10 + duty5 + import tax12 = approved127. Not a jurisdiction/rate example. Do not double-add included taxes; unknown amounts are not zero.

**Synthetic same-month** custom Stripe API work: 100 chargeable Tax Transaction calls and 1100 calculations, assuming a US merchant, active registrations, standard PAYG and no custom discount. Up to1000 calculations are included. Official USD inputs yield:

```text
Illustrative monthly net = 100*$0.50 + 100*$0.05 = $55
Daily billing differs from month-end rebate timing
Excludes payments, hosting, registration/filing, freight/customs
Not measured 100 orders; Tax Transaction is not a payment
```

[Cards](../reports/2026-12-20-commerce-selection/landed-cost/index.en.html) retain unknown outcomes. TCO includes data governance, services, shipping, recovery and review. Refunding buyers does not recover carrier/customs funds automatically; fulfilled Shopify DDP label funds are not returned by the carrier.[S2]

## ⑥ 🛠️ Checklist

- [ ] Assign MoR, registration/filing and import responsibility.
- [ ] Merchant eligibility is not destination reach.
- [ ] Auditable classification/origin/discount/invoice sources.
- [ ] Separate included/exclusive/unknown amounts.
- [ ] Match DDP/DDU, labels and buyer responsibility.
- [ ] No self-managed estimate presented as guarantee.
- [ ] One automatic or manual record authority.
- [ ] Correct calculation association/amount/account/version.
- [ ] Invoice creation, recognition and commitment distinct.
- [ ] Zero tax, registration absence and free calls differ.
- [ ] Separate daily fees/rebates/filing/refund recovery.
- [ ] Escalate missing data/differences/approval overruns.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Shopify duties/fees](https://help.shopify.com/en/manual/international/duties-and-import-taxes/charging-duties).
- [S2 DDP/invoices/refunds](https://help.shopify.com/en/manual/international/duties-and-import-taxes/additional-tasks).
- [S3 Managed Markets](https://help.shopify.com/en/manual/international/managed-markets/overview).
- [S4 Custom tax flow](https://docs.stripe.com/payments/advanced/tax).
- [S5 Basic Tax/PaymentIntent](https://docs.stripe.com/tax/payment-intent/simplified).
- [S6 AvaTax types](https://developer.avalara.com/vat-ecom/transactions/simple-transactions/document-types.md).
- [S7 Tax pricing](https://support.stripe.com/questions/understanding-stripe-tax-pricing), updated December16; merchant-location-based USD examples.

AI-assisted architecture, not legal/tax advice. Verify eligibility, rates and local obligations professionally.
