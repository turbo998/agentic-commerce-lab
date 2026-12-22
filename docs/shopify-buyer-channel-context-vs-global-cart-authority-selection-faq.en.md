# Shopify buyer/channel context versus global discovery and cart authority

[中文](shopify-buyer-channel-context-vs-global-cart-authority-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/shopify-context-authority/index.en.html)

## ① Summary: a contextual product price is not portable checkout authority

**Treat discovery scope, merchant-local buyer context and purchase authority as separate contracts.** Shopify Storefront GraphQL `@inContext` changes the interpretation of requests to a merchant store. Global Catalog discovers across merchants; Storefront Catalog is merchant-local. Shop MCP carts and checkouts belong to one merchant each. None of those facts transfers a company price, channel entitlement or buyer permission to a different merchant. [S1–S6]

The **synthetic case**: a retail/B2B buyer compares public offers, then signs into a merchant with company-location pricing. The application previously displayed another country's public price and operates multiple sales channels. An assistant must explain why the current cart total differs, without disclosing another company's price or silently completing under stale context.

This topic addresses **context precedence, cache partitioning and document-update semantics**. It is not a repeat of merchant feed onboarding, ACP/UCP channel enrollment or generic catalog access controls. No production shop, private price or real buyer was queried.

Evidence accessed **2026-12-23 BJT**. The official `channelId` changelog was posted **2026-07-15** and names Storefront API **2026-10**; this is not a new December launch. GraphQL examples here are pinned conceptually to 2026-10. The contextual-query page separately labels subdivision support **unstable**: do not infer it exists in the pinned stable version. Catalog, UCP auth and Shop MCP guides are rolling documents; availability and client permissions remain account/merchant specific. This is synthetic architecture readiness, not a model benchmark: `independently_reproduced=false`, all commercial KPIs `null / not_measured`.

## ② Q1 / Q2 / Q3: resolve effective context instead of trusting the last prompt

### Q1: whose buyer/country context wins after a cart has an identity?

For Storefront GraphQL cart queries/mutations, Shopify says `@inContext` applies until buyer identity is set by cart creation or `cartBuyerIdentityUpdate`. Thereafter **cart buyer identity takes precedence over conflicting context values such as country**. Other arguments, including language, visitor consent and channel, keep applying. Do not simplify this into “all context is ignored after login.” [S1]

Buyer contextualization can include customer access identity and company location. A free-text company name is not that identity. Authenticate through approved flows; obtain company-location eligibility from the merchant rather than letting the model invent it. Storefront Cart `cost` is **estimated**, uses buyer identity for international pricing and can change at checkout. Re-read the cart after a legitimate identity/location change and ask for approval again if the payable scope changed. [S1][S5]

Persist both **requested** and **effective** context. The response's `extensions.context` reports applied country/language, not proof of every channel entitlement or company contract. Do not claim that a language change selected a different legal buyer, or that a public Global Catalog result includes the buyer's private company price.

### Q2: can `channelId`, a global product identifier or keyless discovery select any merchant channel?

**No.** `channelId` must belong to the same store and app/requesting API client. The changelog says omitted channel uses the first channel owned by that client. An app owning multiple channels should select explicitly and validate the merchant/channel mapping; omission is not proof of the buyer's intended channel. Invalid ownership is an error, not permission to retry against arbitrary IDs. [S1][S2]

Global and Storefront Catalog implement a UCP Catalog capability but have different scopes. Catalog identity and GraphQL sales-channel context are not interchangeable. Preserve returned merchant domain and variant ID when building the **merchant's** cart; a global grouping or product match is not a substitute for the exact merchant variant. Saved Catalog parameters/filters take precedence when a saved slug is used; do not assume prompt filters broaden that configuration. [S3][S6]

Catalog usage rules allow price/availability caching **up to ten minutes**, not a ten-minute price guarantee; refresh for checkout. Partition any permitted application cache by interface, merchant, channel, buyer/company eligibility, country/currency and version. Keep private B2B responses out of shared public caches. These cache-key controls are our architecture recommendation, not a Shopify guarantee. Product-data access is not permission to build a standing index, train a model or bulk redistribute results. [S3]

### Q3: why do working cart tools still not authorize payment or safe edits?

UCP auth tiers distinguish catalog/cart/checkout access from `complete_checkout` permission and order access. Anonymous or Signed access is not payment completion authority. Token-tier merchant `tools/call` requests require the **present buyer's actual IP**, including read-only requests; a scheduled job cannot invent a placeholder or substitute the agent server's IP. Global Catalog has a different header requirement. Keyless access is not production throughput approval. [S4]

