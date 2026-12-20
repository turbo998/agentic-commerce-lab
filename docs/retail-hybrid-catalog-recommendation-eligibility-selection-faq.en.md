# Retail hybrid catalog search: discovery is not purchase eligibility

**Language**: English | [中文](retail-hybrid-catalog-recommendation-eligibility-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 15  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/hybrid-catalog/index.en.html)  
**Evidence**: Official sources and `synthetic` cases; relevance, conversion, cost and latency are `not_measured`.

## ① 📌 Selection conclusions

**Discovery finds candidates; eligibility determines what this buyer can purchase now.** Scores, co-purchase patterns and indexed stock are not compatibility, exact-variant stock or payment authority.

- **Exact SKUs/natural intent**: Evaluate Azure hybrid keyword/vector retrieval; semantic ranking is optional, not a purchase probability.[S1]
- **Behavior recommendations**: Evaluate Algolia with event semantics, inferred pairs and eligibility filters.[S2][S3]
- **Existing Shopify store**: Prefer native search/discovery and verify unavailable-product/variant semantics.[S4]
- **Common boundary**: Trusted services enforce tenant/market/variant scope and merchant quote checks; prompts cannot widen catalog access.

**Capability watch**: Azure docs, updated November 17, describe parallel keyword/vector fusion. Algolia relaxed co-purchase is default and can infer pairs; strict depends on selected conversion events.[S1][S2] No same-day release or reused vendor benchmark is claimed.

## ② 🎯 Business and architect Q&A

### Q1: Why is frequently bought together not compatibility evidence?

Behavior is not compatibility. Relaxed can infer A–C through A–B/B–C; strict can include cart rather than purchase events by default.[S2] Alternative items in one cart do not prove a valid bundle.

Maintain compatibility, variants and business constraints independently. Missing evidence requires confirmation, not model-invented facts. Events support relevance/experiments, not money authority.

### Q2: Why can indexed stock filters still recommend an unavailable size?

Product stock can differ from the requested variant and synchronization can lag. Algolia filters and Shopify unavailable-result policies do not replace variant/market checks.[S3][S4]

Keep product, variant, merchant, market and price/stock versions. Backend authorization filters cannot be overridden by user queries/prompts. Distinguish timeouts and unknown from genuinely empty results.

### Q3: How choose Azure, Algolia, Shopify or custom agents?

Azure suits controlled indexes with exact identifiers and semantic intent. Test filtering/ranking per task; scores do not calibrate across systems.[S1]

Algolia suits existing events, with appropriate cold-start models—not invented events. Shopify fits single-store integration. Custom services handle multi-merchant permissions/eligibility but own governance, experiments and operations.

Keep confidential internal catalogs separate from public grounding. Retrieval success is not checkout, challenge handling or order success.

## ③ 🧭 Visual architecture

Choose by catalog authority and existing data.

```mermaid
flowchart TD
    A["Retail discovery"] --> B{"Primary catalog/ecosystem?"}
    B -->|Shopify store| C["Native search/discovery"]
    B -->|Behavior events| D["Algolia plus event review"]
    B -->|Controlled catalogs/SKUs| E["Azure hybrid/custom retrieval"]
    C --> F["Trusted tenant/market/variant eligibility"]
    D --> F
    E --> F
    F --> G["Merchant quote → buyer approval → checkout"]
```

Relevance and transactions are separate.

```mermaid
flowchart LR
    U["Buyer intent"] --> R["Keyword/vector/behavior candidates"]
    R --> E["Identity, access and event meaning"]
    E --> V["Variant/compatibility/market eligibility"]
    V --> P["Live merchant price/stock"]
    P --> H["Current-quote approval"]
    H --> C["Merchant checkout/money"]
    R --> X["Exposure/click/eligible-candidate experiments"]
    C --> X
```

Verify an exact purchasable variant.

```mermaid
sequenceDiagram
    actor Buyer
    participant Agent
    participant Search
    participant Eligibility
    participant Merchant
    Buyer->>Agent: Specifications/size and intent
    Agent->>Search: Authorized catalog search
    Search-->>Agent: Candidates, scores and index version
    Agent->>Eligibility: Exact variant/compatibility checks
    Eligibility->>Merchant: Current price/stock/market
    alt Missing evidence or ineligible
        Eligibility-->>Buyer: Confirmation or alternatives
    else Verified eligibility
        Merchant-->>Buyer: Complete current quote
        Buyer->>Merchant: Approve supported checkout
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration effort | Authority boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Azure hybrid | Controlled catalogs/identifiers/intent | Indexes, embeddings, sync/operations | Trusted filters/eligibility; scores not payment probabilities | Azure/custom agents | Services/queries/optional rank/embedding, unverified |
| Algolia Recommend | Existing events/products | Events/models/frontends | Inferred/strict event semantics; indexed filter not live stock | Algolia index/events/SDK | Agreement/recommendation/query/operations, unmeasured |
| Shopify Discovery | Single-store integration | Relatively lower | Unavailable/variant/market and checkout | Shopify | Merchant/app agreement, unmeasured |
| Custom eligibility | Complex multi-catalog/merchant | Highest; access/state/experiments | Explicit scope, compatibility and quotes | Configured APIs | Models/retrieval/tools/review, unmeasured |
| Public grounding | External discovery/intelligence | Retrieval/extraction/provenance | Not confidential catalogs/final eligibility | Selected APIs | Actual call mix and model costs |

No click/recall metric substitutes for purchase correctness or calibrated cross-engine scores.

## ⑤ 🧪 Conversion, cost and seven cards

```text
Eligible recommendation = qualifying variant/compatibility/market candidates
                          / displayed candidates
Measure orders, contribution after returns, errors and escalation separately
TCO = indexes/sync/embeddings + query/recommend/rank + model
    + eligibility/merchant APIs + review/operations
No full experiment/denominator: not_measured, not score-as-probability
```

Randomize buyers/accounts with fixed products, promotions and markets. Retain cold starts, stockouts, stale indexes, empty results and timeouts. Perturb ordering, language, similar variants and event types; do not manufacture training events.

The [seven cards](../reports/2026-12-20-commerce-selection/hybrid-catalog/index.en.html) define discovery/eligibility/transaction acceptance. No actual merchant/search account was invoked.

## ⑥ 🛠️ Launch checklist

- [ ] Separately validate exact SKUs and semantic intent.
- [ ] Co-purchase/relevance is not compatibility.
- [ ] Distinguish clicks, carts and purchases.
- [ ] Check exact variant/market, not just product.
- [ ] Trusted services enforce access.
- [ ] Separate indexed and merchant-live stock/quotes.
- [ ] Distinguish unknown/timeouts from empty results.
- [ ] No fabricated cold-start events/evidence.
- [ ] Separate public and confidential catalogs.
- [ ] Retain errors/failures/humans and post-return contribution.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Azure hybrid](https://learn.microsoft.com/en-us/azure/search/hybrid-search-overview), updated November 17.
- [S2 Algolia overview](https://www.algolia.com/doc/guides/algolia-recommend/overview).
- [S3 Algolia filters/setup](https://www.algolia.com/doc/guides/algolia-recommend/how-to/set-up).
- [S4 Shopify search](https://shopify.dev/docs/storefronts/themes/navigation-search/search.md).

AI-assisted research; verify account access, configuration, prices and experiments.
