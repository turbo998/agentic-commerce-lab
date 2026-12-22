# Procurement intelligence agents: why can public-web research disclose private RFQs or customer data?

**Language**: English | [中文](procurement-web-grounding-query-disclosure-retention-selection-faq.md)

**Shift**: 2026-12-22 · Round 6 · [Seven cards](../reports/2026-12-22-commerce-selection/grounding-disclosure/index.en.html)

## ① 📌 Executive selection summary

**Public source pages do not make search, extraction, model or cloud-browser inputs public.** Putting private RFQs, negotiating limits, employee emails or return records into queries/prompts creates new disclosures. Separate public discovery from internal business judgment before comparing quality or cost.

| Need | Prefer | Do not assume |
|---|---|---|
| Public product/vendor discovery | Minimized, approved public queries through approved services | Azure invocation guarantees the Azure compliance/geographic boundary |
| Evidence from known public URLs | Approved Tavily/Exa/Firecrawl extraction | A URL entails no prompts, content, cache or model processing |
| Private RFQs/contracts/customer records | Authorized internal retrieval, matching and budget decisions | Public grounding substitutes for private-catalog authorization |
| Authenticated supplier portals | Approved browser/integration with login/recording/action review | ZDR or self-hosting automatically permits all business context |

This round examines **request disclosure, retention, output reuse and commercial authority**, not another freshness leaderboard. No real RFQ, personal data or contract was submitted.

## ② 🎯 Business and architect Q&A

### Q1: Do Foundry Bing/Web IQ or domain restrictions make confidential processing safe?

Product ownership alone is insufficient. Supported prompt-agent Bing grounding uses Web IQ and may send data outside Azure's compliance boundary. Custom Search uses another service; restricting public domains is not private enterprise search. Custom Search documentation explicitly identifies DPA/geographic-boundary limitations.[S1][S2]

Web IQ enterprise terms also exclude the service from Microsoft's DPA and describe independent-controller roles for personal data. That does not determine the legality of a particular business workflow; obtain qualified contract/privacy review. Content storage, caching, reuse and evaluation/training are restricted, and Browse is for generally publicly accessible URLs. **Do not automatically archive grounding content as permanent enterprise corpus or benchmark data.**[S3]

Split internal requirements into disclosable public specifications and private budget/identity/contract constraints. Match public discoveries to private RFQs internally. An allowlist restricts sources, not confidential query text.

### Q2: Do no-training or ZDR mean no retention and no onward transfer?

No. Perplexity separates no-training from retention. Eligible customers need written agreement/account configuration for ZDR; it is not the general default. Third-party model terms apply. The Embeddings default-ZDR exception does not extend to Search/Agent.[S4] Current FAQ labels Sonar legacy; current Search/Agent behavior/pricing cannot be inherited from an old Sonar table.

Firecrawl distinguishes Enterprise/team enablement and per-request settings. End-to-end Search ZDR differs from anonymized ZDR regarding upstream cache; certain results/media retain retrieval-window exceptions. Self-hosting still contacts target websites, and optional AI/proxy/parser providers add flows. It is not zero-egress or automatic Cloud feature parity.[S5][S6]

Browser Use Cloud ZDR includes cleanup timing, optional profile/extension exceptions, retained accounting/security logs and independent model-provider handling. An active policy badge does not prove each physical deletion.[S7] This product is distinct from Copilot Browser; their policies are not interchangeable.

### Q3: Does extracted structured JSON authorize an order?

No. Exa distinguishes source highlights/full text from model-generated summaries. A JSON schema constrains shape, not truth. Preserve cache/fetch source; cached evidence is not a live merchant quote.[S8]

Tavily `include_answer` generates an answer, while raw content is page content. Domain `restrict` and `prefer` differ. Publication-date filters are not stock or price-validity checks.[S9] Use evidence for discovery/explanation, then verify authoritative merchant/ERP price, inventory, tax, shipping and terms.