Shop MCP says a cart or checkout is created only when the shopper asks; interest alone is insufficient. A cart or `create_checkout` places no order. Each merchant needs its own checkout. For Shop MCP updates, `update_cart` / `update_checkout` **replace the entire document**: omitted lines/fields are removed. Read a fresh document, identify lines by their line IDs, preserve unrelated/unknown fields and inspect returned totals/messages. Do not transfer these replacement semantics to Storefront GraphQL mutation inputs. [S6]

When checkout is ready, show required merchant warnings, links and the returned checkout-summary disclosure unchanged; do not reconstruct it from model arithmetic. Normal completion needs client permission and buyer confirmation; the documented prior spend-permission/reviewer exception is bounded and is not inferred from login or a previous cart. Merchant refusal or `requires_escalation` means handoff, not a new checkout to evade review. Only `completed` **with an order** confirms Shop MCP purchase completion. Checkout access URLs and payment instruments are sensitive; do not log them. [S6]

## ③ Three diagrams: effective-context decision, architecture and authorization sequence

Logical responsibility boxes are used instead of vendor icons; every decision is labeled in text.

### Effective-context decision tree

The application separates public discovery from the merchant-local, effective buyer/cart state.

```mermaid
flowchart TD
    A["Synthetic product question"] --> B{"Discovery or merchant-local purchase?"}
    B -->|Discovery| C["Global Catalog; preserve seller and variant"]
    B -->|Merchant-local| D["Validate store, app and channel ownership"]
    C --> D
    D --> E{"Cart buyer identity already set?"}
    E -->|Yes| F["Cart identity overrides conflicting country/buyer context"]
    E -->|No| G["Apply supported requested context"]
    F --> H["Language, consent and channel still apply"]
    G --> I["Read effective cart and estimated cost"]
    H --> I
    I --> J{"Current total and authority approved?"}
    J -->|No or changed| K["Explain, refresh and obtain review"]
    J -->|Yes| L["Permitted completion or buyer handoff"]
```

### End-to-end architecture

Context resolution belongs in deterministic services, not model memory. GraphQL and Shop MCP keep distinct adapters and schemas.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer"] --> A["Agent explanation and proposal"]
        A --> P["Identity, policy and purchase approval"]
        C["Store, channel and buyer eligibility registry"] --> P
    end
    subgraph DP["Commerce data plane"]
        G["Global or Storefront Catalog"] --> R["Seller and variant resolver"]
        R --> X["Context resolver and partitioned cache"]
        P --> X
        X --> S["Storefront GraphQL adapter"]
        X --> M["Shop MCP adapter"]
        S --> L["Effective cart, quote and attempt ledger"]
        M --> L
        L --> V["Current total and authority validator"]
        V --> Q["Merchant checkout or buyer handoff"]
        Q --> E["Order evidence and reconciliation"]
    end
    E --> U
```

### Buyer/channel authorization and order sequence

Buyer changes invalidate assumptions before payment; a discovery result is never itself a purchase approval.

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant C as Context and policy service
    participant S as Merchant cart adapter
    participant M as Merchant checkout
    participant L as Quote and order ledger
    A->>C: Selected seller and variant; requested channel/context
    C->>C: Validate store/app/channel and buyer eligibility
    C->>S: Read current cart with supported context
    S-->>C: Effective identity, cost and warnings
    C->>L: Record requested/effective context and quote version
    C-->>B: Explain updated price and purchase scope
    B->>C: Confirm current scope
    alt Client permission and checkout readiness confirmed
        C->>M: Submit once through correct interface
        M-->>L: Current checkout state and order if completed
        L-->>B: Evidence-based order status
    else Buyer review or permission missing
        C-->>B: Merchant handoff; no alternate-checkout workaround
    end
```

## ④ Comparison matrix: select the interface and state contract explicitly

| Interface / route | Fit | Integration | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Storefront GraphQL contextual requests | Merchant-owned storefront with explicit country/language/channel and B2B identity | Pinned API, own store/app channel, buyer identity and current cart | Cart identity precedence; estimated cost; unstable-only fields not stable guarantees | Merchant-local GraphQL, not global discovery or general checkout permission | Existing Shopify/app plan and integration/identity support; actual terms to verify |
| Global Catalog | Buyer-facing cross-merchant discovery | UCP Catalog interface, agent identity/profile and preserved attribution | No company-price portability; cache/use restrictions; production rate access separate | Search grouping is not a multi-merchant cart or seller acceptance contract | Access/partner terms and permitted query operations; no universal numeric fee verified |
| Storefront Catalog | Product retrieval within one merchant | Merchant UCP endpoint and agent profile/auth tier | Same tool names do not imply Global Catalog quota/scope | Merchant-local discovery; not GraphQL `channelId` ownership or checkout completion | Merchant/partner integration and request handling |
| Shop MCP cart/checkout | Buyer-directed purchase preparation with merchant totals | Merchant domain, exact IDs, fresh-document updates, disclosures and supported completion permission | Whole-document replacement; escalation, changed totals and access-bearing URLs | One merchant per checkout; logged-in buyer does not grant every client completion rights | Existing commercial terms plus query/update/approval/support work |
| Merchant checkout handoff | Missing completion authority or required merchant review | Preserve unchanged checkout URL privately for the buyer | Do not log access links or create another checkout to avoid escalation | Buyer finishes on merchant page; catalog access does not enlarge authority | Existing checkout terms; incremental handoff cost and outcomes unmeasured |

