# B2B supplier discovery: Exa Websets, Tavily Research or Firecrawl Search?

**Language**: English | [中文](b2b-supplier-discovery-websets-research-selection-faq.md)  
**Shift**: December21,2026 · Round8  
[H5](../reports/2026-12-21-commerce-selection/supplier-discovery/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/supplier-discovery/index.en.html)

## ① 📌 Conclusions

**Choose entity discovery for maintained company lists, cited research for procurement questions, and search plus extraction for controlled page-to-field processing. None creates an approved supplier master automatically.**

Example: discover Shopify implementation firms with public cross-border retail delivery evidence. This differs from product price/inventory grounding.

| Requirement | Preferred path | Acceptance object |
|---|---|---|
| Company discovery/enrichment/monitoring | Exa Websets | Distinct entities, criterion evidence, missing fields, async results |
| Explain sourcing markets/delivery models | Tavily Research | Cited report or structured output, with source checks |
| Own URL selection and parsing | Firecrawl Search + scrape | Source groups, page status, schema and field evidence |
| Existing approved supplier catalog | Enterprise API first | Authorized supplier/contracts; no private-site scraping |

Rates below are official units; actual accuracy, completeness, latency and procurement conversion remain `not_measured`.

## ② 🎯 Q&A

### Q1: Is returning32 of50 requested suppliers a failure?

Exa explicitly defines `count` as a target, not a guarantee. A Webset separates search, criteria verification, enrichment and asynchronous delivery, with monitors for refresh.[S1] Never invent18 suppliers or silently relax legal-entity/retail-case requirements to fill a list.

Distinguish “no public evidence” from “confirmed mismatch.” Keep unknowns and ask procurement to approve relaxed criteria; difficult attributes may be enrichment fields instead. Web matching is not corporate registration, sanctions screening, contracting qualification or bank-account verification.

### Q2: Does Tavily schema output equal Websets? Is include_domains a strict allowlist?

Research supports `output_schema`; it is not text-only. Track request IDs through pending/in_progress/completed/failed. Completed content may be text or structured data, with sources and optional usage.[S3][S4]

But Research defines `include_domains` as a **soft preference**, so other domains may appear. `exclude_domains` is the hard blocklist for those domains/subdomains.[S4] Validate output sources separately; parameter names and prompts do not establish hard source confinement.

A schema-shaped research answer is not the same product contract as a persistent entity container with verification, enrichment and monitors. Choose the downstream data model, not just “both return JSON.”

### Q3: Is one Firecrawl Search plus JSON cheap enough to send RFQs automatically?

Search can return URLs or retrieve pages with `scrapeOptions`. Results are grouped by source type; multiple sources each get their own limit.[S5] One URL is not one legal entity: resolve domains, brands, groups/local entities and field-level provenance.

Official billing is2 credits per10 search results, plus normal scrape1/page and JSON LLM extraction another4/page. PDF/ZDR/options and provider-routed URLs can add or change costs.[S6] Search, deduplicate and select evidence pages before full extraction; savings are not measured here.

Discovery grants no contact, onboarding or purchasing authority. RFQ recipients/payload/channel require authorization. Supplier onboarding, banking, POs and payments remain separate enterprise processes. The H5 Microsoft icon represents only the downstream reference procurement ERP.

## ③ 🧭 Architecture

Choose an entity list versus a research answer.

```mermaid
flowchart TD
    A["Supplier discovery"] --> B{"Authorized catalog exists?"}
    B -->|Yes| C["Enterprise supplier API/master"]
    B -->|No| D{"Output needed"}
    D -->|Entity list/monitoring| E["Exa Websets"]
    D -->|Research/schema explanation| F["Tavily Research"]
    D -->|Controlled pages to fields| G["Firecrawl Search + scrape"]
    E --> H["Evidence/entity/unknown/budget checks"]
    F --> H
    G --> H
    H --> I["Candidates, not approved suppliers"]
```

Keep external discovery apart from enterprise supplier masters.

```mermaid
flowchart LR
    Q["Public requirements/approved budget"] --> J["Async tasks and usage ledger"]
    J --> W["Websets / Research / Search-scrape"]
    W --> E["URL/status/time/field evidence"]
    E --> D["Entity resolution/conflicts/unknowns"]
    D --> R["Procurement candidate review"]
    R --> M["Separate onboarding/master workflow"]
    M --> F["Authorized RFQ/procurement ERP"]
    F --> P["Separate PO/payment authority"]
```

201/202 responses establish task state, not successful research or purchasing approval.

