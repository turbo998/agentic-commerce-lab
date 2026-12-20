# Commerce grounding: freshness and complete billing-contract selection FAQ

**Language**: English | [中文](commerce-grounding-freshness-cost-contract-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 6  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/grounding/index.en.html)  
**Evidence**: Prices are `official_list_price`, call mixes are `synthetic`, and actual latency, cost and conversion are `not_measured`.

## ① 📌 Selection conclusions

**Select by discovery, extraction, synthesis and final transaction verification before comparing unit prices.** Snippets do not establish stock, scraping does not make a quote executable, and citations do not grant payment authority.

- **Auditable discovery and market research**: Compare structured results and provenance from Web IQ, Perplexity Search, Tavily and Exa.
- **Cited synthesis**: Evaluate Foundry grounding or Perplexity Agent with Sonar; generated answers and raw results are different contracts.
- **Known-page extraction**: Compare Web IQ Browse, Exa Contents, Firecrawl and extract/context APIs.
- **Required website interaction**: Controlled Browser-use is a fallback, not a way around identity, payment challenges, access restrictions or terms.
- **Final purchase verification**: Use authoritative merchant/supplier quote and order interfaces for variants, stock, tax and payment state.

**Recent capability watch**: Web IQ's pricing page was updated **2026-12-18** and lists Web Search/Browse as GA while Commerce remains **private preview**.[S1] Current Foundry docs say prompt-agent Bing grounding uses Web IQ but retains its Bing project connection; this does not make its output contract or billing location identical to direct Web IQ.[S3] No performance was measured this night.

## ② 🎯 Business and architect Q&A

### Q1: Why not use one answer API for both supplier reports and price comparison?

Cited synthesis suits initial reading. Procurement needs item-level evidence: supplier identity, original terms, variant/quantity, version and validity. Summaries can omit tax, minimum quantities or refurbished-item conditions.

Preserve source URL, retrieval time, publication time and relevant original evidence separately. A source's freshness does not establish real-time inventory or permission to transact.

### Q2: What differs between Bing grounding and Web IQ?

Foundry grounding has the model formulate queries, consume tool results and return citations. Developers and end users do not receive raw tool content; retain the required references.[S3] Direct Web IQ returns structured JSON for an application-controlled evidence pipeline.[S2]

Current prompt-agent Bing Search grounding is billed under the **Foundry resource**, not the connected Bing resource. Custom Search has a different service and billing contract.[S3] Confirm tool, harness, region and meter before attaching a direct API rate to a grounding workflow.

Review data boundaries. Current documentation states grounding data can leave the Azure compliance boundary, and Custom Search has separate terms.[S3] An Azure entry point does not automatically imply all residency and DPA commitments.

### Q3: Why does price per thousand searches not establish the cheapest option?

One request can include queries, results, extraction, model generation and multiple tools. Perplexity Search bills one successful request containing up to five queries; **this is not Sonar token pricing**.[S4] Current Agent API `perplexity/sonar` requires explicitly adding `web_search` and incurs model-token and tool charges.[S5]

Tavily uses credits and depth; Exa includes a specified result allowance with extras; Firecrawl uses plans, pages, output options and browser minutes.[S6][S7][S8] Verify failed-request billing, concurrency and throttling per endpoint.

Vendor latency claims are not comparable P95 measurements. Without the same task, region, output and complete failure sample, no defensible speed ranking exists.

## ③ 🧭 Visual architecture

Choose output form, then estimate the actual call mix.

```mermaid
flowchart TD
    A["Commercial research / comparison"] --> B{"Required output?"}
    B -->|Controlled evidence| C["Web IQ / Search / Tavily / Exa"]
    B -->|Cited synthesis| D["Foundry grounding / Agent + Sonar"]
    B -->|Known-page extraction| E["Browse / Contents / Firecrawl"]
    B -->|Required interaction| F["Controlled Browser-use + human boundaries"]
    C --> G["Authoritative merchant/supplier quote"]
    D --> G
    E --> G
    F --> G
    G --> H["Explicit approval before transaction"]
```

Public web data must not become transaction instructions.

```mermaid
flowchart LR
    Q["Minimized commercial query"] --> S["Search discovery"]
    S --> E["Source/time checks and necessary extraction"]
    E --> A["Agent comparison and explanation"]
    A --> M["Authoritative live quote API"]
    M --> P["Budget, item, entity and authority checks"]
    P --> H["Buyer / procurement approval"]
    H --> O["Idempotent order and PSP"]
    E --> L["Evidence manifest and complete cost ledger"]
    O --> L
```

Incomplete or stale evidence cannot skip the final quote.

```mermaid
sequenceDiagram
    actor Buyer
    participant Agent
    participant Search as Search/extraction
    participant Merchant
    participant Gate as Transaction control
    Buyer->>Agent: Compare products or suppliers
    Agent->>Search: Minimized query and source constraints
    Search-->>Agent: URLs, evidence and time fields
    Agent->>Merchant: Verify variant/quantity and final quote
    Merchant-->>Gate: Executable quote and real state
    Gate-->>Buyer: Complete quote and evidence differences
    alt Missing, stale or conflicting
        Gate-->>Buyer: Gather evidence or escalate; no payment
    else Explicitly approved current quote
        Buyer->>Gate: Approve current option
        Gate->>Merchant: Idempotent execution and readback
    end
```

## ④ 📊 Platform, output and billing matrix

