# Deadline-shopping agents: a product prediction, shipment preview and store-transfer ETA mean different things

[中文](retail-agent-delivery-date-evidence-scope-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no checkout, transfer, fulfillment order, compensation or payment was operated. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business question**: A shopper asks an agent to find goods that will arrive before a deadline. The agent must identify what destination, quantity, order and business actor each date actually describes before recommending a purchase.

- **Shopify automated delivery dates** predict customer delivery from fulfillment history. **Shop Promise** product benefits are a separate program, not another name for the date.[1][2][3]
- **Amazon MCF getOffers** supports pre-checkout per-item messaging; use **getOrderPreview** for full-order validation, planned shipments and fulfillment fees. An item-level offer is not an all-cart commitment.[5]
- **Dynamics 365 Commerce transfer ETA preview** predicts arrival at a receiving **store/warehouse**, not the shopper's doorstep. Its new CSU APIs support Employee/Application roles, not anonymous/customer calls.[4]

Choose the merchant's actual order/fulfillment path. Do not copy a fast product badge, a warehouse date or an expired offer into an unconditional customer promise.

**Version/update**: The D365 article, updated **November 24, 2026**, marks the feature **preview** and requires headquarters/CSU/Store Commerce **10.0.50+**. The MCF guide identifies **Fulfillment Outbound v2026-07-04**, seller-only, with operation-specific regions/roles.[4][6] No January 1 same-day release or delivery-accuracy experiment was verified.

## 2. Business and architect Q&A

### Q1: Does a Shop Promise badge prove a specific delivery day?

No. Current Shop Promise separately assesses product benefits; Trusted delivery depends on the product category's order-to-first-carrier-scan performance. A store can remain Active while some products lose that benefit; products can still have returns benefits.[2]

Automated dates are separate predictions. They can still be displayed after Shop Promise is paused/off, and can exist even if Trusted delivery is absent. Online-store and Shop-app automated-date settings are separate.[1][2] A returns benefit must not become an agent's “fast delivery” assertion.

Automated dates require Basic/Grow/Advanced/Plus and eligible origin/destination/order combinations. The guide permits eligible Europe-to-Europe movements but excludes inter-region movements and even Australia-to-New-Zealand. It excludes pre-orders, subscriptions, digital and try-before-you-buy orders from this automated-date path.[1] Do not generalize its eligibility from the broader badge program.

Missing prediction may fall back to manual dates or a fulfillment-time description. Rate names such as “one day” can conflict with the actual date; Shopify recommends generic names rather than embedding transit claims.[1] Current date evidence and the customer's exact destination matter more than the name.

### Q2: Can Amazon MCF product offers validate the whole deadline basket?

The official workflow explicitly says `getOffers` is optimized for pre-checkout messaging. Postal-code inputs and approximate IP-location inputs are different evidence. Per-item offers/constraints must be read; empty offers for an item mean no requested tier can fulfill that SKU. Refresh stale estimates according to `expiryTime`.[5]

For the full order, `getOrderPreview` returns `plannedShipments`, each with offers containing `deliveryInterval`, `shipInterval` and `estimatedPrice`, plus constraints. **Ship** interval is when goods leave the fulfillment center, not when they arrive. One item's earliest date cannot be advertised as the complete multi-item basket's arrival.[5]

Those are merchant fulfillment fees, not a complete customer retail-cart payable total. The preview remains distinct from creating a fulfillment request. Native creation, processing, shipment and actual delivery are later records. Obtain approval for the real merchant order/service/cost; do not create an order simply because the agent read an estimate.

This is the seller's **Multi-Channel Fulfillment** inventory/API path, not Amazon Business buyer Ordering API acceptance quantities.[6]

### Q3: Can a consumer shopping agent use D365 transfer ETA as delivery evidence?

Not as a doorstep date. The preview calculates shipping-location ATP date plus configured warehouse-pair transport days. The destination is the receiving store. Missing transport days means no ETA/transfer creation, while an explicit **zero** means same-day transit; unknown must not be coerced to zero.[4]

Requested quantity matters: left blank, lookup finds earliest availability of any quantity. Default ATP horizon is today through 30 days, callers can request up to 180 days, and Inventory Visibility's configured horizon still limits results. No date in a window is not a fabricated later promise.[4]

Its CSU APIs support **Employee/Application**, not customer/anonymous roles. Transfer creation still requires existing permissions, same-legal-entity warehouses, sufficient ship-date stock and valid dates. Cross-company visibility does not authorize cross-company transfer. Windows/web Store Commerce are covered; Android/iOS retain standard lookup.[4]

An authorized merchant service can help an associate source stock, but that is a different business action from promising last-mile delivery to a shopper. Treat dates as UTC calendar dates as documented, preserve their meaning, and obtain separate purchase/transfer authority.

## 3. Decision and deadline architecture

```mermaid
flowchart TD
    A[Agent asked for delivery before deadline] --> B[Exact items quantity destination and deadline]
    B --> C{What does date describe}
    C -->|Shopify prediction| D[Check order/region and actual automated date]
    C -->|MCF item offer| E[Refresh expiry then full-order shipment preview]
    C -->|D365 transfer ETA| F[Store arrival and employee/application scope]
    D --> G[Compare actual destination and full required scope]
    E --> G
    F --> G
    G --> H{Enough current evidence}
    H -->|No| I[Explain unknown or use approved alternative]
    H -->|Yes| J[Customer approves exact order service and cost]
    J --> K[Native order then shipment and delivery receipts]
```

```mermaid
flowchart LR
    U[Shopper deadline] --> A[Shopping agent proposal]
    A --> C[Control plane<br/>Customer destination Quantity Deadline Purchase authority]
    C --> S[Shopify<br/>Current prediction separate from product benefits]
    C --> M[Seller MCF service<br/>Item offer then full-order preview]
    C --> D[Authorized D365 associate service<br/>Store transfer ETA preview]
    S --> O[Actual merchant order data plane]
    M --> O
    D --> T[Authorized store transfer<br/>Not doorstep delivery]
    T --> O
    O --> P[Payment Fulfillment Shipment Delivery]
    P --> R[Deadline and exception reconciliation]
```

```mermaid
sequenceDiagram
    participant U as Shopper
    participant A as Shopping agent
    participant Q as Merchant date service
    participant H as Authorized merchant
    participant O as Order/fulfillment
    U->>A: Need exact goods before deadline
    A->>Q: Read quantity destination scope and current dates
    Q-->>A: Prediction or store ETA or shipment preview
    A->>Q: Refresh expiry and validate full order if supported
    A-->>U: Explain actual destination confidence limits and cost
    U-->>A: Approve exact supported purchase or choose alternative
    A->>H: Authorized order proposal not raw elevated credentials
    H->>O: Execute native purchase/fulfillment if approved
    O-->>A: Order and actual shipment/delivery receipts
    A-->>U: Current result and unresolved deadline risk
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Shopify automated dates + current product benefits | Existing Shopify storefront delivery communication | Eligibility/fallbacks; badge benefit differs from predicted arrival | Supported plans/regions; Shop Promise US domestic program with own requirements | Plan, order/date integration, delay/customer-service operation |
| Amazon MCF offers/preview | Merchant inventory in Amazon fulfillment network | Item/IP approximation versus full-order shipments/fees; expiry | Seller-only Fulfillment Outbound v2026-07-04, required Amazon Fulfillment role | MCF services, estimate/preview calls, per-shipment and exception reconciliation |
| D365 Commerce transfer ETA | Associate/approved app sourcing to a store | Preview; missing transport configuration; quantity/horizon and role scope | 10.0.50+, Inventory Visibility/CDX/transport setup, Windows/web | Existing licenses/services, synchronization, store-transfer exception handling |
| Custom cross-system shopping agent | Compare genuine merchant paths before deadline | Team owns semantic normalization, freshness and exact approved destination | Merchant tools retain native authority | Models, adapters, state and order/delivery exception operation |

Shop Promise is documented as a free program; that is not free shipping, free merchant returns or a universal delivery guarantee.[2][3] No uniform per-order `official_list_price` or measured on-time rate was verified.

## 5. Measurement plan and visual study

Test a returns-only badge, absent automated date, wrong region, expired per-item offer, different shipment windows, ship-versus-arrival confusion, missing versus zero transport days, omitted requested quantity and consumer access to employee-only tools.

| Measure | Value | Evidence class |
|---|---|---|
| Correct date meaning, destination and full-order scope | `null` | `not_measured` |
| On-time delivery, purchase completion and P95 | `null` | `not_measured` |
| Uniform deadline-shopping rate | Unverified | Not `official_list_price` |
| Date/route cases and budgets | Architectural | `synthetic` |

`C_deadline = model/proposal + current estimate/preview + merchant review + native fulfillment + delay/exception handling`. Product-program eligibility thresholds are not measured model accuracy.

[Interactive H5](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/delivery-date-evidence-scope/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind exact product quantity, destination and customer deadline.
- [ ] Classify product prediction, ship interval, delivery interval and store ETA.
- [ ] Keep Shop Promise product benefits separate from automated dates.
- [ ] Verify actual plan/order/region eligibility and fallback text.
- [ ] Do not turn returns benefits or rate names into arrival guarantees.
- [ ] Refresh MCF offers by expiry and validate the full order.
- [ ] Read all planned shipments, costs and constraints.
- [ ] Keep MCF seller roles separate from buyer shopping identity.
- [ ] Respect D365 preview/version/device/Employee-Application limits.
- [ ] Preserve missing-versus-zero transit and exact requested quantity.
- [ ] No cross-company transfer from visibility alone.
- [ ] Obtain actual order/transfer authority and reconcile delivery separately.

### Official evidence

1. [Shopify automated dates, regions, fallbacks and product messaging](https://help.shopify.com/en/manual/fulfillment/setup/delivery-expectations/automated-delivery-dates.md)
2. [Shop Promise store/product benefits and date independence](https://help.shopify.com/en/manual/fulfillment/setup/shop-promise/eligibility.md)
3. [Current Shop Promise program overview](https://help.shopify.com/en/manual/fulfillment/setup/shop-promise.md)
4. [D365 Commerce ATP/transfer ETA preview, November 24 update](https://learn.microsoft.com/en-us/dynamics365/commerce/inventory-lookup-atp-transfer)
5. [MCF item offers, full-order preview and actual fulfillment workflow](https://developer-docs.amazon.com/sp-api/docs/place-fulfillment-order)
6. [Fulfillment Outbound current version, seller role and operation scope](https://developer-docs.amazon.com/sp-api/docs/fulfillment-outbound-api-v2020-07-01-use-case-guide)

AI-assisted synthesis. Older Shop Promise legal URLs returned 410 and were excluded as current guarantee evidence. No shipping accuracy, guarantee compensation or production shipment was independently tested.
