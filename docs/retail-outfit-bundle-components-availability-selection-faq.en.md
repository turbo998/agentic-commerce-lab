# Retail outfit agents: turning one recommendation into a complete, correctly priced bundle

**Language**: English | [中文](retail-outfit-bundle-components-availability-selection-faq.md)  
**Shift**: December21,2026 · Round10  
[H5](../reports/2026-12-21-commerce-selection/retail-bundles/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/retail-bundles/index.en.html)

## ① 📌 Conclusions

**An appealing outfit is a candidate. A purchasable bundle fixes component SKUs/options/quantities and preserves their meaning across carts, inventory, price, fulfillment and refunds.** A parent image cannot replace a component model.

| Requirement | Preferred path | Main cost |
|---|---|---|
| Shopify fixed sets/multipacks | Platform fixed bundles | Store/channel eligibility and parent/components |
| Customer-selected combinations | Customized bundles/eligible Cart Transform | Function version, eligibility, components and pricing |
| Existing Adobe catalog/fixed or dynamic prices | Native Bundle Product | Price/tax/ship-together configuration |
| Own composition control | commercetools static-bundle reference model | Middleware parent/components/inventory/quantity consistency |

This is outfit composition, not generic recommendation ranking or promotion stacking. Actual conversion, reservation success, latency and fees are `not_measured`.

## ② 🎯 Q&A

### Q1: Does adding only the parent SKU tell every warehouse what to pick?

Not universally. Shopify fixed/customized bundles extend product/variant models; checkout groups lines and orders return components referencing parents.[S1]

commercetools describes either one variant per configuration, managing price/stock for that SKU, or a parent plus component lines maintained by middleware. Adding only the parent does not automatically check, reserve or update component inventory.[S3]

Use at least `bundle_version + component_variant_ids + quantities + selected_options`. A collapsed UI cannot discard fulfillment/return components. Changing size/quantity must update the group consistently or explicitly unbundle it, not leave one parent and two sets of components.

### Q2: Are zero-price component lines free? Can ship-together combine arbitrary warehouses?

No. The commercetools example prices the parent, sets component external prices to zero, and configures component inventory/parent references.[S3] That representation does not establish zero economic value or a refund policy. Design tax, promotions, partial-return allocation and ERP financial mapping separately; avoid charging both parent and components or issuing erroneous zero refunds.

Adobe has different native semantics: Dynamic Price derives from selected products, Fixed Price uses a bundle price. Dynamic pricing determines tax per component; fixed pricing determines it for the whole bundle.[S4] Do not transplant another platform's parent-price model blindly.

Adobe `Ship Bundle Items=Together` requires all components assigned to the same source.[S4] Global stock does not establish same-source availability. Shipping changes, substitutions and unbundling change what the customer buys; revalidate scope and cost rather than silently “fixing” it.

### Q3: Does switching Shopify Admin API to2027-01 enable subscription bundles everywhere?

No. This version is currently a **release candidate, stable on January1,2027**.[S5] Selling-plan groups require explicit `preservesTransformations=true`; new groups default false and upgrading versions does not opt existing groups in.[S6]

Dynamic Cart Transform operations require the **deployed Function itself** to target2027-01 or later. Changing Admin GraphQL request versions does not upgrade the Function or webhook subscriptions. Permissions, runtime eligibility and separate rollout requirements still apply.[S6]

Neither blanket “bundles cannot subscribe” nor “all stores have GA” is accurate. Verify actual store/app/group/Function/channel, test one-time and subscription paths, and show parent/component purchase options so recurring purchases are not hidden.

## ③ 🧭 Architecture

Choose composition semantics before the recommendation model.

```mermaid
flowchart TD
    A["Retail outfit bundle"] --> B{"Composition and price control"}
    B -->|Fixed| C["Shopify fixed / bundle SKU"]
    B -->|Customer choices| D["Customized / eligible Cart Transform"]
    B -->|Adobe native| E["Bundle pricing/shipping options"]
    B -->|Own middleware| F["commercetools parent/components"]
    C --> G["Fixed variants/options/quantities/version"]
    D --> G
    E --> G
    F --> G
    G --> H["Inventory/total/purchase option/fulfillment"]
    H --> I["Confirmed scoped purchase"]
```

The model proposes outfits; deterministic business controls validate purchasability.

```mermaid
flowchart LR
    U["Style/budget/explicit options"] --> L["Candidate recommendation only"]
    L --> B["Bundle rules/component mapping"]
    B --> C["Catalog/inventory/source/price facts"]
    C --> V["Cart version/tax/purchase options"]
    V --> A["Customer consent/payment authority"]
    A --> O["Order parent/components/fulfillment"]
    O --> R["Component returns/financial allocation"]
    ERP["Reference ERP inventory/warehouse"] --> C
```

An unavailable component does not authorize silently buying only the rest.