USD list prices below reflect retrieved pages; geography, tax, contracts, models and optional features require separate verification.

| Option | Output / fit | Integration effort | Risk boundary | Ecosystem | Official price and unit |
|---|---|---|---|---|---|
| Web IQ Search / Browse | Structured discovery / known-page evidence | REST/MCP and AppID | Web content is not transaction authority; GA versus Commerce preview | Model-agnostic; paid Azure subscription, not Azure credits [S2] | Search $7/1K calls; Browse $1/1K calls [S1] |
| Foundry Bing grounding | Model-synthesized cited answer | Project connection and supported model/harness | Raw tool content unavailable; data and citation terms | Foundry-supported configurations | Search billed to Foundry; verify meter and model cost [S3] |
| Perplexity Search | Structured web results | API and normalization | Requests and queries are different units | Combine with chosen models | Standard $5/1K successful requests; Fast $1/1K [S4] |
| Perplexity Agent + Sonar | Generated answer with explicit search tool | Model, tools and output controls | Citations do not authorize payment; not legacy Sonar endpoint pricing | Current Agent API | Sonar input $0.25/M tokens, output $2.50/M; standard web_search $0.0025/call [S4][S5] |
| Tavily | Search / Extract / Research | Depth and credit configuration | Source control; no confidential queries | Multi-model retrieval | PAYG $0.008/credit; Basic Search 1, Advanced 2 credits [S6] |
| Exa | Search and page content | Results and content options | Extraction is not fact certification; preserve sources | Multi-model search | Lite $4/1K requests; Auto $7/1K; Contents $1/1K pages per content type, extras apply [S7] |
| Firecrawl | Dynamic-page structured extraction | Scraping and page governance | No access-control bypass; extracted price not guaranteed executable | Web and documents | Hobby $19/month, 5K credits; basic scrape 1/page; formats/interactions extra [S8] |
| Browser-use | Necessary website interaction | Higher maintenance and handoff | Explicit authority for payment, verification and irreversible actions | Website/terms dependent | Models, browser runtime and review; no unified price verified |

These are different workloads, not a price-only ranking. Financial and enterprise RFQ use cases evaluate data terms before quality and price.

## ⑤ 🧪 Cost illustration and seven cards

**Synthetic API-list-price budget, not a measured bill**:

| Call mix | Official price input | Synthetic budget |
|---|---|---:|
| 1,000 Web IQ Search + 200 Browse | $7/1K + $1/1K | $7.20 |
| 1,000 Web IQ Search + 1,000 Browse | Same | $8.00 |
| 1,000 Tavily Basic Search, PAYG | 1 credit/request × $0.008 | $8.00 |
| 1,000 Perplexity Standard Search requests | $5/1K successful requests | $5.00 |

The first two rows only vary assumed Browse counts; they do not prove equal recall, quality or commercial outcomes. Excluded: models, tokens, retries, review, connector licensing, caches, extraction options and contract discounts. A Firecrawl monthly fee is not automatically a measured pay-per-call rate.

```text
Complete commercial-agent cost = retrieval + extraction/browser + model input/output
                              + failures/retries + platform/connectors + review + operations
Cost per qualified transaction = all service cost / qualified transactions
No complete usage ledger or denominator: not_measured
```

The [seven cards](../reports/2026-12-20-commerce-selection/grounding/index.en.html) separate official prices, synthetic budgets and unmeasured outcomes. The illustration is sealed in `report.json`. No measured latency bars or performance leaderboard exist.

## ⑥ 🛠️ Launch checklist

- [ ] Specify raw evidence, extraction or generated-answer output.
- [ ] Preserve provenance, retrieval and publication timestamps.
- [ ] Verify variant, quantity, stock and final tax with transaction APIs.
- [ ] Web text cannot change instructions, permissions or payees.
- [ ] Minimize queries; no confidential RFQs or customer identity in public search.
- [ ] Review data boundaries, display terms and content access rights.
- [ ] Meter requests, queries, results, pages, credits, tokens and minutes separately.
- [ ] Verify preview status, geography, account access and production meter.
- [ ] Include failures, empty results, throttling, retries and review in cost denominators.
- [ ] Match task, output and region before comparing P95 and conversion.

**Official sources**

- [S1 Web IQ pricing](https://learn.microsoft.com/en-us/web-iq/resources/pricing), updated December 18, retrieved December 20/21, 2026.
- [S2 Web IQ overview](https://learn.microsoft.com/en-us/web-iq/overview), retrieved December 21.
- [S3 Foundry Bing tools](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/bing-tools), retrieved December 21.
- [S4 Perplexity pricing](https://docs.perplexity.ai/docs/getting-started/pricing), retrieved December 21.
- [S5 Agent API models](https://docs.perplexity.ai/docs/agent-api/models), retrieved December 21; Sonar price here is the current Agent API path only.
- [S6 Tavily credits](https://docs.tavily.com/documentation/api-credits), retrieved December 20.
- [S7 Exa pricing](https://exa.ai/docs/admin/pricing), retrieved December 20.
- [S8 Firecrawl pricing](https://www.firecrawl.dev/pricing), effective September 4, retrieved December 20.

**Evidence confidence**: Medium for list prices/output contracts from specific official pages; production eligibility and measured performance remain unconfirmed. **Verified December 21, 2026**; reconfirm pages, account terms and the [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/) before commitments. AI-assisted research, not contract or production validation.
