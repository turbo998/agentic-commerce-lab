# Price-evidence Agent: requesting one-hour freshness does not cap every returned copy at one hour

[中文](retail-agent-price-evidence-cache-fallback-age-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no paid retrieval/crawl API or purchase. Prices, freshness success, latency and savings: `null / not_measured`.

## 1. Executive selection

**Case:** a retail procurement/comparison Agent requests public price evidence no older than one hour. This is a **synthetic enterprise policy example**, not a universal product-validity period or provider promise.

- **Current Exa Contents contract:** `maxAgeHours` determines when to try a fresh fetch. If fetching fails, the latest cached copy can be returned **regardless of age**. A positive threshold is not automatically a hard return-age cap.[1]
- **Firecrawl Scrapev2:** `maxAge` defaults to two days; `minAge` is cache-only and never triggers a fresh scrape, returning404 when no matching cache exists. These are not one cross-provider fresh switch.[2]
- **History versus current:** Exa `snapshotAsOf` returns the newest stored version before that instant, without live fetching. It does not reconstruct the complete market state.[1]

Choose **freshness admission before commercial recommendations**, retaining provenance, timing evidence and failures. Stale/unknown content may be labeled historical background, not executable current pricing or payment authority.

**Version/date:** current Exa OpenAPI2.0.0 Contents and Firecrawl endpointv2. No January1 release or live API behavior was verified. Parameters are not measured performance. This is not a repeat allowlist, change-tracking or billing-fanout comparison.

## 2. Business and architect questions

### Q1: Is maxAgeHours=1 plus HTTP200 sufficient?

No. The contract refreshes older content but can fall back to an arbitrarily old cache after fetch failure.[1] Successful content retrieval and policy-compliant freshness are different conditions.

Omission can use an existing cache of any age; `-1` is cache-only. `0` is described as live content fetched within the last60seconds, not a separate merchant-page visit for every caller. Deprecated `livecrawl` cannot combine with `maxAgeHours` and does not guarantee freshly fetched content.[1]

Inspect per-URL statuses and available provenance. `source` can be cached/crawled, but alone does not establish complete age. `publishedDate` estimates HTML **creation time**, not this crawl or quote expiry.[1] Missing trusted timing remains unknown; local retrieval time is not the age of source content.

### Q2: How do Firecrawl maxAge/minAge differ for current and historical work?

`maxAge` uses milliseconds, defaults to172800000(two days), and values above seven days face the documented soft cap except lockdown mode. Never copy an Exa hour value directly.[2]

`minAge` checks only cache; its documented value1 accepts any-age cached data. No match returns `SCRAPE_NO_CACHED_DATA`. This is not “wait one millisecond then fetch,” nor does404 establish missing price/stock.[2]

For history, Exa `snapshotAsOf` chooses a stored version at/before the instant. A date-only value is midnight UTC, not BJT day-end. Incomplete stored history cannot establish an exact former quote.[1]

Fix the observation contract for each task. Validate unknown parameter precedence rather than guessing; do not silently relax policy to obtain an answer. Preserve access failures and use authorized native merchant/human channels, not access-control workarounds.

### Q3: Does sufficiently fresh evidence authorize a price promise or purchase?

No. It may describe another region, currency, tax basis, quantity or membership condition; inventory/shipping can differ. Fresh observation is not this buyer's binding quote.

A proposed application record includes URL, product/merchant context, requested cache policy, response source, verifiable time, fallback/error, key terms and freshness verdict. These are **application evidence fields**, not a universal vendor response schema. Retrieval identities read permitted public sources without private RFQs, buyer records or payment data.

Label stale/unknown evidence as background or require human review. Purchasing needs current native merchant quotation or authorized seller confirmation, buyer approval and business-tool rights. Quote, order and payment receipts remain separate; neither cache hits nor model confidence grant authority.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Public price-evidence request] --> B{Current observation or history}
 B -->|History| C[Stored as-of with coverage limits]
 B -->|Current| D[Provider-specific cache contract]
 D --> E{Actual source and age established}
 E -->|Unknown or stale| F[Background or human review not current quote]
 E -->|Policy satisfied| G[Verify product region currency and terms]
 G --> H[Current merchant quote and buyer approval]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 Q[Buyer task and public-data boundary] --> P[Current or history and age policy]
 P --> G[Provenance admission and human review]
 end
 subgraph DP[Data plane]
 E[Exa Contents refresh and cache fallback]
 F[Firecrawlv2 cache or scrape]
 M[Native current merchant quote]
 O[Separate order and payment receipts]
 end
 P --> E --> G
 P --> F --> G
 G --> M --> O
 O --> A[Buyer authority and reconciliation]