```mermaid
sequenceDiagram
    participant Buyer
    participant Agent
    participant Cart as Bundle control
    participant Commerce
    Buyer->>Agent: Outfit goal/budget/options
    Agent->>Cart: Component candidates and quantities
    Cart->>Commerce: Original variants/stock sources/prices
    alt Missing component or same-source failure
        Cart-->>Buyer: Missing item/alternative/shipping proposal
        Buyer->>Cart: Accept new scope or cancel
    else Purchasable composition
        Cart-->>Buyer: Components/total/purchase options
        Buyer->>Cart: Confirm current version
        Cart->>Commerce: Idempotent consistent parent/components
        Commerce-->>Cart: Original order/component/payment states
        Cart-->>Buyer: Truthful receipt and service path
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration/ecosystem cost | Risk/operations | Fee/API costs |
|---|---|---|---|---|
| Shopify fixed | Predetermined sets/multipacks | Platform variants/order components | Eligibility, publishing and stock | Platform/app/payment/operations contracts; unmeasured |
| Shopify customized | Size/style mix-and-match | Function/theme/purchase-option integration | Admin/Function/webhook versions separate; no implicit subscriptions | Development/eligible plans/apps/operations |
| Adobe Bundle Product | Existing Adobe catalog | Native options/pricing/shipping | Tax differs by price mode; Together requires same source | License/hosting/extensions/warehouse/support |
| commercetools reference model | Custom parent/component control | BFF consistency and inventory strategy | Parent does not manage component stock; restrict direct child edits | Platform plus middleware/data/recovery |

Not a “best outfit model” ranking or a universal native-plan capability claim. Include returns, tax, discounts, channels and subscriptions in acceptance, not only Add to Cart success.

## ⑤ 🧪 Bundle quantity, TCO and seven cards

Synthetic case: each set needs2 shirts of one variant plus1 belt; available40 shirts/12 belts, tracked stock with no overselling and no other constraints.

```text
Complete sets = min(floor(40/2),floor(12/1)) = 12
Not40+12=52 sets; displayed parent stock cannot substitute for components
Same-source, reservation and channel constraints can reduce availability further
```

Conditional arithmetic, not a reservation/fulfillment promise. Shopify's official search index also describes quantity-constrained component availability; its body returned403 here, so index evidence is not a store test.[S2]

```text
TCO = platform/apps + bundle/inventory/warehouse integration
    + tax/discount/refund allocation + human recovery
Denominator = complete-bundle exposures/purchases/returns, not duplicated parent/child orders
Actual AOV uplift/conversion/missing-item rate/p95/cost: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/retail-bundles/workbench.html) covers parent-only stock, Together across sources, and Admin-upgraded/Function-old. [Cards](../reports/2026-12-21-commerce-selection/retail-bundles/index.en.html) describe readiness, not invented gains.

**Daily watch**: Current2027-01 release notes and the November27 changelog explain the bundle/selling-plan path and RC/rollout boundaries. They do not establish same-day universal GA.[S5][S6] This is an actionable upgrade review, not production acceptance.

## ⑥ 🛠️ Launch checklist

- [ ] Fix bundle version/component variants/options/quantities.
- [ ] Distinguish fixed/customized/multipack; text is not a component model.
- [ ] Validate component inventory using actual modes, not parent assumptions.
- [ ] Check same-source/channel/reservation/no-oversell conditions.
- [ ] Keep parent/component add/remove/quantity changes consistent.
- [ ] Define price representation; prevent double charges/zero-refund mistakes.
- [ ] Accept tax/discount/partial-return allocation under actual platform policy.
- [ ] Do not silently substitute, unbundle or buy incomplete sets.
- [ ] Show changed totals/fulfillment and reconfirm out-of-scope changes.
- [ ] Expose one-time/subscription purchase options.
- [ ] Verify Admin/Function/webhook versions and group opt-in separately.
- [ ] Record RC/rollout/store eligibility/production approval distinctly.
- [ ] Preserve parent/components and actual funds through ERP/service.
- [ ] Authorize A/B and paid production trials separately; none executed.

**Official sources, accessed December22 BJT**

- [S1 Shopify bundles](https://shopify.dev/docs/apps/build/product-merchandising/bundles)
- [S2 Shopify help](https://help.shopify.com/en/manual/products/bundles/eligibility-and-considerations), official index only; body403.
- [S3 commercetools static bundles](https://docs.commercetools.com/guides/product-bundles)
- [S4 Adobe Bundle Product](https://experienceleague.adobe.com/en/docs/commerce-admin/catalog/products/types/product-create-bundle)
- [S5 Shopify2027-01 RC](https://shopify.dev/changelog/release-notes/2027-01)
- [S6 Selling plans/bundles](https://shopify.dev/changelog/posts/selling-plans-x-bundles)

The official Microsoft H5 icon identifies the reference ERP inventory/warehouse target, Supply Chain Management, not a completed connector. AI-assisted research; no actual shopping/production writes.