```mermaid
sequenceDiagram
    participant Buyer
    participant Agent
    participant Job as Research service
    participant Review as Evidence acceptance
    participant ERP
    Buyer->>Agent: Scope/budget/contact authorization
    Agent->>Job: Public criteria/schema/budget policy
    Job-->>Agent: Task or Webset ID
    Job-->>Agent: Partial/final results and usage
    Agent->>Review: Entities/field sources/unknowns/domain boundary
    alt Too few or conflicting criteria
        Review-->>Buyer: Actual count and unresolved criteria
    else Research acceptance passed
        Review-->>Buyer: Candidate list, not approved vendors
        Buyer->>ERP: Separate onboarding or RFQ approval
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration/structure | Evidence/governance | Current official billing unit |
|---|---|---|---|---|
| Exa Websets | Entity lists/enrichment/monitoring | Async container/criteria/webhooks | Count not guaranteed; web verification not KYB; legacy plans differ | `official_list_price`: $0.10/ACU + $5/1000 internal searches |
| Tavily Research | Explained sourcing research | mini/pro/auto/schema/task state | Include domains is soft; check sources/failure | `official_list_price`: mini4–110/pro15–250 credits/request; PayGo$0.008/credit |
| Tavily Search/Extract | Own evidence pipeline | Search depth and successful URL extraction | Own entity resolution/cache/audit | `official_list_price`: basic search1/advanced2 credits; extraction extra |
| Firecrawl Search/scrape | Controlled pages to fields | Source groups/scrape/schema | Page status/provider routing/options | `official_list_price`:2 credits/10 search results + scrape; JSON+4/page |
| Enterprise supplier API | Approved suppliers | Enterprise identity/roles/ERP models | Private pricing/qualification remain permissioned | Actual connector/platform/maintenance contract |

Not a like-for-like cost ranking: internal searches, research tasks, pages, entities and credits are different denominators. Verified December22 BJT; taxes, discounts, integration and review excluded.[S1–S6]

## ⑤ 🧪 Reproducible budget illustrations and seven cards

No paid calls were made.

| Workload/rate | Arithmetic | Exclusions |
|---|---|---|
| Exa official example:3 ACU/250 internal searches | 3×$0.10+250×$0.005=$1.55 | No guaranteed supplier count or fixed match price |
| Tavily1000 basic Search calls, PayGo | 1000 credits×$0.008=$8 | Free tiers/discounts/Extract/Research/own LLM |
| Firecrawl1000 searches,10 ordinary URLs each, all successfully scraped | 2000 search+10000 scrape=12000 credits | Not12000 dollars; no other options/provider routing |
| Same Firecrawl workload with JSON/page | 12000+10000×4=52000 credits | Plan dollars not converted; entity count unknown |

Exa's example is vendor illustrative arithmetic; other workloads are `synthetic`, with `official_list_price` units.[S2][S3][S6] These are not four measurements of equivalent tasks.

```text
Plan: namesakes/group versus entity/missing evidence/short lists/duplicates/failures/budget
Cost denominator: accepted distinct candidates; never coerce unknowns to zero
TCO = service usage + own model/storage/orchestration + review + onboarding/compliance/RFQ
Actual entity accuracy, completion time, conversion and payment success: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/supplier-discovery/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/supplier-discovery/index.en.html) explain architecture selection, not probability/latency/quality rankings.

**Daily watch**: Current Exa docs distinguish usage-based from legacy Websets billing. Firecrawl's billing docs state legacy `/extract` was removed from free plans on December10,2026; migrate against the actual plan, not old tutorials.[S2][S6] This is current capability verification, not a claimed December21 launch or independent breakthrough measurement.

## ⑥ 🛠️ Launch checklist

- [ ] Define candidate entities, not page count; separate brands/groups/entities.
- [ ] Use public requirements only, not private pricing/customer lists/personal data.
- [ ] Attach source/time/unknown status to critical fields.
- [ ] Distinguish mismatch from insufficient evidence; never invent missing suppliers.
- [ ] Do not treat include_domains soft preferences as strict compliance allowlists.
- [ ] External content cannot grant tools or alter budgets.
- [ ] Deduplicate tasks/events; pending/failed is not completed.
- [ ] Budget actual plan/version/options and total workload.
- [ ] Test source groups, per-source limits and JSON/PDF modifiers.
- [ ] Expose errors/blocks/empty results; no blind repeated crawling.
- [ ] Separate onboarding/sanctions/contract qualification.
- [ ] Authorize RFQ recipients/content/channel; no automatic marketing email.
- [ ] Never create bank accounts, POs or payments from a discovered list.
- [ ] Authorize paid/production trials separately; none executed.

**Official sources, accessed December22 BJT**

- [S1 Exa Websets](https://exa.ai/docs/websets/quickstart)
- [S2 Websets billing/examples/legacy](https://exa.ai/docs/websets/pricing.md)
- [S3 Tavily pricing](https://docs.tavily.com/documentation/api-credits)
- [S4 Create Research](https://docs.tavily.com/documentation/api-reference/endpoint/research); [status/usage](https://docs.tavily.com/documentation/api-reference/endpoint/research-get)
- [S5 Firecrawl Search](https://docs.firecrawl.dev/features/search)
- [S6 Firecrawl billing](https://docs.firecrawl.dev/billing)

AI-assisted research; vendor quality claims are not independently reproduced.
