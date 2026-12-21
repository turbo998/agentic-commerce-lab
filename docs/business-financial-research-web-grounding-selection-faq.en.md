# Financial business intelligence grounding: Foundry Web IQ, current Perplexity APIs or primary filings?

**Language**: English | [中文](business-financial-research-web-grounding-selection-faq.md)  
**Shift**: December21,2026 · Round16  
[H5](../reports/2026-12-21-commerce-selection/financial-grounding/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/financial-grounding/index.en.html)

## ① 📌 Conclusions

**Separate public evidence retrieval, hosted research answers and auditable financial metrics.** Citations alone do not validate fiscal periods, currency, units, restatements or definitions—and never authorize lending/trading.

| Need | Preferred path | Acceptance boundary |
|---|---|---|
| Public web in a Foundry agent | Web Search/Web IQ; configured Bing Custom Search for domains | Public endpoints/data terms/model costs, not private ERP |
| Ranked evidence for own model | Perplexity Search | Snippets, shared multi-query limits, per-request billing |
| Hosted research/financial tools | Agent API | Sonar migration/typed outputs/coverage/delay/model-tools cost |
| Auditable annual/quarterly comparison | Licensed primary filings + validation + model explanation | Original statements/notes/definitions/versions/review |

No paid calls or actual company analysis. Accuracy/completeness/latency/benefits `not_measured`. No investment, credit or tax advice.

## ② 🎯 Q&A

### Q1: Can new projects retain old Sonar Pro/Deep Research endpoints and prices?

Not blindly. Official docs say Sonar Chat Completions support ended September27,2026. Synchronous/streaming requests continue through gradual Agent API reformulation; legacy async requests are unsupported and move to background mode.[S1] This does not mean every Sonar model vanished.

Agent API uses `input` and typed `output`, including search_results sources—not only choices[0]. A fully qualified Sonar model can still be selected under its new contract; do not copy old model IDs or treat vendor improvement claims as independent measurements.[S1]

finance_search provides public-company/ETF financial data, subject to symbol/exchange/geography/source coverage and possible delay/missing fields. Direct-model calls require sufficient steps.[S2] Financial tooling is not guaranteed real-time universal coverage.

### Q2: Why validate primary reports after dates, JSON and URLs arrive?

Search snippets are query-relevant extracts, not full pages; Search has no forced-live-fetch/cache-age parameter. Unknown dates are omitted.[S3] JSON schema constrains shape, not financial definitions. Official guidance warns against model-generated URLs inside JSON: use citations/search_results from actual tool outputs.[S4]

Preserve company/entity, metric definition, fiscal/quarter dates, currency/units, report/revision dates, source location and unknown status. Never equate last_updated with period-end, compare quarter and annual revenue without normalization, or replace missing values with zero.

For auditability, legally obtain primary disclosures/IR documents and notes, retain versions/locations, then explain. No actual filings were fetched; an SEC developer-page403 was not treated as verified API access. Unreadable sources mean insufficient evidence, not invented pages/citations.

### Q3: Does a private Foundry network keep Web IQ inside its compliance boundary?

No. Microsoft says web grounding uses public endpoints that do not respect VPN/private endpoints. Web IQ data may leave Azure's compliance boundary; Bing Custom Search has separate terms/DPA/geographic-boundary provisions.[S5][S6] Public queries must exclude private contract prices/customer lists/credentials/unpublished financials.

General Web Search requires no additional Bing connection. Domain restriction requires a Bing Custom Search resource/instance. Domain-restricted Web Search GA differs from the standalone Custom Search tool's preview.[S5]

Web IQ's GA web/news/browse APIs do not imply Commerce GA: Commerce Search/Offers/Product Details remain private preview on the price page.[S7] Public grounding, private RAG and transactional authority are different layers.

## ③ 🧭 Architecture

Select output/evidence responsibility, not a generic “search model.”

```mermaid
flowchart TD
    A["Public financial business research"] --> B{"Output/control"}
    B -->|Foundry agent| F["Web Search/Web IQ + own model"]
    B -->|Own model evidence| S["Perplexity Search + acceptance"]
    B -->|Hosted multi-step| P["Agent API/web-finance-fetch"]
    B -->|Auditable metrics| O["Licensed primary disclosures"]
    F --> V["Period/unit/definition/version/citation checks"]
    S --> V
    P --> V
    O --> V
    V --> R["Evidence-backed brief/explicit unknown"]
    R --> H["Separate authorized procurement/credit decisions"]
```

Private data must not automatically enter public queries.

```mermaid
flowchart LR
    Q["Public question only"] --> P["Public search/finance tools"]
    P --> E["Actual sources/fields/document state"]
    E --> D["Primary text/notes/version"]
    D --> V["Period/currency/unit/definition checks"]
    V --> L["Model explanation/citations"]
    C["Private enterprise data/access"] --> G["Separate authorized data path"]
    G --> R["Approved final synthesis"]
    L --> R
    R --> H["Business review, no automatic funds"]
```

