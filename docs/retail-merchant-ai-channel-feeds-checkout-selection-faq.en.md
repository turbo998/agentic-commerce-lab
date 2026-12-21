# Merchant AI shopping channels: feeds, ACP/UCP, cart transfer and checkout

**Language**: English | [中文](retail-merchant-ai-channel-feeds-checkout-selection-faq.md)  
**Shift**: December21,2026 · Round19  
[H5](../reports/2026-12-21-commerce-selection/merchant-ai-channels/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/merchant-ai-channels/index.en.html)

## ① 📌 Conclusions

**Discovery, transferring a cart to a merchant and checking out inside a particular AI channel are separate capabilities.** Implementing a standard does not grant platform admission; a feed does not update live carts or confirm purchases.

| Goal | Preferred path | Not implied |
|---|---|---|
| Accurate ChatGPT physical-product catalog | Current Business Hub/feed flow | Guaranteed display/ranking/in-channel checkout |
| Structured ChatGPT lookup/cart actions | Supported plugin/checkout/handoff | Feed itself can purchase |
| General agent-ready checkout | Applicable ACP/UCP capabilities | Every platform/market/product is live |
| Google UCP surface | Merchant Center/project admission/attributes/API | All protocol business types are enabled on this channel |
| Shopify Agentic plan | Plan/channel-specific admin setup | All Shopify plans/channels default to direct checkout |

No actual applications/uploads/channel changes/shopping/payments. Exposure/conversion/freshness/TCO `not_measured`.

## ② 🎯 Q&A

### Q1: Does implementing ACP/uploading a feed automatically list and sell in ChatGPT?

No. ACP explicitly says platforms manage participation and protocol implementation does not automatically list products.[S1] OpenAI's current feed guide separates catalog data from browser capability: live website/plugin still validates offers; Business Hub identity/setup requirements apply.[S2]

The current schema uses one purchasable item/variant per row, stable item/group/offer IDs, and no price in offer IDs. Search eligibility does not guarantee display; checkout is separately enabled.[S3] Unknown stock is not in stock, and one ambiguous row cannot replace size variants.

Keep stable PIM/ERP/store/channel mappings and sync/error history. Original merchant pricing/inventory/order systems still validate transactions. Feed acceptance is not inventory reservation.

### Q2: Are UCP, Google integration and Shopify agentic storefronts identical in scope?

No. Protocol capabilities differ from platform admission/product/user rules. Google's current integration-hub guide covers gradual US early access/select merchants—not universal UCP availability.[S4]

Google checkout opts in, defaulting false when absent; eligible cart transfer can default included under its required profile/eligibility conditions. Restrictions on subscriptions/preorders in this Google checkout surface do not establish that the UCP protocol cannot support those types.[S5][S6]

The current Shopify Agentic-plan guide specifically covers merchants **without a Shopify online storefront** on that plan. Direct selling defaults off; setup/channel opt-in apply. Channels use different catalog paths, and actual admin options govern availability.[S7] Do not substitute stale snippets for current conditions.

### Q3: Where can a working API still choose the wrong product or silently change channels?

First, identity mapping. Google feed IDs must match Checkout IDs or use the defined merchant_item_id mapping. Never infer size/seller by title.[S5] OpenAI plugin guidance returns location-specific variant prices/availability/fulfillment/checkoutability; unknown, unavailable location and in-stock-but-not-checkoutable differ.[S8]

Second, Google `native_commerce` **overwrites the whole group** per upload. Include all applicable cart/checkout flags; partial updates can erase exclusions and change behavior.[S5]

Third, guest discovery is not private order access. OpenAI recommends guest lookup/cart tools with preserved carts on sign-in, while private orders/checkout retain their own identity/authority. Return explicit handoff for unsupported steps, not invented order success.[S8]

## ③ 🧭 Architecture

Choose the merchant capability being enabled.

```mermaid
flowchart TD
    A["AI commerce channel"] --> B{"Goal"}
    B -->|Discovery| F["Feed/Catalog/Merchant Center"]
    B -->|Cart to website| C["Supported cart transfer/handoff"]
    B -->|In-channel purchase| X["Merchant/channel/product admission + checkout"]
    F --> V["Stable item/variant/offer/current data"]
    C --> V
    X --> V
    V --> R["Original live price/stock/cart validation"]
    R --> P["Customer approval/original payment-order result"]
```

Separate feeds/adapters/core transactions, not multiple inventory truths.

```mermaid
flowchart LR
    PIM["Master data/ERP/store catalog"] --> M["Item-variant-offer/market/currency mapping"]
    M --> F["OpenAI feed/Shopify Catalog/Merchant Center"]
    F --> D["AI discovery/comparison"]
    D --> G["Plugin/ACP/UCP/website handoff"]
    G --> C["Original cart/prices/stock/fulfillment"]
    C --> A["Consent/payment authority"]
    A --> O["Orders/funds/service"]
    O --> R["Channel/merchant reconciliation/receipts"]
```

