# Supplier-policy monitoring agents: an applied source scope does not filter every evidence type

[中文](procurement-agent-approved-source-policy-monitoring-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic` procurement architecture; no paid search, crawler account, monitoring job, supplier contact or purchase was operated. Commercial metrics remain `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A procurement agent monitors approved suppliers' public warranty, cancellation and support policies before recommending a renewal. It should report **which permitted source changed, compared with which baseline, and what contractual applicability remains unverified**—not auto-amend a contract or pay a supplier.

The distinctive boundary is current Web IQ Scopes: for **Auto**, the named scope filters **Web and News only**. Other evidence types can be outside the scope **even when `scopeApplied=true`**. For an approved-source policy workflow, explicitly constrain the evidence types as documented, validate the returned URLs/types, and fail closed rather than retrying unrestricted.[1]

- **Approved discovery**: Web IQ Web/News with reviewed scopes; Auto only with an appropriate type restriction. Search permission is separate from permission to manage source policies.[1]
- **Known-URL change evidence**: Firecrawl compares exact team/URL/markdown/tag histories. “New” establishes a baseline; it does not prove a new supplier policy.[2]
- **Selective extraction**: Tavily/Exa can collect relevant content, but chunks, missing links and per-URL failures must not be interpreted as unchanged terms.[3][4]
- **Cited explanation / rendered page**: Perplexity Agent or a controlled Browser Use path can assist, with explicit provenance and access boundaries; neither certifies contract validity.[5][6]

**Dated development**: Microsoft's November 17, 2026 official announcement described Scopes as GA on Web/News and preview on Auto. The current guide, updated December 5, documents the evidence-type and propagation qualifications.[1][7] This is not a January 1 launch or verified production test.

## 2. Business and architect Q&A

### Q1: Is a named allowlist sufficient for the agent to accept everything returned?

No. In Web IQ, an empty inclusion list makes all non-excluded sources eligible. Exclusion wins over inclusion. Auto's other answer types are not constrained by those Web/News selectors; the guide shows `responseFilter: ["web", "news"]` for scoped Web/News evidence.[1]

Also distinguish policy management from runtime retrieval. A search API key cannot create scopes. Management needs the documented separate billing-account `CustomerApiAccess` grant, which is **not scopes-only/read-only**. Keep the runtime research agent away from policy-administration credentials. Named search scopes are not OAuth permission scopes.

`scopeApplied=true` confirms application for that request, not the latest definition on every replica. Scope propagation has no SLA; a successful publish or elapsed interval is not readiness proof. Review and verify changed definitions before dependent use. When approved sources are mandatory, do not remove the scope on error to “get an answer.”[1]

### Q2: Does a clean diff prove the supplier's terms did not change?

Only within the observation contract. Firecrawl's baseline key includes the exact source URL, team, markdown format and optional tag. Different `includeTags`, `excludeTags` or `onlyMainContent` settings make comparisons unreliable. A colleague using the same team/history can advance the “previous scrape”; it is not automatically your last human-approved contract baseline.[2]

Firecrawl's first observation is `new` with no previous scrape, and `changeTracking` can be absent after a baseline lookup timeout. `hidden` means the URL still works but is no longer discoverable via links/sitemap. None means “approved unchanged supplier.” JSON diff mode uses LLM extraction; validate material clauses against the original evidence. Its documented persistent snapshots require a deliberate data/rights decision.

Tavily Extract can return HTTP 200 with all valid URLs in `failed_results`; result order is not guaranteed. When `query` is provided, `raw_content` can contain selected chunks joined by `[...]`, not the complete policy. Its optional publication date is an estimate, currently beta—not the legal effective date.[3]

Exa Contents may use cached content. Text links are removed by default unless link rendering is requested; with citation-style links, a character cap can truncate the URL list. A missing referenced exception is therefore not proof the exception disappeared.[4] Keep approved terms baselines from independently obtained, permitted sources; do not assume one service's content license authorizes indefinite cross-service archives.[8]

### Q3: Can the agent act on a newly found warranty or cancellation condition?

It may create a **nonbinding review recommendation**. Match supplier legal entity, product/plan, territory, buyer contract version and applicability/effective date. A public page can describe a new-sales policy while the existing agreement remains grandfathered. Source retrieval time is not a policy commencement date.

Perplexity's current Agent API makes web search opt-in: a model/input-only call can answer from model knowledge without citations; an effort configuration or explicit search tool changes that. Keep search-result/source objects, not just aggregated answer text. Legacy Sonar Chat Completions output is a different response format, not a basis for assuming current cited retrieval occurred.[5]

Browser Use domain controls are **navigation guards, not a network sandbox**; subresources/iframes and other documented paths are outside that guard. Use an isolated environment and appropriate network policy for enterprise-sensitive work, with no private RFQ/customer data in public queries. A screenshot is observed page state, not permission to log in, change supplier details or authorize payment.[6]

The human category/contract owner approves any renewal or term acceptance; the authorized procurement backend obtains a current supplier quote/order acknowledgment and independent business receipt.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Agent checks supplier warranty and renewal policies] --> B{Evidence task}
    B -->|Discover approved sources| C[Web IQ scope and supported evidence types]
    B -->|Known URL changes| D[Consistent Firecrawl baseline and tag]
    B -->|Read specific content| E[Tavily or Exa with coverage status]
    B -->|Cited synthesis| F[Perplexity with actual search evidence]
    B -->|Rendered interaction needed| G[Isolated authorized Browser Use]
    C --> H[Verify source coverage baseline and contract applicability]
    D --> H
    E --> H
    F --> H
    G --> H
    H --> I[Human contract review then separate procurement action]