```

```mermaid
sequenceDiagram
 participant A as Price-evidence Agent
 participant C as Content service
 participant G as Freshness gate
 participant M as Merchant or seller
 participant B as Buyer
 A->>C: Permitted public URL and cache policy
 C-->>G: Content status and available provenance
 G->>G: Check fallback source and actual timing evidence
 G-->>A: Fresh historical or unknown not zero price
 A->>M: Qualifying evidence enters current-quote verification
 M-->>B: Buyer-specific product quantity and full terms
 B-->>A: Independent purchase approval
```

## 4. Selection matrix and TCO

| Path | Fit/integration | Reliability/boundary | Ownership/ecosystem | TCO units |
|---|---|---|---|---|
| Exa current Contents | Known URLs/current observation/provenance; medium | Failed refresh can return old cache; source is not age proof | Application owns freshness admission | URLs, retrieval/checks, review, retention; rate unverified |
| Exa stored as-of | Permitted historical research; medium | Latest stored version is not an exact market snapshot; UTC dates | Explicit coverage and rights review | Historical URLs/cases, gaps and retention |
| Firecrawl Scrapev2 | Known-page extraction with cache policy; medium | Milliseconds, two-day default, cache-only minAge and missing-cache errors | Site authorization and service configuration separate | Pages/cases, scrape/evidence review, operations |
| Native merchant/human quote | Final purchasable terms; medium-high | Buyer/region/stock/total still required | Authoritative merchant systems with separate purchase/payment rights | Quotes/orders, integrations and human exceptions |

No vendor cache-speed claim is reused as measurement. Cache hits are not business value. `official_list_price=null`; this study does not repeat peer multi-query/fanout billing and has no freshnessP95 or conversion data.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/price-evidence-cache-fallback-age/architecture.en.svg)

Synthetic cases cover failed one-hour refresh returning old cache, missing source time, misused publication dates, hour/millisecond mistakes, no minAge cache, historical date-only and fresh but wrong-region content. Test admission design only; call no retrieval/crawl/merchant APIs.

A separately authorized pilot could measure stale/unknown admission errors, missing statuses, review time and final-quote differences. Current values/denominators, success, latency and savings are `null / not_measured`. The `volume * (primary + operations)` budget is not product price or billing. Missing stays missing; checkboxes create no payment approval.

## 6. Launch checklist and official evidence

- [ ] Define current/history, allowed age and permitted data, not a universal validity period.
- [ ] Verify native units, defaults, fallback and deprecated fields instead of one fresh boolean.
- [ ] Check each URL's status/source and trusted time; retrieval/publication time is not crawl age.
- [ ] Preserve failure, stale, missing cache/history as unknown without relaxed answer-seeking.
- [ ] Treat cache as evidence; verify buyer region/quantity/tax/stock and current merchant quote.
- [ ] Keep private buyer/payment data out of public retrieval; do not bypass site restrictions.
- [ ] Separate purchase, order and payment authority/receipts; synthetic checks do not prove production behavior.

Official bodies retrieved 2027-01-01 BJT:

1. [Exa Contents: maxAgeHours fallback, snapshotAsOf and statuses](https://docs.exa.ai/reference/get-contents)
2. [Firecrawl Scrapev2: maxAge/minAge and missing-cache behavior](https://docs.firecrawl.dev/api-reference/endpoint/scrape)

AI-assisted research, `synthetic`, `independently_reproduced=false`. Not verified prices, stock, cache performance or transactions.