These are complementary interfaces, not interchangeable wrappers. No universal fee, GA admission, throughput or cross-protocol interoperability is established.

## ⑤ Cost and benefit: context correctness is an unmeasured control, not a conversion claim

The [seven-card report](../reports/2026-12-22-commerce-selection/shopify-context-authority/index.en.html) is architecture readiness: `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Proposed context perturbations have not been executed.

- `C_ops = F_plan_and_access + Σ(N_interface_operation × p_operation) + C_identity + C_context_cache + C_review + C_reconciliation + C_support`. Synthetic workload counts must distinguish search, refresh, cart mutation and checkout operations.
- `C_cache = C_partitioned_storage + C_invalidation + C_authorization_checks + C_refresh`. A larger cache hit rate does not justify violating price freshness, buyer isolation or data-use terms.
- `B_net = Verified_avoided_price_errors + Verified_avoided_manual_work + Verified_incremental_contribution - Incremental_cost - Verified_loss`. Establish monetary error value and attribution through an approved observation design; do not count prevented hypothetical incidents as measured savings.
- Measure discovery response, context refresh, buyer review and completed-order confirmation separately. A documented rate limit or cache ceiling is not a latency SLA or quote lock.

**Official price lists:** no numeric universal Catalog, Shop MCP or Agentic Storefront fee is quoted. The agentic-storefront legal terms point merchants to applicable Admin fee information; obtain the actual entity/merchant terms. Keep official list prices, negotiated fees, synthetic call volumes and real invoices separate. Unavailable fee detail is unknown, not zero. [S7]

## ⑥ Launch checklist and official sources

- [ ] Pin Storefront API version and exclude unstable-only fields unless explicitly approved.
- [ ] Validate same-store/same-app channel ownership and explicit channel selection.
- [ ] Preserve requested and effective context; do not claim the response extension proves all entitlements.
- [ ] Authenticate the buyer and company location; never derive private eligibility from free text.
- [ ] Apply cart buyer-identity precedence without discarding still-active language/consent/channel context.
- [ ] Separate public and private cache partitions and respect permitted data-use/cache limits.
- [ ] Preserve merchant domain, exact variant and attribution from discovery.
- [ ] Re-read cart/checkout after identity, country, company, seller or total changes.
- [ ] Keep Storefront GraphQL and Shop MCP update schemas separate.
- [ ] For Shop MCP replacement updates, preserve unrelated fields and match line IDs.
- [ ] Require buyer-requested cart creation and current purchase authorization.
- [ ] Verify completion permission and buyer presence; invent no IP placeholders for scheduled calls.
- [ ] Show required warnings, legal links and unchanged checkout-summary disclosure.
- [ ] Honor merchant escalation/handoff without recreating a checkout to avoid review.
- [ ] Keep access-bearing checkout URLs and payment instruments out of logs.
- [ ] Plan tests for channel mismatch, buyer/country conflict, private-cache leakage, stale totals and unknown completion; do not mark them passed without execution.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Contextual Storefront queries](https://shopify.dev/docs/storefronts/headless/building-with-the-storefront-api/in-context): precedence, supported arguments, channel ownership and unstable subdivision qualifier.
- **S2** [2026-07-15 channelId changelog for API 2026-10](https://shopify.dev/changelog/posts/new-channelid-argument-for-incontext-directive-in-storefront-api-2026-10): requesting-client ownership and omitted-channel behavior.
- **S3** [Shopify Catalog interfaces and usage rules](https://shopify.dev/docs/agents/catalog): global/local scope, saved-configuration precedence, attribution, caching and reuse restrictions.
- **S4** [UCP auth and rate limiting](https://shopify.dev/docs/agents/profiles/auth-and-rate-limiting): tier capabilities, completion permission and actual buyer-IP requirement.
- **S5** [Storefront Cart, 2026-10](https://shopify.dev/docs/api/storefront/2026-10/objects/Cart): estimated cost, buyer identity and web checkout.
- **S6** [Shop MCP carts and checkout](https://shop.dev/docs/checkout): one merchant per checkout, replacement updates, buyer review, spend-permission exception and completion evidence.
- **S7** [Agentic Storefronts terms](https://www.shopify.com/legal/terms-agentic-storefronts): seller/commercial responsibility; exact merchant fees require applicable terms.

AI-assisted original synthesis. No bulk catalog extraction, private buyer data or live commerce operations. Product, privacy and contractual commitments require human review.