Missing sources/conflicting definitions must remain explicit.

```mermaid
sequenceDiagram
    participant SA as Business researcher
    participant Agent
    participant Search as Public research
    participant Source as Primary source
    participant Gate as Evidence validation
    SA->>Agent: Company/period/metric/public scope
    Agent->>Search: Minimized public query/run config
    Search-->>Agent: Original results/sources/usage/unknowns
    Agent->>Source: Licensed necessary text/notes
    Source-->>Gate: Document/version/location or unavailable
    Gate->>Gate: Period/currency/unit/definition/source mapping
    alt Missing or conflicting
        Gate-->>SA: Unknown/not comparable/review items
    else Comparable and supported
        Gate-->>Agent: Validated structured facts
        Agent-->>SA: Cited brief, not investment/credit instruction
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration/structure | Evidence/compliance | Official units/TCO |
|---|---|---|---|---|
| Foundry Web Search/Web IQ | Existing Foundry governance | Model/search/citation annotations/toolbox | Public boundary/domain configuration/not private ERP | `official_list_price`: Web IQ Web Search$7/1000 calls; model extra |
| Perplexity Search | Own evidence/model pipeline | Ranked JSON/snippets/domain-date filters | Not full text; unknown dates; combined results | `official_list_price`: standard$5/1000 successful requests, Fast$1/1000 |
| Agent API | Hosted multi-tool research | Typed outputs/web-finance-fetch/schema | Coverage/migration/truncation/real sources | Model tokens + tool invocations; finance_search$5/1000 invocations |
| Primary reports/own RAG | Auditable comparisons | Parsing/period-unit-version/review | Rights/access/restatements/notes/unknowns | Licensing/retrieval/parsing/storage/models/review, unmeasured |

Other Web IQ list rates: Auto$8, Auto Advanced$9, Browse$1/1000 calls—not comparable model prices or equivalent quality.[S7] Read actual Foundry transactions, Agent tool calls and own-model bills.

## ⑤ 🧪 Reproducible budgets and seven cards

Synthetic Search workload:1000 query strings, five per successful standard request gives200×$0.005=$1; one per request gives1000×$0.005=$5.[S3][S8]

```text
Not an equal-quality80% saving experiment:
max_results is shared across queries; some may receive no results.
Rate limits count query units; billing counts successful requests.
Own model/full text/validation/storage excluded.
```

finance_search bills per invocation, not guaranteed one per business question. Full TCO includes model tokens, web/fetch, document rights, validation/archive/review.

Plan: annual/quarter confusion, million/billion units, namesakes, restatements, missing fields, unreadable sources, fabricated JSON links, legacy async, batch coverage and private query leakage. Actual quality/time/savings `not_measured`.

[H5](../reports/2026-12-21-commerce-selection/financial-grounding/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/financial-grounding/index.en.html) describe readiness, not reproduced vendor benchmarks.

**Daily watch**: This shift verified Sonar migration, finance_search scope and Foundry's December17 web-grounding update. Synchronous compatibility is not an unchanged legacy contract; Commerce remains private preview.[S1][S2][S5][S7] No claimed same-day release or performance measurement.

## ⑥ 🛠️ Launch checklist

- [ ] Separate Search/Agent/financial tools/primary evidence.
- [ ] Migrate current API/typed outputs; no copied legacy async/model fields.
- [ ] Fix entity/definition/period/currency/unit/report version.
- [ ] Source URLs from actual tool outputs, not generated JSON.
- [ ] Explicit unknown for missing/unreadable facts, never zero-fill.
- [ ] Page update time is not report period or quote timestamp.
- [ ] Delayed/missing coverage is not real-time/universal credit evidence.
- [ ] Public queries exclude private contracts/customers/credentials/unpublished data.
- [ ] Assess Azure networking/Web IQ/Custom Search terms separately.
- [ ] Verify domain settings/GA/preview/account availability.
- [ ] Budget batch requests/query limits/shared results separately.
- [ ] Include model/tool invocations/licensing/review.
- [ ] No automatic credit/procurement/trading from briefs.
- [ ] Authorize paid/actual-financial/production trials separately.

**Official sources, accessed December22 BJT**

- [S1 Sonar migration](https://docs.perplexity.ai/docs/agent-api/migrate-from-sonar/overview.md)
- [S2 Finance Search](https://docs.perplexity.ai/docs/agent-api/tools/finance-search.md)
- [S3 Search semantics](https://docs.perplexity.ai/docs/search/overview.md)
- [S4 Schema/citation warning](https://docs.perplexity.ai/docs/agent-api/building-agents/shape-output.md)
- [S5 Foundry comparison](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/web-overview)
- [S6 Web Search](https://learn.microsoft.com/azure/foundry/agents/how-to/tools/web-search)
- [S7 Web IQ pricing/status](https://learn.microsoft.com/web-iq/resources/pricing)
- [S8 Current Perplexity rates](https://docs.perplexity.ai/docs/getting-started/pricing)

AI-assisted research; no unverified service icons or actual company financial conclusions.