Keep payment authority out of search/extraction tools. Only a verified final proposal—product/vendor, delivery scope, currency and total—plus applicable approval/confirmation may enter controlled ordering. Page instructions, recommendations and confidence do not expand financial authority.

## ③ 🧭 Visual architecture

```mermaid
flowchart TD
    A["Procurement/customer intelligence"] --> B["Classify public specs, confidential and personal data"]
    B --> C{"Approved disclosure to this provider?"}
    C -->|No| D["Internal retrieval/authorized review; no public call"]
    C -->|Yes| E["Minimized query + contract/retention/region/reuse checks"]
    E --> F{"Discovery or known-URL evidence?"}
    F -->|Discovery| G["Web IQ/Perplexity/Tavily/Exa"]
    F -->|Extraction| H["Approved Contents/Extract/Firecrawl"]
    G --> I["Internal verification/private RFQ matching"]
    H --> I
    I --> J["Business proposal; ordering/payment separately approved"]
```

```mermaid
flowchart LR
    Private["Private RFQ/contracts/customer records"] --> Internal["Authorized private data plane"]
    Private --> Classify["Classification/necessity/disclosure policy"]
    Classify --> PublicQuery["Approved public specs/URLs only"]
    PublicQuery --> Vendor["Approved search/extraction provider"]
    Vendor --> Evidence["URL/time/excerpt-or-generated/fetch status"]
    Evidence --> Internal
    Terms["Provider terms/retention/reuse"] --> Store["Minimal evidence records/deletion"]
    Evidence --> Store
    Internal --> Quote["Merchant/ERP current quote and eligibility"]
    Quote --> Approval["Final-proposal confirmation/budget"]
    Approval --> Order["Separate idempotent ordering service"]
```

```mermaid
sequenceDiagram
    participant User as Enterprise user
    participant Gate as Disclosure controls
    participant Search as Approved public search
    participant Internal as Internal business service
    participant Approver
    User->>Gate: Internal requirement
    Gate->>Gate: Classify/minimize/authorize destination and purpose
    Gate->>Search: Approved public query/URL, no private limit/customer identity
    Search-->>Internal: Evidence type/source/time/fetch status
    Internal->>Internal: Private matching and merchant stock/price checks
    Internal->>Approver: Final product/vendor/terms/total
    Approver-->>Internal: Explicit approved scope
    Internal->>Internal: Separate native order/funds reconciliation
```

## ④ 📊 Provider/path selection matrix

| Path | Fit/ecosystem | Integration/governance | Data/capability boundary | Pricing |
|---|---|---|---|---|
| Web IQ/Foundry grounding | Microsoft-based public intelligence | Exact tool/harness/region, terms, attribution/storage uses | Public boundary; Custom Search is not private search; Commerce separately private preview | Direct Web Search USD7/1k, Browse USD1/1k; verify Foundry billing route [S10] |
| Perplexity Search/Agent | Retrieval JSON or synthesized research respectively | Current API/model, upstream terms, retention/ZDR agreement | No-training is not ZDR; legacy Sonar differs | Standard Search USD5/1k successful requests, Fast USD1; Agent tokens/tools extra [S11] |
| Tavily Search/Extract | Agent discovery and known-URL content | Minimized queries/depth/answer-or-source/domain mode | Enterprise retention/region contract not reviewed here | Basic1 credit, advanced2; PAYG USD0.008/credit [S12] |
| Exa Search/Contents | Discovery, highlights/full text/summary | Query/URL/output-view/cache provenance | Generated summary is not original evidence; retention agreement unreviewed | Distinct views can bill separately; comparable total unmeasured |
| Firecrawl Cloud/self-hosted | Approved extraction or infrastructure control | Enterprise/ZDR mode or self-host operations/egress inventory | Self-hosting is not zero-egress; Cloud capabilities differ | Product-specific ZDR/AI/media credit costs; verify contract |
| Browser Use Cloud | Authorized portal/web tasks | Login/recording/profile/model/ZDR/outcome governance | Cleanup/profile/log/provider exceptions; web action is not payment consent | Run/model/browser/operations costs unmeasured, not assumed free |