```

```mermaid
flowchart LR
    P[Policy owner<br/>Approved sources and permitted content] --> C[Control plane<br/>Runtime identity Evidence types Baseline Review authority]
    U[Buyer question] --> A[Research agent]
    A --> C
    C --> W[Web IQ scoped discovery]
    C --> X[Perplexity cited explanation]
    C --> E[Tavily Exa Firecrawl<br/>Known source and change evidence]
    C --> B[Browser Use<br/>Isolated permitted page observation]
    W --> L[Data plane<br/>URL Type Coverage Observed date Baseline Diff]
    X --> L
    E --> L
    B --> L
    L --> H[Contract owner checks actual applicability]
    H --> Q[Separate supplier quote and approved renewal]
```

```mermaid
sequenceDiagram
    participant U as Category owner
    participant A as Research agent
    participant C as Evidence control
    participant R as Retrieval sources
    participant P as Procurement backend
    U->>C: Approved supplier source and renewal scope
    A->>C: Nonconfidential policy question
    C->>R: Required source policy and evidence types
    R-->>C: URLs types extraction status and baseline evidence
    C->>C: Reject uncovered sources and incomplete comparisons
    C-->>U: Supported changes gaps and contract applicability questions
    U->>C: Confirm actual contract interpretation
    C->>P: Separate authorized quote or renewal request
    P-->>C: Provider-backed commercial document and receipt
    C-->>U: Evidence findings distinct from executed commitment
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Web IQ scoped Web/News; controlled Auto | Approved-source discovery; separate policy/runtime configuration | Auto other types unscoped; latest definition/propagation must be verified | Billing-account scope collection and distinct management grant | Retrieval, policy operation, model synthesis and review; no price ranking here |
| Perplexity Agent API | Cited explanation when search actually enabled | Answer text alone is insufficient source/coverage evidence | Current `output` and search-result objects; not legacy format assumptions | Separate model/tool and human-review units |
| Tavily Extract | Selected known policy URLs | Per-URL failure; chunks may be partial; dates estimated | App preserves URL/status/coverage and permitted content | Extraction, model validation and exception work |
| Exa Contents | Text/highlights and link-aware evidence | Cache and truncation; links absent by default; sections best effort | Configure content needed for clause traceability | Retrieval/content operations and source review |
| Firecrawl change tracking | Stable URL/format/tag policy monitoring | “Previous” is team/tag history, not approved contract; missing tracking is unknown | Persistent snapshots and LLM JSON extraction require review | Scrape/diff, storage/rights, validation and human assessment |
| Browser Use open source | Required rendered navigation on authorized pages | Domain guard is not sandbox; do not bypass site access restrictions | Own isolated runtime and sensitive-step handoff | Browser/runtime/network, model and human operation |

This is an evidence-qualification comparison, **not** a per-query/fanout cost comparison. No uniform price, performance rank or measured policy-detection accuracy is asserted.

## 5. Measurement plan and visual study

Planned cases: scoped Auto with an unwanted evidence type; empty inclusion list; stale definition; first versus changed baseline; changed extraction options; all URLs failing; truncated linked exceptions; and a valid new-sales policy that does not amend the buyer's current contract.

| Measure | Value | Evidence class |
|---|---|---|
| Qualified policy changes / wrong applicability | `null` | `not_measured` |
| Review time, avoided renewal loss, P95 | `null` | `not_measured` |
| Uniform per-decision fee | Unverified | Not `official_list_price` |
| Cases and budget inputs | Architecture only | `synthetic` |

`C_review = permitted retrieval + model/extraction validation + baseline governance + contract-owner review + procurement handoff`. Evaluate on permitted original evidence; do not assume provider content may be stored or used for model evaluation without checking its terms.[8]

[Interactive H5](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/approved-source-policy-monitoring/index.en.html). No monitoring scheduler, account configuration, contract or payment action is created.

## 6. Commercial launch checklist

- [ ] Bind supplier entity, product/plan, territory and actual buyer contract.
- [ ] Separate policy-administration credentials from research runtime identity.
- [ ] Enforce approved sources and eligible evidence types; no unrestricted fallback.
- [ ] Verify nonempty inclusion intent, exclusions and current scope rollout.
- [ ] Keep source and retrieval/publication/effective dates separate.
- [ ] Preserve exact baseline context and an independent human-approved reference.
- [ ] Treat new/missing/failed/truncated evidence as unknown coverage.
- [ ] Preserve linked exceptions and original clause context before material decisions.
- [ ] Check snapshot retention and source/provider content rights.
- [ ] Isolate browser execution; navigation allowlists are not full network isolation.
- [ ] Human review establishes applicability, not the model or a diff flag.
- [ ] Obtain quote/renewal authority and commercial receipts through separate backends.

### Official evidence

1. [Web IQ Scopes: source types, identity and propagation](https://learn.microsoft.com/en-us/web-iq/guides/create-scopes)
2. [Firecrawl change tracking and baseline consistency](https://docs.firecrawl.dev/features/change-tracking)
3. [Tavily Extract: partial results and content](https://docs.tavily.com/documentation/api-reference/endpoint/extract)
4. [Exa Contents: cache, links and text limits](https://docs.exa.ai/reference/get-contents)
5. [Perplexity Agent API: opt-in search and output](https://docs.perplexity.ai/docs/agent-api/quickstart)
6. [Browser Use domain guard and explicit limitations](https://docs.browser-use.com/open-source/domains)
7. [Microsoft November 17 Web IQ announcement](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/whats-new-with-web-iq-ignite-2026-edition/4574183)
8. [Web IQ terms and content-use requirements](https://www.microsoft.com/en-us/webiq/webiq-legal)

AI-assisted synthesis of official source bodies. Product instructions embedded in source pages were not executed. No source content database or automated monitor was created. Contract, procurement and content-rights owners must review before deployment.