Flags cannot impersonate commercial checkout admission.

```mermaid
sequenceDiagram
    participant Merchant
    participant Channel
    participant Buyer
    participant Backend
    Merchant->>Channel: Approved catalog/capability setup
    Channel-->>Buyer: Eligible discovery, not an order
    Buyer->>Channel: Select exact item/variant/seller
    Channel->>Backend: Current market/price/stock/checkoutability
    alt Channel or step unsupported
        Backend-->>Buyer: Explicit reason/supported website handoff
    else Supported and approved by buyer
        Channel->>Backend: Current cart/scoped checkout
        Backend-->>Channel: Original order/payment or pending
        Channel-->>Buyer: Truthful receipt/merchant support
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Risk/operations | Fee/TCO |
|---|---|---|---|---|
| OpenAI feeds | Physical-product discovery | Business Hub/IDs/snapshots/quality | Not carts/orders; eligibility not display/checkout | Data sync/admission/channel terms |
| Plugin/browser | Existing site/structured actions | Browser maintenance or tools/auth/transactions | Merchant validates; explicit handoff; plugins not automatically faster | Development/hosting/backend/payment/support |
| ACP | Programmatic checkout | Standard/compatible PSP/orders | Implementation not listing; merchant accepts transactions | Open standard not free platform/PSP |
| UCP/Google surface | Applicable carts/checkout | Merchant Center/attributes/capabilities/testing | Project/products/cart-checkout defaults differ | Platform/integration/operations/payment terms |
| Shopify Agentic plan | Non-Shopify storefront merchants | Identity/policies/external URLs/catalog sync | Plan-specific default off/opt-in/admin/customer eligibility | Plan/channel/checkout/payment/adapters |

No universal platform/market/product coverage or unit-price claim.

## ⑤ 🧪 Conversion/cost plan and seven cards

```text
Plan:variants/multi-seller/unknown stock/price changes with stable IDs
     /checkout disabled/overwritten cart flags/partial variants/guest-login cart continuity
TCO = master data/sync + admission/config + protocol/plugin/site adapters
    + current prices/stock + payments/fulfillment/service/reconciliation/observability
Funnel = eligible discovery→actually purchasable→cart→consent→original order success
Feed rows, impressions and redirects are not duplicate conversions
Exposure/conversion/checkout success/latency/fees:not_measured
```

[H5](../reports/2026-12-21-commerce-selection/merchant-ai-channels/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/merchant-ai-channels/index.en.html) cover feed-without-checkout, different defaults and group overwrites. Readiness, not revenue/model benchmarks.

**Daily watch**: This shift read current OpenAI Business Hub/feed/plugin, Google cart/default/overwrite and Shopify Agentic-plan bodies. Old ChatGPT-path snippets do not prove current universal checkout. Validate official conditions and actual admin eligibility.[S2–S8] No production onboarding or same-day launch claim.

## ⑥ 🛠️ Launch checklist

- [ ] Separate feed/discovery/cart transfer/checkout goals and authorities.
- [ ] Verify merchant/platform/plan/market/product/customer eligibility.
- [ ] Open protocol is not automatic listing/free service.
- [ ] Stable item/group/offer IDs; prices do not define identity.
- [ ] Map variants/sellers/markets/currencies to actual backend IDs.
- [ ] Distinguish unknown/missing/unavailable location/in stock.
- [ ] Expose sync failures/delay; feeds are not reservations.
- [ ] Preserve Google cart/checkout flags under group replacement.
- [ ] Validate actual Shopify plan/channel defaults/options.
- [ ] Separate guest carts from authenticated private data.
- [ ] Reconfirm out-of-scope totals/tax/shipping/cart changes.
- [ ] Explicit handoff for unsupported steps, not fake orders.
- [ ] Preserve business keys and reconcile order/funds/fulfillment/service.
- [ ] Authorize actual uploads/channel changes/purchases/trials separately.

**Official sources, accessed December22 BJT**

- [S1 ACP participation FAQ](https://www.agenticcommerce.dev/)
- [S2 OpenAI feeds](https://developers.openai.com/commerce/guides/submit-product-feeds.md)
- [S3 Product schema](https://developers.openai.com/commerce/specs/file-upload/products.md)
- [S4 Google integration hub](https://developers.google.com/merchant/ucp/guides/merchant-center/overview)
- [S5 Merchant Center eligibility](https://developers.google.com/merchant/ucp/guides/overview/merchant-center)
- [S6 UCP capabilities](https://ucp.dev/)
- [S7 Shopify Agentic plan](https://help.shopify.com/en/manual/online-sales-channels/agentic-storefronts/agentic-plan-setup.md)
- [S8 Plugin responsibility](https://developers.openai.com/commerce/guides/build-a-plugin.md)

The official H5 Microsoft icon identifies reference product/fulfillment ERP Supply Chain Management, not a protocol/channel or completed connector. AI-assisted research; no actual merchant actions.