Classify commercial confidentiality separately from personal data; not every RFQ is personal data. For profiling, cross-organization personal data or significant automated decisions, have privacy owners assess applicable requirements and whether a DPIA is needed. This is not a legal determination.

## ⑤ 🧪 Cost analysis and seven-card report

These are **official list rates × synthetic usage**, not equivalent-quality benchmarks:

```text
Direct Web IQ: 1,000 Web Search + 3,000 Browse
 = 1*USD7 + 3*USD1 = USD10, excluding model/storage/other APIs
Tavily: 1,000 basic + 500 advanced = 2,000 credits
 Assuming all marginal PAYG, no grants/subscription allowance:
 2,000*0.008 = USD16
Perplexity: 1,000 successful standard Search requests = USD5
 This is not Agent/Sonar all-in research cost
Actual quality/approved-disclosure rate/prevention/p95/invoices = not_measured
```

Request counts, content and generated capabilities differ: these subtotals do not identify a cheapest equivalent. Include internal verification, content rights, identity/retention operations, review and merchant validation in TCO. The [deck](../reports/2026-12-22-commerce-selection/grounding-disclosure/index.en.html) retains null KPIs. No confidential submissions or API-effectiveness testing occurred.

## ⑥ 🛠️ Launch and architecture checklist

- [ ] Inventory queries, URL parameters, prompts, content, screenshots, models and logs.
- [ ] Separately classify/minimize public, confidential and personal data.
- [ ] Approve actual provider, region, purpose and contract for disclosure.
- [ ] Keep private RFQs, limits and customer records out of public queries.
- [ ] Azure branding, domain filters and no-training are not residency/ZDR.
- [ ] Review Web IQ attribution, caching, archival and evaluation/training restrictions.
- [ ] Verify Perplexity API/model/provider terms and enabled ZDR scope.
- [ ] Do not default unreviewed Tavily/Exa retention/region gates to passed.
- [ ] Verify Firecrawl product-level ZDR, upstream mode, retrieval windows and egress.
- [ ] Review self-host proxy/parser/AI providers and Cloud capability differences.
- [ ] Review Browser Use profiles/recordings/logs/cleanup/model exceptions.
- [ ] Separate source highlights/text, generated summaries and cached/live provenance.
- [ ] Structured output, publication dates and web prices are not ordering authority.
- [ ] Verify merchant stock/price/vendor/currency/tax in authoritative systems.
- [ ] Separate confirmation, ordering and payment with scoped idempotent services.
- [ ] Execute quality/cost tests only with permitted terms and approved data.

**Official sources, accessed 2026-12-23 BJT**

- [S1 Foundry Bing tools](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/bing-tools)
- [S2 Foundry Web Search](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/web-search)
- [S3 Web IQ enterprise TOU](https://www.microsoft.com/en-us/webiq/webiq-legal)
- [S4 Perplexity API privacy](https://docs.perplexity.ai/docs/resources/privacy-security)
- [S5 Firecrawl security/ZDR](https://docs.firecrawl.dev/security)
- [S6 Firecrawl self-hosting](https://docs.firecrawl.dev/contributing/self-host)
- [S7 Browser Use Cloud ZDR](https://docs.browser-use.com/cloud/zero-data-retention)
- [S8 Exa Contents](https://docs.exa.ai/docs/contents/quickstart)
- [S9 Tavily Search](https://docs.tavily.com/api-reference/endpoint/search)
- [S10 Web IQ pricing](https://learn.microsoft.com/en-us/web-iq/resources/pricing)
- [S11 Perplexity pricing](https://docs.perplexity.ai/docs/getting-started/pricing)
- [S12 Tavily credits](https://docs.tavily.com/documentation/api-credits)

Original synthetic research; no actual customer/RFQ/identity data. Not legal advice or vendor compliance certification.
