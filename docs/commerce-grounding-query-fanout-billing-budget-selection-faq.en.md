# Commercial grounding budgets: one agent request is not one search billing unit

[中文](commerce-grounding-query-fanout-billing-budget-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> 2026-12-31 shift; price verification crossed into 2027-01-01 BJT. Shopping comparison, procurement intelligence and research collection; no paid provider calls. Cases `synthetic`, outcomes `not_measured`, published rates separately `official_list_price`. Not a model benchmark or a repeat of Sonar migration guidance.

## 📌 Executive selection

**Gate actual billing dimensions, not one assumed search per customer question.** Multiple queries can be one successful request; a tool invocation can add content retrieval, tokens, extra results, extraction formats or browser lifetime. Normalize units before selecting.[S1]–[S8]

Two actionable differences: Perplexity Search allows up to five queries in one successful request billed once; Tavily `auto_parameters` may choose advanced and raise Search from one credit to two, while explicit `search_depth` overrides automatic selection.[S1][S2][S3]

**A cheap successful response need not produce eligible commercial evidence.** Empty results or a captured 404 document can still be billable. Require model/market/currency, timestamp, seller and fulfillment context; use merchant authority for final quotes, not search-cost optimization as purchase approval.[S1][S6]

## 🎯 Q&A: why do similarly named Search APIs bill differently?

### Q1: Does bundling five product queries guarantee fivefold savings?

It can combine Perplexity Search **successful-request units**, not guarantee fivefold end-to-end business savings. Check independent eligible evidence, parsing/retries, content extraction and model use. Successful empty results are billed; invalid, rate-limited and upstream-failed Search requests are not billed that request fee.[S1]

Do not apply this rule to Agent API `web_search` fees or historical Sonar rates. Record API product, operation and version. Agent API adds tokens and tool invocations; this study does not reuse legacy Sonar prices.[S1]

### Q2: How do automatic depth, extra results and JSON exceed a one-credit budget?

If allowed automatic Tavily depth can select advanced, reserve conservatively for that permitted upper bound and reconcile `include_usage`, rather than retaining a basic-cost assumption. `max_results`, `include_raw_content` and `include_answer` remain manual. Automatic parameter selection is not unlimited spending authority.[S2][S3]

Exa Search includes ten results in its base; extra results cost more, and `/contents` bills per page **and content type**. Firecrawl Search rounds result groups upward, then adds scraped pages and formats. Search and fully structured product evidence are different workloads.[S5][S6]

### Q3: Does a session cap or failed final response guarantee no overspend?

No. Browser Use's ordinary session `maxCostUsd` covers model/search, not browser time/proxy, and is a pre-call soft cap: started work may exceed it. CDP disconnect does not stop billing; stop the browser and read final session cost.[S7]

Firecrawl can bill captured 404/500 documents with base/options; 401/403/429 have explicit base/option exemptions but particular completed scans have exceptions. Perplexity Decisions web_grounding can charge completed searches/successful fetches even if the overall request later fails. Track **product and stage**, not `success=false → cost=0`.[S1][S6]

## 🧭 Task selection, reservation and evidence acceptance

[Interactive cases and explicit budgets](../reports/2026-12-31-commerce-peer/study.html#grounding-fanout-budget) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/grounding-fanout-budget/architecture.svg)

```mermaid
flowchart TD
    A["Commercial information need"] --> B{"Required result layer?"}
    B -->|Discover URLs/products| C["Structured search: request/query/result units"]
    B -->|Known URL content/fields| D["Browse/Contents/Extract: page/format units"]
    B -->|Multistep synthesized answer| E["Agent: tokens + tool fanout"]
    B -->|Authorized browser interaction needed| F["Browser: model + lifetime + traffic"]
    C --> G["Quality/market/freshness/rights acceptance"]
    D --> G
    E --> G
    F --> G
    G --> H["Eligible evidence → merchant quote verification"]
```

```mermaid
flowchart LR
    U["User request"] --> P["Control plane: task/budget/data purpose"]
    P --> R["Reserve permitted depth/results/pages/formats/session"]
    R --> X["Provider adapters: distinct billing contracts"]
    X --> L["Usage ledger: stages/native usage/in-flight reservations"]
    X --> Q["Evidence acceptance: source/model/currency/time/fields"]
    L --> P
    Q --> M["Merchant price/inventory/terms authority"]
    M --> H["Buyer approval before transactions"]
```

```mermaid
sequenceDiagram
    participant A as Agent
    participant B as Budget service
    participant S as Search/content provider
    participant Q as Evidence acceptance
    A->>B: Product, parameters and fanout limit
    B->>B: Spent + in-flight + conservative new reservation within app budget
    B->>S: Bounded operation; no unauthorized depth/site/session expansion
    S-->>B: Native usage, partial results or stage failure
    B->>B: Reconcile actual cost; unsettled stays pending
    B->>Q: Results and retrieval context
    Q-->>A: Eligible evidence or explicit gaps
    Note over A,Q: Missing evidence is not zero inventory or purchase approval
```

Conservative application reservation is a design recommendation, not a claim that vendor caps provide atomic hard budgets.

## 📊 Six-provider billing and integration matrix

USD figures are retrieved `official_list_price`, not invoices, tax-inclusive quotes or total-path cost. Free credits and negotiated discounts are excluded from artificial comparisons.

| Option | Work layer / integration | Verified unit and rate fragment | Risk / ecosystem boundary |
|---|---|---|---|
| Microsoft Web IQ / Foundry Web Search | Azure agent grounding; Browse for known URLs | **Direct Web IQ APIs**: Search $7/1K calls, Browse $1/1K; Foundry tools bill search transactions on Foundry, not automatically one API call per agent turn | General search uses Web IQ; Commerce Search/Offers/Product Details private preview; review data boundaries [S4][S8] |
| Perplexity Search / Agent | Ranked results versus synthesized agent work | Standard Search $5/1K successful requests, up to 5 queries/request; Agent standard web_search $0.0025/invocation plus tokens | Do not mix same-vendor products or old Sonar rates; successful empty responses bill [S1] |
| Tavily | Search plus known-URL Extract | PAYG $0.008/credit; basic/fast/ultra-fast 1, advanced 2 credits/request | Auto may select advanced; reconcile usage; not a payable quote [S2][S3] |
| Exa | Discovery and known-URL content | Lite $4/1K requests including 10 results, extra results $1/1K each; contents $1/1K pages **per content type** | Results/summaries/Agent add cost; lowest base is not total [S5] |
| Firecrawl | Search, page extraction and structured capture | PAYG $2/1K credits; Search 2 credits per 10 results rounded up; ordinary scrape 1/page, JSON +4/page | Error document differs from no document; API access does not establish source rights [S6] |
| Browser Use | Authorized browser interaction as needed | Ordinary cloud browser $0.06/hour, per minute with 1-minute minimum; tokens/traffic/search additional | Ordinary cap excludes components; hand login/CAPTCHA/payment-sensitive steps to people, not bypasses [S7] |

Microsoft rules are cross-checked against official 2026-12-17/18 pages: **high confidence in the published units**, not tenant rates, tax or actual bills. No Sonar migration performance claim.

## 🧪 Eligible-evidence cost, examples and seven cards

`cost_per_eligible_evidence_set = actual_all_stage_cost / deduplicated_sets_meeting_predefined_fields_and_freshness`. Missing or zero denominator means no calculation. HTTP200, query count and URL count are not automatic replacements.

**Synthetic arithmetic over official rates, not bills**: one five-query standard Perplexity Search request is $0.005; one advanced Tavily PAYG request is 2×$0.008=$0.016; Exa Lite returning 20 results is $0.004+10×$0.001=$0.014; Firecrawl Search returning 11 results plus ordinary scrape+JSON on all 11 pages is 4+11×(1+4)=59 credits, or $0.118, excluding other options/special routing. Workloads differ; **these examples do not rank the cheapest provider**.[S1][S2][S5][S6]

| Item | Status / provenance |
|---|---|
| Published rates | official_list_price, sealed in price-evidence JSON |
| Assumed usage and arithmetic | synthetic, not actual provider usage |
| Conversion lift, eligible-evidence yield, payment success, P95 | not_measured / JSON null |
| Final bills, concurrent overspend, cap overrun | not_measured; approved tests/bills required |

[Seven cards](../reports/2026-12-31-commerce-peer/grounding-fanout-budget/index.en.html) omit latency/accuracy bars and plan multiquery, automatic depth, result tiers and partial-failure tests.

**Capability watch**: current automatic/billing contracts verified. Exa's official pricing blog is dated 2026-12-22; Microsoft metadata December 17/18. No same-day launch or highest-popularity evidence; metadata updates are not first release dates.

## 🛠️ Production review checklist

- [ ] Record provider/product/endpoint/version and request/query/result/page/format/token/minute units.
- [ ] Bound automatic depth, results, contents and concurrency; no unlimited model fanout.
- [ ] Reconcile native usage and stages; partial failures, empty success and pending bills are not zero.
- [ ] Actually stop browsers and read session costs; run cost is not the whole session.
- [ ] Define/deduplicate eligible evidence; missing evidence is not zero stock.
- [ ] Use search for candidates/explanations; revalidate final merchant price and inventory.
- [ ] Review query/content purposes, rights and data geography; access authorized content only.
- [ ] Confidence does not raise budgets or replace consent; no login/payment bypass.
- [ ] Date rate cards and contract scope; no unmeasured savings percentages or business lift.

### Official sources

- [S1 · Perplexity API products, units and rates](https://docs.perplexity.ai/docs/getting-started/pricing)
- [S2 · Tavily credits/PAYG](https://docs.tavily.com/documentation/api-credits)
- [S3 · Tavily Search auto_parameters](https://docs.tavily.com/documentation/api-reference/endpoint/search)
- [S4 · Direct Microsoft Web IQ API rates](https://learn.microsoft.com/en-us/web-iq/resources/pricing)
- [S5 · Exa base/extra results/content types](https://exa.ai/docs/admin/pricing)
- [S6 · Firecrawl credit rounding and failure billing](https://docs.firecrawl.dev/billing)
- [S7 · Browser Use session billing and soft caps](https://docs.browser-use.com/cloud/guides/billing)
- [S8 · Foundry grounding, data boundaries and billing resource](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/web-overview)

> **Prices and Azure capabilities verified 2027-01-01 BJT.** Terms change; confirm the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/) and applicable vendor contracts before commitments. Original AI-assisted synthesis, not production cost or model certification.
