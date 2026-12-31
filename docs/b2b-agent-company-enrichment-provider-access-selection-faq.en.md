# Company-enrichment Agent: one data-platform key is not access to a customer's CRM

[中文](b2b-agent-company-enrichment-provider-access-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no enrichment, people lookup, terms acceptance or CRM change. KPIs: `null / not_measured`.

## 1. Executive selection

**Case:** procurement operations refreshes supplier industry, headquarters country and company hierarchy. The Agent proposes field differences; data access does not authorize CRM, bank-detail or payer changes.

- **Firecrawl Alexandria** calls data providers. Its docs explicitly say it **does not sign into users' own apps or act inside them**. Team access/balance is not CRM authority.[1]
- **Direct Apollo enrichment** offers endpoint-specific API-key access and `organizations_enrich` OAuth scope, matching domains/websites/LinkedIn URLs with names as support. Company-only enrichment does not need a master key or contact/sequence writes.[2]
- **Exa Companies & People Search** discovers mixed company/profile/hiring sources. Structured multi-source output uses a separate Agent task; neither means CRM records changed.[3]

Choose **company-only reads, reviewed provider contracts, sourced differences and separately approved internal writes**. No people/email/phone harvesting; company profiles do not establish supplier qualification, legal contracting party or billing-parent authority.

**Date/eligibility:** Apollo marks its source updated December1,2026; the Alexandria company directory December16.[2][4] Documentation maintenance is not a same-day launch or enabled-team proof. No January1 release or live tenant/API execution was verified.

## 2. Business and architect questions

### Q1: Why can ordinary scraping work while Alexandria remains unavailable?

Alexandria needs an enabled Firecrawl team; keyless MCP sessions exclude it. Tool discovery, contract inspection and execution differ. Some provider/options need plans or accepted third-party terms. An org admin reviews required terms; the Agent never accepts automatically.[1][5]

The same `/scrape` name does not always mean URL reading. Alexandria executes provider/capability calls and cannot mix ordinary URL/formats options. `domainTools` contract matches are discovery, not execution, eligibility or business authority.[5]

Use approved company domains, not private RFQs, bank/account data or personal contacts. On403, do not switch teams, disable protections or waterfall to an unapproved provider merely to finish.

### Q2: Are Apollo through Alexandria and direct Apollo identical permission/response contracts?

No. The Alexandria company tool documents domain matching, not_found misses and nullable optional/bulk records. Inspect its contract and individual errors, not only outer HTTP success.[1][6]

Direct Apollo uses its endpoint/OAuth authorization and account eligibility; free accounts require work-email registration and may face additional conditions. Records can contain estimated employee counts and Apollo parent/subsidiary IDs, not government registration IDs or merchant invoice/payment-owner references.[2]

Catalog quality percentages are not independently reproduced here. Miss/null is not nonexistent supplier or zero employees. Preserve provider, matching basis and timing; escalate conflicts instead of merging same-name companies automatically.

### Q3: How should suggestions reach CRM?

Expose only approved company-read tools. Keep CRM-write identity separate and record old/proposed value, source/time and uncertainty. Authorized operations staff approve specific fields. Data licensing does not authorize new terms, republication or financial updates.

Alexandria also has owner-team listing-management capabilities. Runtime research must not expose listing administration or its sensitive code.[7] Tool names containing read, unified endpoints and “no separate key” do not determine the safe scope.

For actual CRM changes, verify tenant/company/record version and allowed fields, then read the native receipt. Company hierarchy, supplier readiness, signing and payment follow independent approval. Profiles/schema-valid tables confer none of these rights.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Refresh supplier company data] --> B{Discovery or known-domain enrichment}
 B -->|Discovery| E[Exa source candidates and verification]
 B -->|Enrichment| C[Approved provider contract and terms]
 C --> D{Team scope plan and data permitted}
 D -->|Unknown or missing| H[Human or administrator]
 D -->|Satisfied| F[Company fields with misses/nulls]
 E --> G[Company match and field differences]
 F --> G
 G --> I[Approved internal CRM write and receipt]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 T[Enterprise data scope and provider terms] --> A[Agent field differences]
 A --> H[Operations approval]
 end
 subgraph DP[Data plane]
 F[Approved Alexandria company tool]
 P[Direct Apollo company read]
 E[Exa company-source discovery]
 C[Native internal CRM record]
 end
 F --> A
 P --> A
 E --> A
 H --> C --> R[Change receipt and audit]
