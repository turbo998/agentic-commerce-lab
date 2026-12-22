# B2B quantity tiers, pack units and charge eligibility before order approval

[中文](b2b-quantity-tier-pack-unit-charge-eligibility-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/quantity-pack-eligibility/index.en.html)

## ① Summary: a lower unit price can still be an invalid or more expensive order

**Validate orderable quantity, unit conversion, tier scope and charges before optimizing price.** Shopify B2B quantity rules and volume prices are distinct controls; commercetools applies tiers to the entire qualifying line quantity, not automatically across split lines; Dynamics 365 unit-dependent charges can change when the order unit changes. A language model must not round quantities upward or merge lines merely to obtain a lower displayed unit price. [S1–S7]

The **synthetic case** is an office-supplies procurement agent comparing packaged consumables. A request names packs, a commerce catalog prices a variant, and the ERP holds item-specific each/box conversions and charges. The proposed quantity qualifies for a cheaper tier only under a different aggregation or unit assumption. The buyer needs an explained, approval-ready total—not silent overbuying.

This topic covers **pre-order eligibility and unit/charge semantics**, not the earlier wholesale quote-lock, promotion-mutex or partial-return clawback topic. No private contract, live catalog or order was accessed. All examples are symbolic synthetic budgets; `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`.

Evidence accessed **2026-12-23 BJT**. Shopify API references pin **2026-10**; Help and commercetools documentation are rolling. Current Shopify plan documentation lists quantity rules/price breaks across Basic, Grow, Advanced and Plus, while **direct company/company-location catalog assignment is Plus-only**; do not repeat an old blanket “all B2B is Plus-only” rule or claim an unverified expansion launch date. Dynamics line-unit charges require **10.0.38+**, with the feature mandatory from **10.0.45**; enabled pricing modules affect configuration. These are documented prerequisites, not proof of any customer's enablement. [S4][S6]

## ② Q1 / Q2 / Q3: normalize meaning before selecting the cheapest offer

### Q1: are minimum quantity, increment, pack size and tier threshold the same?

**No.** Shopify quantity rules constrain eligible quantities of a variant; volume prices determine rates for qualifying variant quantities. The Help page says different variants cannot be combined to meet an increment, minimum or price break. A product-level rule applied to all variants is not permission to pool colors/sizes. It also says volume pricing fixes the price, so the catalog's overall adjustment discount does not apply. Do not promise that both reductions stack. [S1–S3]

Pack size is a separate item-master fact. A variant might represent an each, a pack or a case. Require the authoritative SKU/variant, ordered unit, priced unit, conversion rule and effective version. An increment alone does not establish how many physical units are inside a pack. Use approved product/variant-specific conversions; never infer a factor from names or a vendor photograph. D365 supports standard and product-specific conversions, precision and rounding. [S7]

**Evidence inconsistency:** the pinned Shopify `QuantityRule.maximum` field prose says the maximum must be “lower than or equal to” the minimum, while the Help page defines maximum as the greatest permitted quantity and the increment prose describes a minimum-to-maximum interval. This study does not silently adopt the contradictory inequality or claim that runtime behavior was tested. Use the merchant's returned rules, inspect mutation errors, and require sandbox/vendor clarification for ambiguous configurations before production. A normal business validation proposal is `minimum ≤ q ≤ maximum` when maximum is present, with valid increments; it is not a claim that the contradictory reference sentence is correct. [S1][S2]

### Q2: can the agent sum split lines, use progressive tiers or trust the lowest product price?

Not without the engine's exact contract. commercetools documents **all-units pricing**: once a tier's minimum is reached, that tier price applies to the whole quantity of the Product Variant **in that Line Item**. Separate lines—even for the same variant with different custom fields—must qualify individually. This is not progressive/graduated band billing and not automatic SKU-wide aggregation. [S5]

The same documentation says a Product Discount causes the tier to be ignored, and price selection does not use tiers when comparing prices to find the cheapest one. Therefore a locally calculated “best tier” over search results is not authoritative. Re-read the actual cart after quantity, line attributes or discount changes. External pricing has different responsibility: the application must obtain/set correct prices; it does not inherit all built-in price-selection behavior. [S5][S8]

Use `q × p_selected(q)` only for a documented all-units route. A progressive contract instead uses the sum of eligible quantities in each band times their prices. Do not relabel one formula as the other. Keep quote/contract scope, customer eligibility and validity in the evidence record. If changing quantity or merging lines affects delivery location, accounting dimension, customization or approval, obtain a new proposal/approval rather than “fixing” the cart to earn a tier.

### Q3: why can changing each to box alter total charges even after unit normalization?

