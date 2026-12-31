# ERP-to-commerce orders: external IDs are not universal SKUs; bind the variant and namespace

[中文](erp-commerce-custom-variant-identifier-order-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Verified 2027-01-01 BJT in the 2026-12-31 shift. Office supplies, fashion and cross-border catalog agents with ERP/CRM order integration. `synthetic` cases, outcomes `not_measured`; no product/order/payment writes.

## 📌 Executive selection

**Carry source, resource type and scope with external identifiers.** Similar names, SKUs and product IDs do not establish an exact variant. Shopify 2027-01 orderCreate accepts a variant ID or custom ID through variantIdentifier, requiring a readable variant-level id-metafield definition.[S1][S2]

This co-locates lookup with order creation, not buyer/payment authorization. Unknown identifiers return VARIANT_IDENTIFIER_NOT_FOUND and create no order; missing definitions or mixing variantIdentifier with variantId/productId return INVALID. Do not recover with a custom no-variant line or create a product to bypass failure.[S1]

The announcement describes an additive release-candidate capability. Verify shop/version eligibility; local midnight does not establish stability. Variant resolution does not inherit the entire checkout contract.[S1][S3]

## 🎯 Q&A: why can the same external number still select the wrong thing?

### Q1: Is a value alone or a Product-level metafield sufficient?

No. customId carries namespace/key/value; omitted namespace uses the app-reserved namespace. Changing apps can change lookup context. Order lines need a **ProductVariant** id definition, not an identically named Product field. Automatic id uniqueness does not establish cross-shop/resource/business mapping correctness.[S1][S2]

Match a case versus a single unit, or fashion color/size, through authoritative variants and units/quantity. Dynamics 365 item number alone also cannot uniquely identify a variant: use item plus dimensions or the unique product number. External item references carry legal-entity/customer/vendor scope.[S4]

### Q2: May an agent use productSet to fill a missing ID and continue?

Not as transparent recovery. productSet can **create a new Product** when its custom ID does not match; productUpdate only updates. Master-data writes have separate authority.[S2]

Salesforce external-ID upsert likewise writes; multiple matches return300 with no create/update. External ID and Unique are separate settings; do not assume arbitrary ProductCode/CRM fields already have unique indexing.[S5] This compares identifier/write semantics, not an inspected Product2 or Pricebook setup.

### Q3: Does removing a lookup request establish fewer wrong orders, price parity or payment?

No. Identifier resolution answers which variant. orderCreate is for nonstandard-checkout imports/wholesale and requires write_orders/offline-token access. Automatic discounts are not automatically applied; recommended display prices are not settlement prices.[S3]

requiresShipping defaults false and is not inherited from the variant; physical delivery and pickup require explicit true under the documented contract.[S6] Separately validate scope, price, quantity, tax, inventory policy and authority, then read actual order/line/variant IDs. Product identity is not order-request idempotency: the same product can be purchased repeatedly.

## 🧭 Resolution paths, separate catalog writes and native receipts

[Interactive cases](../reports/2026-12-31-commerce-peer/study.html#custom-variant-identity) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/custom-variant-identity/architecture.svg)

```mermaid
flowchart TD
    A["ERP/CRM external reference"] --> B["Source/entity/unit/dimensions/target shop"]
    B --> C{"Supported resolution path?"}
    C -->|Maintained native GID| D["Versioned mapping + readback"]
    C -->|Supported identifier query| E["Lookup variant → review → create order"]
    C -->|Eligible 2027-01 orderCreate| F["Inline variantIdentifier"]
    D --> G["Exact variant/price/quantity/fulfillment/authority"]
    E --> G
    F --> G
    G --> H["Native order/line/variant receipt; no product auto-creation"]
```

```mermaid
flowchart LR
    ERP["Dynamics 365 product/item/dimensions/party mapping"] --> M["Cross-system identifiers with source/target scope"]
    CRM["Salesforce configured External ID/Unique"] --> M
    M --> R["Shopify lookup or native custom-ID resolution"]
    R --> P["Business control plane: quote/quantity/fulfillment/approval"]
    P --> O["Shopify orderCreate / supported workflow"]
    O --> L["Native line receipt → ERP/CRM mapping"]
    M -.separate authorization, not fallback.-> W["Catalog writes: productSet/productUpdate"]
```

```mermaid
sequenceDiagram
    participant U as Buyer / business system
    participant G as Control plane
    participant S as Shopify
    U->>G: External reference with source/unit/dimensions
    G->>G: Pin shop/type/namespace/key/app identity
    G->>S: Supported lookup or authorized inline resolution
    alt Not found/configuration/permission failure
        S-->>G: userErrors; no similar-item fallback
        G-->>U: Explicit gap; steward/human review
    else Resolved and business action authorized
        S-->>G: Native order/line/variant references
        G->>S: Read price/lines/financial state as needed
        G-->>U: Verified result, not lookup-as-payment
    end
```

## 📊 Identifier/integration matrix

| Platform/path | Identifier semantics | Integration/operations | Risk/ecosystem | Fees |
|---|---|---|---|---|
| Shopify inline variantIdentifier | Variant ID or id-type custom ID; namespace/key/value/read scope | Definition/mapping governance; no separate lookup, still read back | Unknown rejects order; mixed ID fields invalid; not checkout/payment authority | Numeric API/app terms unverified |
| Shopify prelookup/local GID | Supported query or maintained mapping | Lookup/cache invalidation, variant/shop lifecycle | Mapping does not lock price/stock; product ID is not a request key | Extra calls/maintenance unmeasured |
| Dynamics 365 identifiers | Product number; item+dimensions; external party/entity references | ERP/PIM ownership, dimensions and units | Names/search names need not be unique; same item is not exact variant | Integration/governance unmeasured [S4] |
| Salesforce External ID/upsert | Configured field index; explicit uniqueness, multiple-match300 | CRM field/index/permission and write governance | Upsert may create; not read-only lookup or commerce ordering API | CRM/integration terms unmeasured [S5] |

ERP/CRM rows compare upstream semantics, not interchangeable ordering services.

## 🧪 Wrong-order rate, mapping cost and seven-card report

Define labeled exact-variant/unit/quantity/shop samples before measuring wrong orders, unmatched references, stewardship work and latency. One fewer HTTP request establishes neither conversion nor transaction safety.

`C = identifier/mapping governance + lookup/readback + PIM/ERP/CRM sync + order adapter + unmatched review + wrong-item returns`. Separate identity resolution, paid orders and misunderstanding returns.

| Metric | Status/provenance |
|---|---|
| Wrong-order reduction, conversion lift, P95, cost per correct order | not_measured / JSON null |
| Unknown/mixed ID/definition/namespace behavior | Official contracts; no test orders |
| Numeric official_list_price | Unverified; no invented rate for fewer requests |
| Salesforce source completeness | Official indexed excerpts; fetched body was a dynamic shell, not a complete reread |

[Seven cards](../reports/2026-12-31-commerce-peer/custom-variant-identity/index.en.html) plan owner-type confusion, namespace omission, unknown values, mixed IDs and shipping noninheritance. No fabricated accuracy.

**Capability watch**: announcement dated 2026-11-06 moves inline IDs from unstable to 2027-01 RC. Not a year-boundary launch. Other sources compare semantics, not daily popularity.

## 🛠️ Production review checklist

- [ ] Map source/entity/party/unit/dimensions to exact target shop/variant.
- [ ] Verify Product versus ProductVariant definition, id type and read access.
- [ ] Version namespace/key/value and app identity; avoid cross-app implicit defaults.
- [ ] Do not combine variantIdentifier with variantId/productId; block on userErrors.
- [ ] No auto-created product, similar SKU or no-variant line for unknown references.
- [ ] Authorize productSet/CRM upsert separately as master-data writes.
- [ ] Validate price/discount, stock/tax, shipping and buyer authority beyond identity.
- [ ] Separate product and order-request keys; read back unknown outcomes.
- [ ] Reconcile actual variant/line receipts with ERP/CRM.
- [ ] Test approved development stores under their limits; no actual operations here.

### Official sources

- [S1 · Inline custom-ID announcement](https://shopify.dev/changelog/posts/ordercreate-line-items-support-custom-ids)
- [S2 · Custom IDs and productSet/productUpdate](https://shopify.dev/docs/apps/build/metafields/working-with-custom-ids)
- [S3 · orderCreate, pinned 2027-01](https://shopify.dev/docs/api/admin-graphql/2027-01/mutations/orderCreate)
- [S4 · Dynamics 365 product identifiers](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/product-identifiers)
- [S5 · Salesforce official indexed upsert contract](https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/apexcode/resources_sobject_upsert_patch.htm)
- [S6 · Line-item input and requiresShipping](https://shopify.dev/docs/api/admin-graphql/2027-01/input-objects/OrderCreateLineItemInput)

Original AI-assisted architecture study, not catalog mutation, ordering or payment approval.