```

```mermaid
sequenceDiagram
 participant A as Company-data Agent
 participant D as Licensed provider
 participant O as Operations owner
 participant C as Internal CRM
 A->>A: Verify domain terms contract and read scope
 A->>D: Approved company-only query
 D-->>A: Fields sources errors or misses
 A->>O: Old/proposed values and matching uncertainty
 O-->>A: Approve specific record fields
 A->>C: Separately authorized supported write
 C-->>O: Actual record receipt
```

## 4. Selection matrix and TCO

| Path | Fit/integration | Reliability/boundary | Ownership/ecosystem | TCO units |
|---|---|---|---|---|
| Alexandria Apollo company tools | Enabled-team provider access; medium | Contract/terms, item errors/nulls; no CRM login | Firecrawl team/provider terms; separate internal writes | Executions, matching cases, review/retention; no credit conversion |
| Direct Apollo | Existing endpoint-scoped integration; medium | Domain matching/estimated fields; no complete company/region guarantee | Enterprise API key/OAuth; read differs from CRM action | Licenses, calls/records, adapter operations |
| Exa Search/Agent | Company discovery/research/structured proposals; medium-high | Mixed sources; schema-valid is not true/approved CRM data | Separate Search/Agent and citation/data rights | Research tasks, source checks, review/storage |
| Internal CRM | Final record repair; medium-high | Tenant/record/field permission and actual readback | Enterprise business owner; no inherited finance/procurement rights | Changes, audit and operations |

Do not equate providers' credits or convert them to USD without evidence; no fanout-billing comparison. `official_list_price=null`; no measured hit rate, quality, latency or savings.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/company-enrichment-provider-access/architecture.en.svg)

Synthetic cases cover disabled team, pending terms, discovery-only contracts, per-item failure, not_found, nullable estimates, names across domains and provider-parent/CRM conflicts. Verify routing/approval only, without external execution or internal writes.

A separately authorized pilot could measure company mismatches, missing/conflicting fields, review time and actual CRM differences. Current values/denominators, rates, latency and savings are `null / not_measured`. The `volume * (primary + operations)` budget is not provider billing; checkboxes accept no terms and grant no CRM rights.

## 6. Launch checklist and official evidence

- [ ] Limit approved domains/company fields; no personal enrichment or private financial data.
- [ ] Inspect actual provider/capability/inputs/response; discovery is not execution.
- [ ] Verify team/plan/terms/data protections; no autonomous acceptance or source switching.
- [ ] Preserve provenance, matching, estimated/null/miss/errors; no quality claims as measurement.
- [ ] Separate runtime read, listing management and CRM writes; protect keys/codes.
- [ ] Approve specific records/fields and read receipts; no automatic payment/supplier-right changes.
- [ ] Review licensing/data rights and pilots separately; no business/financial writes here.

Official bodies retrieved 2027-01-01 BJT:

1. [Alexandria data-provider versus user-app boundary](https://docs.firecrawl.dev/features/alexandria)
2. [Apollo direct company scope and fields](https://docs.apollo.io/reference/organization-enrichment)
3. [Exa Companies & People discovery versus Agent](https://docs.exa.ai/docs/search/data/companies-people)
4. [Alexandria company directory, December16 update](https://alexandria.firecrawl.dev/categories/company)
5. [Firecrawl provider/terms errors and domainTools contract](https://docs.firecrawl.dev/api-reference/endpoint/scrape)
6. [Alexandria Apollo company misses and optional fields](https://alexandria.firecrawl.dev/providers/apollo)
7. [Listing management as a separate owner control plane](https://docs.firecrawl.dev/features/alexandria-listing)

AI-assisted research, `synthetic`, `independently_reproduced=false`. Not verified provider quality, company identity, procurement eligibility or CRM changes.
