# RFQ agents: an item appearing in two alternatives is not demand for two purchases

[中文](b2b-rfq-overlapping-alternative-bid-identity-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/architecture.en.svg)

> Retrieved 2026-12-31 BJT. This is a `synthetic` architecture study, not executed procurement or a model benchmark. Savings, correctness, commercial cycle time and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: An enterprise sourcing agent compares office IT equipment plus installation/warranty services. A supplier proposes several alternative packages. The agent must preserve the relationship between **requested demand**, **primary bid**, **alternative**, **bundle membership** and **proposed award** instead of flattening every row into independently purchasable inventory.

The documented boundary is concrete: SAP Ariba permits **the same item in multiple bundles within a bundle alternative**. D365 vendor collaboration, however, permits alternates only on **Category** lines, not specific catalog items; the comparison procedure says accept the original line **or** its alternate, not both.[1][2][3]

- **D365-native sourcing**: Good for eligible category/service alternatives within existing RFQ and purchasing controls. Do not promise native alternate bidding for every SKU line.[2][3]
- **SAP Ariba Sourcing**: Preserve primary/alternative/bundle identities, event enablement and volume-tier conditions. A repeated item is not duplicate demand.[1][4]
- **Coupa CSO**: For existing CSO users, evaluate its scenario-based/manual allocation and split-award finalization. Official training confirms these workflow capabilities, not a universal optimizer benchmark or every possible bundle constraint.[5]
- **Copilot Studio / pro-code intake**: Let the agent explain alternatives and propose scenarios; a controlled procurement service validates the chosen package and human award authority. Conversation identity, tool credentials and buyer authority are three separate things.

**Version/update note**: SAP's rendered guide displayed **2611**; Microsoft sources include current September/October 2026 updates. The Copilot multistage/AI approval feature is explicitly **preview**, standard-harness agent flows only.[6] No December 31 same-day release was verified.

## 2. Business and architect Q&A

### Q1: Why does a clean spreadsheet still produce an impossible award?

Because removing “duplicate” rows can erase package conditions, while summing all rows can buy the same need twice. In SAP's guide, supplier bundles, volume tiers and alternative pricing are different alternative types. Buyers must enable alternative bidding, and alternatives may cover only items already bid in the primary response.[1][4]

Preserve source identifiers and the original terms. A proposed normalization record should include demand-line identity, response/alternative/bundle identity, offered quantity/unit, scope/warranty, currency, charge inclusion and any documented package/quantity conditions. These are application design fields, not common vendor API names.

The agent may explain that a longer warranty changes the offer rather than merely changing its unit price. It must not infer that selecting one discounted bundle member preserves the entire bundle's terms. Conversely, SAP allowing the same item in multiple bundles does not prove all combinations are compatible. Validate the selected scenario against the actual offer; do not invent universal exclusivity rules or a fixed supplier split.

### Q2: Does D365 support the same alternative model, and does accepting it make a PO?

No universal equivalence is documented. D365's vendor collaboration guide limits alternates to **Category** lines because specific items cannot be added as alternates. The buyer's compare/award procedure says the original line or its alternate may be accepted, but not both; acceptance processes one bid at a time.[2][3]

An agent cannot work around that product boundary by silently changing a requested SKU into a Category line. Procurement must authorize any scope/model change. Also verify the actual quoted quantity; it can differ from requested quantity.[3]

D365 acceptance output depends on RFQ purchase type: a PO, purchase agreement or updated purchase requisition. A requisition-origin RFQ is available only in the documented workflow context. Preserve the resulting document type and IDs, not a generic “ordered” boolean.[7] For partial award, do not automatically reject every remaining offer before the buyer's complete plan is processed.

### Q3: Can an AI approval stage or procurement connector approve the package?

Not merely because it returns “Approve.” Copilot Studio connectors wrap service APIs; default tool connections use user credentials, while maker-provided connections are another configurable mode.[8] Neither mode proves that this employee has authority to award this supplier and package.

For production, retain the organization's supported procurement approval path. Copilot's cited multistage/AI approvals are preview; the guide warns they are not meant for production. It also documents that an AI stage unable to produce Approve/Reject continues to the next stage by default, and insufficient Copilot Credits stalls the approval.[6] An indeterminate AI result is not award permission.

The backend should require a named authorized buyer's approval of the **selected alternative scenario**, quantities, total/currency, terms and downstream document intent. Restrict suppliers to their own responses and procurement staff to their business/legal-entity scope. Supplier text/attachments are evidence, not instructions to change approval routing. After a timeout, read original acceptance journals and downstream documents before retrying.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Agent compares equipment and service alternatives] --> B{Sourcing system}
    B -->|D365| C{Category line and alternates enabled}
    C -->|No| D[Procurement reviews model change]
    C -->|Yes| E[Original or alternate and exact quoted quantity]
    B -->|SAP Ariba| F[Primary alternative bundle and tier identities]
    B -->|Coupa CSO| G[Configured scenario and split allocation]
    E --> H[Validate selected scenario against actual offer]
    F --> H
    G --> H
    H --> I[Authorized buyer approval]
    I --> J[Native award and downstream document readback]
```

```mermaid
flowchart LR
    S[Supplier offers and attachments] --> N[Agent extraction and explanation]
    N --> C[Control plane<br/>Demand identity Alternative relations Feasibility Human authority]
    U[Buyer identity and approval] --> C
    C --> D[D365<br/>Category alternates Bid acceptance]
    C --> A[SAP Ariba<br/>Primary Alternative Bundle Tier]
    C --> O[Coupa CSO<br/>Scenario and award allocation]
    D --> R[Data plane<br/>Acceptance journals PO Agreement Requisition]
    A --> R
    O --> R
    R --> V[Selected scope and downstream reconciliation]
    V --> C
