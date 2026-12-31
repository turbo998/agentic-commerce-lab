# Cross-category shopping agents: validate the buyer's exact selection after recommending a style

[中文](retail-personal-shopping-variant-merchandising-gate-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Verified 2027-01-01 BJT in the 2026-12-31 shift. Fashion/accessory/home cross-category recommendations. `synthetic` architecture, conversion/cost `not_measured`; no actual shop/buyer access, cart/order/payment operations.

## 📌 Executive selection

**Models explain combinations; merchant systems determine exact eligibility, quotes and transactions.** Where a merchant uses collections to define themes/eligibility, product membership does not establish that the buyer's selected color/size variant qualifies. Verify the variant, then current cart/checkout terms.[S1][S4]

Shopify 2027-01 adds direct variant checks and typed synchronization. Older product-level checks continue working but can return true when only some variants belong.[S1] Membership is not inherently a discount, inventory reservation or payment mandate.

**Choose by commercial ownership, not chat UI.** Owned Shopify stores can integrate controlled Storefront checkout; existing Dynamics Commerce uses its channel policies. Public cross-merchant discovery does not grant merchant Admin access. Sidekick is a merchant assistant, not a buyer-facing conversation agent.[S4][S5][S6]

## 🎯 Q&A: prevent attractive recommendations that cannot be bought as promised

### Q1: Why ask color/size after finding a themed product?

The buyer purchases a variant, not an abstract style. Older product-level collection APIs can list a product when only selected variants belong. Do not promise blue-M eligibility merely because red-S belongs.[S1]

Confirm the variant and current effective membership. hasVariant/inCollection return true for whole-product or explicit variant membership. False can also mean a nonexistent target; it is not an out-of-stock signal.[S1]

### Q2: How does the agent connect recommendations to checkout and receipts?

Suggested flow: needs/budget/preferences → authoritative catalog retrieval/proposal → exact variant choice → merchant eligibility/current-purchasability checks → buyer-context cart → disclosed checkout terms → buyer confirmation → separate native order/financial readback.

CartCost is estimated and can change with buyer/address/checkout context; merchandise in a cart is not payment evidence or a stock lock.[S4] Recalculate/reconfirm size, quantity, delivery or eligibility changes. Do not silently substitute items or create duplicate orders to preserve conversion; read the original cart/order after unknown outcomes.

Merchant-only Admin APIs belong in authorized backend services. Without merchant access, use public evidence and hosted checkout handoff rather than invented internal eligibility or unauthorized browser access.

### Q3: Should eligibility be checked live or synchronized into a large catalog?

Direct booleans suit a few final candidates. Typed/bulk membership indexes suit retrieval, followed by final validation. Preserve __typename: whole-product membership does not enumerate variants; variant-scoped membership remains variant-scoped even if all current variants are listed.[S1][S2][S3]

Complete outer membership and inner variant pagination. Missing pages are unknown. IDs remain stable after removal/rejoining, while createdAt describes the current period; an old ID/cache is not perpetual eligibility.[S2][S3] Cache freshness is an application policy, not a platform price/eligibility lock.

## 🧭 Business selection and end-to-end shopping

[Interactive cases](../reports/2026-12-31-commerce-peer/study.html#variant-merchandising-gate) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/variant-merchandising-gate/architecture.svg)

```mermaid
flowchart TD
    A["Cross-category shopping"] --> B{"Who owns merchant/transaction data?"}
    B -->|Authorized owned Shopify| C["Retrieve → exact variant gate → cart/checkout"]
    B -->|Existing Dynamics Commerce| D["Channel/entity/date/transaction policy"]
    B -->|Public discovery only| E["Candidates/evidence → user merchant checkout"]
    C --> F["Buyer approves exact goods/price/delivery"]
    D --> F
    E --> F
    F --> G["Verify order/payment/fulfillment separately"]
```

```mermaid
flowchart LR
    U["Buyer preferences"] --> M["Model retrieval/ranking/explanation"]
    M --> V["Exact variant and merchant scope gate"]
    C["Merchant collection/channel rules"] --> V
    V --> Q["Current cart: buyer/price/quantity/delivery"]
    Q --> H["Buyer confirmation and hosted checkout"]
    H --> O["Order facts"]
    H --> P["Financial facts"]
    O --> R["Fulfillment/service projection and exceptions"]
    P --> R
```

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Shopping agent
    participant G as Merchant service
    participant C as Merchant checkout
    B->>A: Style/budget/combination request
    A-->>B: Sourced candidates, not all-variant promises
    B->>A: Exact size/color/quantity
    A->>G: Current variant eligibility and cart proposal
    G-->>B: Actual items, estimated/final terms and gaps
    B->>C: Review and confirm checkout
    C-->>G: Commerce event
    G->>C: Native order/finance readback and recovery
    G-->>A: Verified outcome or human exception, no silent substitution
```

## 📊 Platform/build-path matrix

| Path | Fit/integration | Eligibility/authority | Cost/ecosystem boundary |
|---|---|---|---|
| Owned Shopify Storefront + controlled service | Single-merchant personalization with existing checkout | Separate variant membership, buyer context and final quote; Admin permissions stay backend | Catalog/live checks, cart and reconciliation; TCO unmeasured [S1][S4] |
| Shopify headless index | Large cross-category discovery | Typed unions, both pagination levels, bulk synchronization and final checks | Index/invalidation operations; fewer calls are not measured savings [S1]–[S3] |
| Dynamics 365 Commerce integration | Existing channel/store/ERP commerce ownership | Channel/date/entity release, exclusion/stopped/blocked rules; assorted can still be blocked | Batch/channel data and transaction policy, not a copied collection boolean [S5] |
| Public search + merchant handoff | Cross-store discovery without Admin authorization | Public evidence does not establish internal eligibility; buyer confirms current checkout | Search/content/model/handoff costs, no autonomous payment claim |
| Sidekick internal assistance | Merchant operation, not buyer conversations | Officially cannot converse with customers on merchant's behalf; changes require approval | Merchant-tool availability is not customer-agent deployment permission [S6] |

Dynamics supports specific sales/returns outside assortments too; invoke actual channel policies rather than one universal membership switch.[S5]

## 🧪 Conversion, wrong recommendations, cost and cards

Track eligible proposals → exact variant choice → accepted cart → buyer checkout → actual payment, plus eligibility errors, late repricing, substitutions and returns. Define denominators/windows for each stage; product-match rate is not conversion.

`C = model/retrieval + typed sync + final eligibility/quote checks + cart integration + order/payment reconciliation + service exceptions`. Caches can reduce some work but add invalidation cost. Neither path was latency/cost-benchmarked.

| Item | Status/provenance |
|---|---|
| Conversion lift, wrong recommendations, P95, cost per correct purchase | not_measured / JSON null |
| Typed/variant membership | Official contracts, not actual shop tests |
| Stock/discount/price/customer authority | Separate merchant facts and approval |
| Numeric official_list_price | Unverified; search units covered in the shift's separate grounding topic |

[Seven cards](../reports/2026-12-31-commerce-peer/variant-merchandising-gate/index.en.html) plan product-true/variant-false, incomplete pagination, scope types, rejoining and checkout-time changes. No fabricated conversion chart.

**Capability watch**: announcement dated 2026-12-09 adds 2027-01 read interfaces; variant-scoped membership existed since 2026-07. New reads do not mean variants first became supported, nor establish a year-boundary launch or popularity.

## 🛠️ Production review checklist

- [ ] Establish merchant/transaction authority; models propose without private-backend access.
- [ ] Confirm exact variants/quantity; product matches do not establish variant eligibility.
- [ ] Preserve union type and pagination completeness; missing pages are not false.
- [ ] Do not promote “all current variants listed” to whole-product scope.
- [ ] Recheck current membership; stable IDs are not perpetual grants.
- [ ] False is not automatically out of stock; confirm identities/facts.
- [ ] Membership/assortment is not discount, stock, price or payment approval.
- [ ] Separate cart estimates/final checkout; reconfirm changes.
- [ ] Read order/payment/fulfillment separately; no duplicate orders or substitutions after timeout.
- [ ] Test approved stores in shadow/sandbox before conversion or savings claims.

### Official sources

- [S1 · Variant membership announcement and boolean semantics](https://shopify.dev/changelog/posts/read-variant-scoped-collection-membership-with-memberships)
- [S2 · Variant-scoped membership](https://shopify.dev/docs/api/admin-graphql/2027-01/objects/CollectionProductVariantMembership)
- [S3 · Whole-product membership](https://shopify.dev/docs/api/admin-graphql/2027-01/objects/CollectionProductMembership)
- [S4 · Storefront cart and estimated cost](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/cart/manage)
- [S5 · Dynamics Commerce assortment management](https://learn.microsoft.com/en-us/dynamics365/commerce/assortments)
- [S6 · Sidekick official limitations, indexed excerpt](https://help.shopify.com/en/manual/ai-powered-tools/sidekick/set-up)

Original AI-assisted study, not eligibility, inventory or purchase guarantees.