D365 distinguishes **Specific unit** charges, which convert proportionally when a conversion exists, from **Specific unit match** charges, which apply only when the order line uses that exact unit. Physical equivalence alone therefore does not imply charge equivalence. If a conversion is missing, the documented Specific unit charge is not applied; an agent must flag the missing conversion for review rather than advertise the absent charge as negotiated free service. [S6]

If Unified pricing management is enabled, the cited page says its module-specific auto-charge setup applies instead of the Accounts receivable charge setup for sales orders/quotations. Read the actual pricing configuration and returned order totals; a valid unit formula from another legal entity/module is insufficient.

The approval artifact must include ordered quantity/unit, normalized quantity, selected price/tier, unit-dependent charges, taxes/delivery assumptions and the exact customer/contract context. If a quantity adjustment meets rules but exceeds the user's requested scope or budget, ask for a decision. A valid API quantity is not purchase authority, and payment terms are not proof that stock is reserved or a PO was dispatched.

## ③ Three diagrams: eligibility decision, architecture and order authorization

These are logical components, not vendor icons. The text describes each branch without color.

### Quantity and charge decision tree

An unverified conversion or ambiguous rule pauses the proposal before any order mutation.

```mermaid
flowchart TD
    A["Synthetic procurement request"] --> B{"Variant, order unit and pack meaning verified?"}
    B -->|No| H["Human clarification; no quantity invention"]
    B -->|Yes| C["Load customer rules, price scope and unit conversion"]
    C --> D{"Quantity valid and configuration unambiguous?"}
    D -->|No| H
    D -->|Yes| E["Apply engine-specific line tier and discount precedence"]
    E --> F["Calculate applicable unit-dependent charges"]
    F --> G{"Complete total within current approved scope?"}
    G -->|No or changed| I["Explain alternatives and obtain new approval"]
    G -->|Yes| J["Submit once and reconcile actual order"]
```

### End-to-end architecture

Product semantics, pricing and purchasing authority remain independent sources of truth.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer"] --> A["Agent: explain options"]
        A --> P["Policy, budget and approval"]
    end
    subgraph DP["Commercial data plane"]
        I["ERP/PIM unit and pack master"] --> V["Deterministic eligibility service"]
        C["Customer catalog and current quantity rules"] --> V
        T["Commerce tier and discount engine"] --> V
        D["ERP charges and pricing module"] --> V
        V --> Q["Versioned complete-price proposal"]
        P --> Q
        Q --> L["Approval and attempt ledger"]
        L --> O["Least-privilege order adapter"]
        O --> R["Actual order, errors and reconciliation"]
    end
    R --> U
```

### Authorization and order sequence

Changing unit or quantity invalidates previous total assumptions; the agent cannot approve its own overbuy.

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant V as Eligibility and pricing service
    participant E as Commerce and ERP engines
    participant P as Approval service
    participant O as Order adapter
    A->>V: Requested variant, quantity, unit and customer scope
    V->>E: Read rules, conversion, tiers, discounts and charges
    E-->>V: Current configuration, totals and any gaps
    alt Missing conversion or ambiguous rule
        V-->>B: Explain gap; no order submission
    else Complete proposal available
        V->>P: Versioned proposal and complete total
        P-->>B: Ordered unit, physical quantity and trade-offs
        B->>P: Approve exact proposal or reject adjustment
        P->>O: Unique authorized order attempt
        O->>E: Submit and inspect actual order result
        E-->>B: Evidence-based order/exception status
    end
```

## ④ Comparison matrix: quantity controls, tier calculation and charge semantics

| Route | Fit | Integration | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Shopify B2B quantity rules and breaks | Merchant-managed variant ordering with catalog pricing | Eligible plan/catalog assignment, authenticated buyer context, pinned API rules/breaks and current cart | Per-variant qualification; fixed volume price vs overall adjustment; maximum prose inconsistency needs validation | Quantity rule does not define physical pack conversion or ERP charges | Plan/app terms and integration; direct company catalogs need the documented plan |
| commercetools native price tiers | Composable commerce with scoped prices and all-units line tiers | Correct price mode, customer/channel/currency scope, current Line Items and discounts | Split lines qualify separately; Product Discount overrides tier use; cheapest selection ignores tiers | Native tier is not progressive billing or external-contract total calculation | Negotiated platform/operations terms plus pricing governance |
| D365 unit-dependent charges | ERP-authoritative sales/procurement quantities and charges | Supported version, conversions, legal entity and actual pricing-module setup | Exact-unit matching differs from proportional conversion; missing factor may suppress charge | Complements commerce pricing; not a storefront checkout or buyer payment approval | ERP licensing/integration, master-data maintenance and reconciliation |
| External contract/CPQ calculation | Contract truly requires a different unit or graduated pricing model | Approved pricing service with explicit formula, scope, validity and order mapping | Must maintain correctness and refresh; no inherited native-engine guarantees | Separate authority, not a model-computed discount override | Pricing-service contract, engineering, reviews and exception handling |