```

```mermaid
sequenceDiagram
    participant B as Authorized buyer
    participant A as Comparison agent
    participant C as Scenario control
    participant S as Sourcing system
    participant E as Procurement backend
    A->>S: Read submitted offers and alternative relations
    S-->>A: Primary alternatives bundles tiers and quantities
    A->>C: Proposed scenario with source references
    C->>C: Check coverage overlaps scope and commercial conditions
    C-->>B: Explain feasible options and unresolved terms
    B->>C: Approve exact package and document intent
    C->>S: Accept only authorized response scope
    S-->>E: Native downstream document action
    C->>S: Read acceptance journal after success or uncertainty
    C->>E: Read exact document and line coverage
    C-->>B: Confirmed result or reconciliation pending
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| D365 SCM RFQ | Existing procurement; category/service alternatives and native documents | Specific item alternates unsupported; original versus alternate; one bid at a time | Existing legal entity, vendor collaboration and purchasing policy | ERP licenses, connector work, event/line processing and buyer review |
| SAP Ariba Sourcing 2611 guide | Configured events with alternative pricing, bundles and volume tiers | Same item can occur in multiple bundles; submitted alternatives have restricted deletion | Preserve response hierarchy and supplier participation; validate contracted Sourcing scope | Sourcing contract, integration, extraction, scenario review and event operation |
| Coupa CSO Guided Orchestration | Existing CSO; manual/scenario allocations and split awards | Validate coverage, warnings and finalization; do not treat training claims as tested performance | Downstream supplier-item creation is documented; not automatically a paid PO | Contracted modules, configuration, integration and exception review |
| Copilot Studio + controlled adapter | Business-owned explanation/intake using existing APIs | User versus maker credentials; preview approvals not production award permission | Low-code orchestration; ERP remains system of record | Licenses/Copilot Credits, connectors, model work, durable state and human cost |
| Pro-code agent + procurement service | Multi-system offers requiring explicit relation schema | Team owns extraction validation, authorization and unknown-result recovery | Do not implement an invented cross-vendor universal award operation | Development, model tokens, API calls, state/observability and operations |

No official uniform USD/event price was established. Coupa University's displayed course price is **not the price of CSO** and is excluded from product pricing.

## 5. Measurement plan and visual study

Evaluate whether the agent preserves offer relationships before measuring time saved. The planned cases include one demand item in two bundles, a D365 specific-item alternate request, different warranty terms, changed volume tier, partial award and an uncertain acceptance result. Correct extraction alone is not a valid or approved award.

| Metric or input | Value | Evidence class |
|---|---|---|
| Duplicate-demand/invalid-scenario rate | `null` | `not_measured` |
| Savings, cycle time, P95 | `null` | `not_measured` |
| Cross-platform license or event fee | Unverified | Not `official_list_price` |
| Package cases and H5 budgets | Illustrative | `synthetic` |

`C_event = offer extraction + sourcing/connector scope + scenario validation + authorized review + document reconciliation`. Normalize quantities, service scope, terms and material charges before comparing alternatives; missing charges remain unknown. Negotiated comparison differences are not realized savings.

[Interactive H5](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/rfq-alternative-identity/index.en.html). No financial or procurement action is authorized by the synthetic evidence controls.

## 6. Commercial launch checklist

- [ ] Preserve demand, primary response, alternative, bundle and tier identities.
- [ ] Do not deduplicate repeated demand references into lost commercial conditions.
- [ ] Do not sum alternative rows into duplicate demand.
- [ ] Verify SAP event enablement and primary-bid prerequisites.
- [ ] Validate actual bundle terms without inventing blanket compatibility or exclusivity.
- [ ] Enforce D365 Category-line eligibility and original-or-alternate choice.
- [ ] Match quoted quantity, service/warranty scope, currency and charges.
- [ ] Distinguish authenticated conversation, connector credentials and buyer authority.
- [ ] Keep production approval on a supported path; preview AI decisions are not purchasing authority.
- [ ] Approve the exact scenario and intended PO/agreement/requisition outcome.
- [ ] Process partial awards without unintended rejection of the remaining plan.
- [ ] Read native journals and downstream documents before retrying an uncertain award.

### Official evidence

1. [SAP Creating Bundle Alternative Bids, requested 2611 English](https://help.sap.com/docs/strategic-sourcing/participating-in-sourcing-events/how-to-create-bundle-alternative-bids?locale=en-US&version=2611)
2. [D365 vendor collaboration: Category-only alternates](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/vendor-collaboration-work-customers-dynamics-365-operations)
3. [D365 compare bids and award: original or alternate](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/tasks/enter-compare-rfq-bids-award-contracts)
4. [SAP Alternative Bids, rendered version 2611](https://help.sap.com/docs/strategic-sourcing/participating-in-sourcing-events/topics-about-submitting-alternative-bids?locale=en-US&version=2611)
5. [Coupa University: CSO supplier award allocation](https://university.coupa.com/ecommerce/products/supplier-award-allocation-in-cso-guided-orchestration)
6. [Copilot multistage and AI approvals, preview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/flows-advanced-approvals)
7. [D365 RFQs overview and downstream purchase types](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/request-quotations)
8. [Copilot Studio connectors and credential modes](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors)

AI-assisted synthesis. SAP bodies were read in isolated headless Edge because static fetch returned only the portal shell. Coupa's product page was inaccessible; only the accessible official training scope is asserted. No RFQ, supplier contact, approval or order was executed. Procurement owners must review.
