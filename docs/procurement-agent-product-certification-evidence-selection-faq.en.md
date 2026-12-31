# Procurement agents: an EPEAT tier or ENERGY STAR brand claim is not an approved purchasable SKU

[中文](procurement-agent-product-certification-evidence-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no supplier was qualified, product certified, RFQ/PO created or payment made. No purchasable model or environmental/cost saving was independently verified.

## 1. Executive selection conclusions

**Business scenario**: An employee asks a procurement agent to shortlist office laptops meeting the company's sustainability policy, then request an approved supplier quote. The agent must connect policy, official product evidence and the actual merchant configuration—not substitute a brand logo for qualification.

- **EPEAT Registry** identifies product category, country of use and tier; active products currently meet criteria. During transition, **EPEAT 1.0 and 2.0 coexist**, so “Gold” alone does not establish a criteria version.[1][2]
- A retrieved **archived EPEAT notebook record** explicitly excludes configurations that are not ENERGY STAR qualified and warns that its unique-identifier list may be incomplete. Family-name similarity or missing one UPC is not sufficient proof either way.[3]
- **ENERGY STAR** requires certification of product models before labeling. Certified/currently-available status and production/configuration changes matter; a participating brand is not a blanket certificate for every unit.[4][5]

Use the registries as complementary evidence services, a supplier catalog/quote for exact purchasable configuration and commercial conditions, and the original procurement system for approval/order authority.

**Dated qualification**: GEC's **December 10, 2025** launch announcement sets the EPEAT 2.0 transition; current Finder text says EPEAT 1.0 products remain visible until **July 1, 2027**. The official computer partner page identifies **ENERGY STAR Computers v9.0**.[2][4][6] No January 1 new standard, verified live SKU availability or model-performance benchmark was established.

## 2. Business and architect Q&A

### Q1: Can the agent simply require EPEAT Gold and rank by the lowest price?

First read what the buyer's policy actually specifies: category, country of use, minimum tier, accepted criteria version and treatment of current versus historical registration. The agent does not get to rewrite that policy.[1][2]

EPEAT's transition means a tier and a criteria version are different fields. Do not silently normalize 1.0 Gold and 2.0 Gold into an identical record, or invent a universal ordering between different version/tier combinations. Conversely, do not label every 1.0 product invalid on January 1 when the official transition still permits visibility.[2][6]

The Registry's published daily-update statement is not current supplier inventory or a guaranteed revocation-propagation SLA. Record source and retrieval date, then revalidate the evidence needed by the actual procurement decision.[2]

### Q2: Does a model-family match prove that the supplier's configuration is certified?

No. The retrieved archived notebook example contains a configuration exception and explicitly says not all unique product identifiers may be listed.[3] A fuzzy family-name match is only a candidate, while absence of a particular UPC requires authoritative clarification rather than an invented rejection.

The archived record is used here **only to demonstrate evidence structure**, not as a current qualified purchase recommendation. Whether historical stock is acceptable depends on the company's documented buying policy and actual product evidence; do not convert archived into active.

ENERGY STAR's label guidance requires model certification before marketing, accurate availability information and notification of certification bodies for relevant model changes. Its computer partner page points to the current specification and recognized certification process.[4][5] Manufacturer participation, a marketing page and a merchant catalog description serve different roles.

Preserve manufacturer model/configuration identifiers and their official coverage, approved country/market scope and supplier SKU mapping. Where coverage is unresolved, keep `unknown` and ask the buyer/supplier for verifiable evidence; do not let an agent issue a certificate.

### Q3: How should official evidence lead to an actual purchase?

The employee identity determines which company policy, budget and approved suppliers apply. The research tool reads permitted public evidence; it does not hold a supplier-onboarding or spending mandate.

The agent proposes a shortlist with evidence/version/status and unresolved matches. The supplier quote then establishes the actual configuration, price, currency, warranty/service, availability and delivery terms. Certification does not establish any of those commercial facts.

Only the authorized purchasing workflow creates/releases an RFQ or PO after required human/financial approval. Read the actual supplier order acknowledgment, delivered configuration and invoice separately. A certified family record does not authorize an unapproved substitute SKU when stock changes.

EPEAT describes its public online Registry as free, while manufacturer participation has separate fees. We did not verify commercial automation/API rights or a universal data-access price.[1] Public-page access must not be relabeled as an included enterprise connector or zero-cost purchasing workflow.

## 3. Decision and sourcing architecture

```mermaid
flowchart TD
    A[Agent asked for policy-qualified office laptops] --> B[Company policy country criteria version tier and budget]
    B --> C[Official registry evidence for actual model coverage]
    C --> D{Coverage status and configuration resolved}
    D -->|No| E[Keep unknown and obtain authoritative clarification]
    D -->|Yes| F[Map supplier SKU and obtain actual quote]
    F --> G[Verify configuration price availability service and delivery]
    G --> H[Buyer and purchasing approval]
    H --> I[Native RFQ/PO and supplier acknowledgment]
    I --> J[Delivered configuration invoice and funds separately]
```

```mermaid
flowchart LR
    U[Employee request] --> A[Procurement research agent]
    A --> C[Control plane<br/>Company Policy Country Budget Approved supplier]
    C --> E[EPEAT Registry<br/>Version Tier Status Model/country coverage]
    C --> S[ENERGY STAR evidence<br/>Model certification and configuration]
    E --> M[Proposed product-to-supplier mapping]
    S --> M
    M --> Q[Supplier catalog and commercial quote]
    Q --> H[Authorized purchasing approval]
    H --> O[Procurement data plane<br/>RFQ PO Supplier acknowledgment]
    O --> R[Receipt Configuration Invoice Payment]
```

```mermaid
sequenceDiagram
    participant U as Employee
    participant A as Procurement agent
    participant R as Official evidence
    participant S as Approved supplier
    participant P as Purchasing owner
    U->>A: Find laptops matching company policy
    A->>R: Read actual model version status and coverage
    R-->>A: Evidence or unresolved configuration
    A->>S: Request quote for exact approved candidate scope
    S-->>A: Configuration price delivery and service terms
    A->>P: Shortlist evidence gaps and commercial proposal
    P-->>A: Approve exact purchase or request clarification
    P->>S: Authorized native RFQ/PO
    S-->>P: Actual acknowledgment and delivered configuration
    A-->>U: Evidence-qualified result, not assumed certification or payment
```

## 4. Evidence/platform selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| EPEAT official Registry | Policy criteria/version/tier/country evidence | Transition, archived state and configuration exceptions | GEC product registration; not seller inventory/order system | Public Registry described free; automation rights/fees unverified; matching/refresh work |
| ENERGY STAR official model evidence | Energy-efficiency model certification | Brand participation differs from certified units/current availability | Official specification/certification and Product Finder | Data-access terms unverified; model coverage/review work |
| Approved supplier PIM/catalog + quote | Exact purchasable configuration and commercial offer | Supplier description is not independent certification | Buyer-approved supplier, actual SKU/quote and service terms | Catalog integration, quote review, warranty/delivery and exceptions |
| Agent + native procurement adapter | Evidence-based shortlist through approved buying | Team owns policy binding, unresolved matches and change reapproval | Proposed architecture, not a verified packaged registry-to-ERP connector | Models, mapping/evidence storage, purchasing approvals and receipts |

These are complementary layers, not interchangeable ecolabels or checkout providers. No uniform `official_list_price`, purchase saving or energy-cost forecast was verified.

## 5. Measurement plan and visual study

Planned cases: same tier/different EPEAT versions; current versus archived; excluded configuration; incomplete identifier coverage; participating brand without model evidence; changed supplier SKU; country-of-use mismatch; and price/availability missing.

| Measure | Value | Evidence class |
|---|---|---|
| Correct model/configuration/version evidence mapping | `null` | `not_measured` |
| Approved purchases, substitutions and P95 | `null` | `not_measured` |
| Uniform registry-automation or sourcing fee | Unverified | Not `official_list_price` |
| Policy/quote cases and budgets | Architectural | `synthetic` |

`C_sourcing = model/research + official evidence/mapping + supplier quote + approval + delivered-configuration/invoice reconciliation`. General ecolabel impact estimates are not this buyer's measured savings.

[Interactive H5](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/procurement-product-certification-evidence/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind employee/company policy, budget and approved supplier.
- [ ] Specify category, country, tier and accepted criteria version.
- [ ] Preserve EPEAT 1.0/2.0 transition and actual status.
- [ ] Do not relabel an archived example as currently qualified.
- [ ] Match actual configuration and official identifier coverage.
- [ ] Missing identifier remains unresolved, not automatically rejected.
- [ ] Separate brand participation from product-model certification.
- [ ] Verify data/automation terms rather than assume a free API.
- [ ] Obtain actual SKU, price, availability, service and delivery quote.
- [ ] No unapproved supplier or substitute from a registry match.
- [ ] Approve actual RFQ/PO scope through the original system.
- [ ] Read supplier acknowledgment, delivered goods, invoice and funds separately.

### Official evidence

1. [EPEAT program, active products, country filters and participation](https://www.epeat.net/about-epeat)
2. [EPEAT Finder transition/version and daily-update statement](https://www.epeat.net/product-finder)
3. [Archived notebook record with configuration and identifier caveats](https://www.epeat.net/product-details/75fe3d85a87b489c94dad0669f6bdb50)
4. [ENERGY STAR computer v9.0 and certification process](https://www.energystar.gov/products/computers/partners)
5. [ENERGY STAR model labeling, availability and changes](https://www.energystar.gov/partner-resources/products_partner_resources/brand-owner/associating-label-products)
6. [GEC December 10, 2025 EPEAT 2.0 transition announcement](https://globalelectronicscouncil.org/de/news/gec-launches-epeat-2-0-2/)

AI-assisted synthesis. Dynamic Finder pages were not treated as proof of individual current inventory. No recommendation, certification, environmental benchmark or procurement transaction was independently executed.