No evidence establishes a universally cheapest platform. Preserve each engine's semantics instead of forcing a common tier name onto different contracts.

## ⑤ Cost and benefit: symbolic totals, official terms and unmeasured outcomes

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/quantity-pack-eligibility/index.en.html) is not a benchmark. `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`; proposed unit/tier perturbations are unexecuted.

- `Q_normalized = Q_order × f_item_variant_unit` for a verified simple-factor conversion; use the configured equation/rounding when it is not simple. Missing factors remain unknown, not one.
- `Goods_all_units = Q_price_unit × p_selected_tier(Q_eligible_line)` only where the engine/contract uses all-units pricing. `Goods_progressive = Σ(Q_in_band_j × p_band_j)` only for a separately verified progressive contract.
- `Total_proposal = Goods_after_valid_discounts + Applicable_unit_charges + Freight + Tax + Other_contract_charges`. Prevent double-counting charges included in a price. Unknown tax/freight is a disclosed unresolved component, not zero.
- `C_agent = F_platform + N_queries × p_query + N_quotes × p_quote + C_master_data + C_approval + C_reconciliation + C_exceptions`. Quantities and unit prices for this budget are synthetic inputs until supplied.
- `B_net = Verified_avoided_overbuy + Verified_avoided_price_errors + Verified_avoided_work - Incremental_cost - Verified_loss`. A lower unit price is not savings if the approved demand is smaller or total charges rise.

**Official price lists:** no numeric vendor subscription/API price was verified or quoted. Plan eligibility and version prerequisites above are official product facts, not price quotations. Obtain entity/region/volume-specific licensing and partner terms; keep those separate from synthetic usage and product-quantity price examples.

## ⑥ Launch checklist and official sources

- [ ] Resolve exact item/variant, order unit, price unit and physical pack meaning.
- [ ] Load approved product/variant conversion, precision, rounding and effective version.
- [ ] Verify customer/catalog eligibility and current Shopify plan-specific assignment capability.
- [ ] Validate minimum, optional maximum and increments without silently correcting ambiguous documentation.
- [ ] Keep variant eligibility separate; do not pool colors/sizes without an explicit engine rule.
- [ ] Confirm all-units versus progressive pricing and per-line versus aggregated qualification.
- [ ] Preserve split-line customizations, delivery and accounting dimensions.
- [ ] Inspect Product Discounts, catalog adjustments and other precedence before claiming stackable savings.
- [ ] Verify D365 version/feature and actual pricing-module auto-charge setup.
- [ ] Flag missing unit conversions and unexplained absent charges; never present them as zero-price promises.
- [ ] Re-read current cart/order totals and errors after any quantity/unit change.
- [ ] Obtain new approval for overbuying, merging lines, changed charges or higher total.
- [ ] Plan sandbox cases for exact thresholds, invalid increments, split lines, promotion precedence, unit changes and missing conversion.
- [ ] Keep sandbox plans distinct from executed tests; unmeasured commercial metrics stay null.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Shopify quantity rules and volume pricing](https://help.shopify.com/en/manual/b2b/catalogs/quantity-pricing.md): variant scope and fixed volume-price/adjustment behavior.
- **S2** [QuantityRule, Storefront 2026-10](https://shopify.dev/docs/api/storefront/2026-10/objects/QuantityRule): fields and the explicitly disclosed maximum/minimum prose inconsistency.
- **S3** [QuantityPriceBreak, Storefront 2026-10](https://shopify.dev/docs/api/storefront/2026-10/objects/QuantityPriceBreak): minimum threshold and variant rate.
- **S4** [Shopify B2B features by plan](https://help.shopify.com/en/manual/b2b/getting-started/plan-features.md): current quantity features and direct-company-catalog restriction; no launch date established.
- **S5** [commercetools pricing and discounts](https://docs.commercetools.com/commerce/pricing-and-discounts-overview): all-units/per-line tiers, discount and price-selection behavior.
- **S6** [D365 units for line-level charges](https://learn.microsoft.com/en-us/dynamics365/supply-chain/sales-marketing/line-charges-specific-unit): version/feature, charge categories and pricing-module qualifier.
- **S7** [D365 manage units of measure](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/tasks/manage-unit-measure): product-specific conversions, precision and rounding.
- **S8** [commercetools pricing APIs](https://docs.commercetools.com/api/pricing-and-discounts-apis-overview): native tier and external-price responsibilities.

AI-assisted original synthesis. No copied source price tables, proprietary contracts or live procurement. Business/product commitments and ambiguous runtime behavior require human/vendor review.
