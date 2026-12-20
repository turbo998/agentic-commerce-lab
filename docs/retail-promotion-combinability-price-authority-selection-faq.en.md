# Retail promotion agents: combinability, price bases and contribution

**Language**: English | [中文](retail-promotion-combinability-price-authority-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round25  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/discount-stack/index.en.html)  
**Evidence**: Official rules + synthetic discounts; conversion/margin/prices/latency/TCO `not_measured`.

## ① 📌 Conclusions

**20% and10% can yield72 or70: class, base and combination rules decide.** Agents recommend; merchants authorize actual prices.

- Shopify product-before-order and common-base percentage order discounts differ; combination/plan/channel restrictions apply.[S1]
- Dynamics global concurrency model differs from per-discount mode; compound/original-price bases differ.[S2][S3]
- Salesforce priorities/tiers/exclusivity do not enumerate every sequence.[S4][S5]
- Custom controls separate eligibility/manual overrides and merchant price authority.

**Capability watch**: Current Shopify multi-class/experiment eligibility and Dynamics removed exhaustive-best settings are documented capabilities, not measured conversion gains.[S1][S2]

## ② 🎯 Q&A

### Q1: Why two answers?

Synthetic product20% then order10% gives100×.8×.9=72. Two combinable percentage order discounts on common100 give70.[S1]

Dynamics Compound/original-price options also yield72/70; global model/mode/priority differ.[S2][S3] Shipping/fixed/quantity/BOGO cannot use one generic percent formula.

### Q2: Can agents guarantee the cheapest combination?

No. Shopify needs allowed classes/channels/plans/cart and all included multi-classes; shipping discounts cannot stack with shipping.[S1]

Salesforce prioritizes/qualifies tiers and does not evaluate all sequences. Current Dynamics no longer uses old exhaustive selection.[S2][S4][S5] Explain actual results, not global optimality/private coupon copying.

### Q3: Do discount prohibitions block price overrides?

No. Dynamics Prevent all discounts does not prevent price overrides; manual/total and call-center permission/reason/workflow rules differ.[S2] Shopify manual custom discounts bypass combination settings.[S1]

Keep eligibility/combinations/override authority distinct; changed carts/quotes remain within original approval. Do not execute unauthorized manual overrides or expand scope in the name of savings. Merchant-authorized automatic offers continue normally.

## ③ 🧭 Architecture

Choose merchant engines, not universal arithmetic.

```mermaid
flowchart TD
    A["Promotion assistance"] --> B{"Merchant ecosystem"}
    B -->|Shopify| C["Classes/combinations/plan/channel"]
    B -->|Dynamics| D["Global model/mode/priority/base"]
    B -->|Salesforce| E["Priority/tiers/exclusivity"]
    C --> F["Trusted customer/cart/eligibility"]
    D --> F
    E --> F
    F --> G["Engine quote/purchase approval"]
```

Separate recommendation, eligibility and price.

```mermaid
flowchart LR
    U["Items/preferences"] --> A["Agent proposal"]
    M["Authorized offers/contracts"] --> E["Eligibility/combinations"]
    C["Current customer/cart"] --> E
    A --> E
    E --> P["Merchant pricing"]
    P --> Q["Final amount/allocation/expiry"]
    Q --> H["Buyer/override approval"]
    H --> T["Idempotent transaction/readback"]
```

Manual override is not coupon combination.

```mermaid
sequenceDiagram
    participant Agent
    participant Engine
    participant Buyer
    participant Merchant
    Agent->>Engine: Current cart/customer/trusted candidates
    Engine-->>Agent: Applied offers/bases/final price
    alt Manual override needed
        Agent->>Merchant: Reason/access/approval proposal
        Merchant-->>Engine: Authorized decision, not LLM
        Engine-->>Agent: Repriced quote
    end
    Agent->>Buyer: Final quote/explanation
    Buyer-->>Agent: Corresponding purchase scope
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Shopify | Store/POS | Classes/plans/channels/cart | Product/order bases; multi-class/manual distinct | Plan/apps/operations/promotions |
| Dynamics | Enterprise omnichannel | Global model/mode/priority/access | Discount block not override block | Commerce/ERP/integration/review/margin |
| Salesforce B2C | Native promotions | Tiers/priority/exclusivity/eligibility | No exhaustive sequence guarantee | Contract/integration/marketing |
| Custom/native engines | Multiple merchants | Source/rule adapters/scopes/quotes | Not independent arithmetic as authority | Models/tools/governance |
| Manual override | Exceptions/contracts | Reasons/roles/workflow | Not default agent authority | Review/compensation/margin risk |

All costs unmeasured. Discount percentages are synthetic offers, not API prices.

## ⑤ 🧪 Price/contribution illustration

Same-USD base100, declared no extra shipping/tax: product20%+order10%=72; common-base two-order=70; difference2. No checkout/ROI/performance test.

```text
Class/base/order/rules determine price and line allocations
Contribution = after-discount revenue - goods/payment/refund/operations
Do not subtract the embedded discount again
TCO = platform/integration/operations/review + evidenced marketing/recovery
```

Experiment cohorts can have different eligible offers; preregister eligibility before conversion claims.[S1] [Cards](../reports/2026-12-20-commerce-selection/discount-stack/index.en.html) retain unknown KPIs.

## ⑥ 🛠️ Checklist

- [ ] Trusted offers, not LLM-generated eligibility.
- [ ] Current customer/cart/contracts/channels/plans.
- [ ] Product/order/shipping/multi-class distinct.
- [ ] Percent/fixed/base/order explicit.
- [ ] Global model versus discount mode/priority.
- [ ] No universal optimum guarantee.
- [ ] Authorized manual discounts/overrides.
- [ ] Revalidate changed quotes within approval.
- [ ] Preserve refund/line allocations.
- [ ] No double-subtracted discount.
- [ ] Auditable cohort/eligibility differences.
- [ ] Unknown commercial KPIs not_measured.

**Official sources, retrieved December21,2026 BJT**

- [S1 Shopify](https://help.shopify.com/en/manual/discounts/discount-combinations.md).
- [S2 Settings](https://learn.microsoft.com/dynamics365/commerce/price-settings).
- [S3 Multiple discounts](https://learn.microsoft.com/dynamics365/commerce/dev-itpro/apply-multiple-retail-discounts).
- [S4 Priority](https://help.salesforce.com/s/articleView?id=cc.b2c_promotion_priority_rules.htm&language=en_US&type=5)/[S5 compatibility](https://help.salesforce.com/s/articleView?id=cc.b2c_promotion_compatibility.htm&language=en_US&type=5), indexed/direct Loading.

AI-assisted architecture, not actual offers/tax/ROI. Verify configuration/licenses.
