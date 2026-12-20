# Approved enterprise quotes to orders: price authority and CRM–ERP Saga selection

**Language**: English | [中文](enterprise-approved-quote-to-order-saga-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 8  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/quote-order/index.en.html)  
**Evidence**: Official sources and `synthetic` sales cases; conversion, cost and production latency are `not_measured`.

## ① 📌 Selection conclusions

**Customers approve complete commercial terms, not a CRM won label.** Before converting a quote, verify price authority, legal entity, currency, tax, fulfillment and payment terms.

- **Dynamics Sales + SCM**: Reuse dual-write and quotation ownership; establish whether SCM price master is enabled.[S1][S2]
- **Existing Salesforce CPQ + ERP**: Preserve primary-quote and order lifecycles; align final ERP pricing and fulfillment. Draft/Activated is not collection success.[S3]
- **SAP**: Distinguish order simulation, actual orders and follow-up documents. Simulation of pricing, availability or credit does not create an order.[S4]
- **Heterogeneous CRM/ERP**: Copilot Studio can provide the employee entry point; custom services own operation ledgers, approvals and compensation.

**Capability watch**: Current Dynamics documentation, updated September 1, 2026, describes origin, ownership and optional SCM price master. Status fields can have different meanings across systems.[S2] No same-day release or performance benefit is claimed.

## ② 🎯 Business and architect Q&A

### Q1: Why not calculate prices independently and take the lower value?

Contract discounts, quantity tiers, taxes, shipping and services can make algorithms non-equivalent. The lowest value can breach contractual or margin policy. Define one final authority, then synchronize its results.

The improved Dynamics approach can make SCM the price master, with related calculations removed from Sales, subject to configuration and version.[S1] Existing discount/rounding mappings have defined semantics. A model cannot repair differences by choosing a number; policy evaluates final quote, acceptance and order discrepancies.

### Q2: Why revalidate after a quote was approved?

Tax, fulfillment, credit, product eligibility and price versions can change. Preserve accepted terms and version; material ERP changes require policy-defined reapproval or human review.

Salesforce CPQ guidelines describe orders from a primary quote, initial Draft status, activation locks and price-calculation completion requirements.[S3] None means the customer paid. Dynamics Ownership controls lifecycle actions; Origin records creation history, not current authority.[S2]

### Q3: Should an ERP timeout create another order or undo the CRM won state?

Neither is a default. Read by original operation ID and external correlation key. Retry only when nonexistence and safe repetition are established; unknown outcomes do not create a new purchase intent.

Compensation depends on stage: draft modification differs from activated, fulfilled or invoiced changes. Prepayment and invoice terms have different money paths. Preserve CRM, ERP and PSP outcomes independently rather than hiding partial completion behind one success flag.

## ③ 🧭 Visual architecture

Identify price and lifecycle authority first.

```mermaid
flowchart TD
    A["Approved quote conversion"] --> B{"Native CRM–ERP integration?"}
    B -->|Dynamics| C["Verify ownership and SCM price master"]
    B -->|Salesforce / SAP| D["Verify CPQ/ERP authority and mapping"]
    B -->|None| E["Custom operation ledger and adapters"]
    C --> F["Revalidate final ERP commercial terms"]
    D --> F
    E --> F
    F --> G{"Still matches accepted version?"}
    G -->|No| H["Reapprove or escalate"]
    G -->|Yes| I["Idempotent order and readback"]
```

Simulation and actual orders require different evidence.

```mermaid
flowchart LR
    C["CRM quote and customer acceptance"] --> A["Structured conversion proposal"]
    A --> Q["ERP price/eligibility simulation"]
    Q --> P["Accepted-version and terms gate"]
    P --> S["Durable order Saga"]
    S --> O["Actual ERP order"]
    S --> F["Prepayment PSP or receivables"]
    O --> R["Order/invoice/money reconciliation"]
    F --> R
    R --> C
```

Unknown creation keeps the original intent.

```mermaid
sequenceDiagram
    actor Buyer as Enterprise customer
    participant CRM
    participant Gate as Conversion service
    participant ERP
    Buyer->>CRM: Accept a quote version
    CRM->>Gate: Current quote and acceptance evidence
    Gate->>ERP: Final terms and eligibility check
    ERP-->>Gate: Price, currency, tax and payment terms
    alt Material change
        Gate-->>Buyer: Reapproval required
    else Terms satisfied
        Gate->>ERP: Idempotent creation of same operation
        alt Unknown response
            Gate->>ERP: Read original correlation key
            Gate-->>CRM: Explicit processing state
        else Confirmed creation
            Gate-->>CRM: ERP order ID and actual status
        end
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration effort | Risk/state boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Dynamics dual-write | Existing Sales + SCM | Configuration, maps, versions and governance | Ownership, enabled pricing authority and separate statuses | Dynamics pair | License/project agreement, unverified |
| Salesforce CPQ + ERP | Existing CPQ sales | ERP/lifecycle adaptation | Primary quote, activation and completed calculations; not payment | Specific CPQ deployment, not all Revenue Cloud products | Contract/integration, `not_measured` |
| SAP quote/follow-up order | Existing SAP sales/ERP | Native integration and eligibility | Simulation does not persist an order; actual order permissions remain | Product/version specific | Licenses and project agreement, unverified |
| Copilot Studio + connectors | Internal sales assistance | Relatively lower; identity/governance | Governed conversion request, not ERP pricing replacement | Supported connectors | License + flows + review, `not_measured` |
| Foundry + custom code | Heterogeneous systems and compensation | Higher; ledgers and operations | Version approval, idempotency/readback and stage-specific recovery | Custom ERP / CRM / PSP | Models + tools + operations, `not_measured` |

These are responsibility models, not claims of automatic cross-system ACID or universal payment support.

## ⑤ 🧪 Conversion, cost and seven cards

```text
Valid quote-to-order conversion = confirmed qualifying ERP orders / eligible accepted quotes
Cost per valid order = all conversion service cost / valid orders
Conversion cost = models + connectors/APIs + review + operations + compensation
Measure quotes, invoices and collections separately; CRM wins are not payments
Incomplete records or denominator: not_measured, never default zero
```

Preregister quote/account groups with fixed pricing and product scope. Retain abandonments, credit declines, timeouts and escalations. Measure price differences, duplicate orders, order acceptance and collections—not merely successful API responses.

The [seven cards](../reports/2026-12-20-commerce-selection/quote-order/index.en.html) define planned price-authority, accepted-version and terminal-order checks.

## ⑥ 🛠️ Launch checklist

- [ ] Define quote, price-calculation and actual-order authority.
- [ ] Separate Origin, Ownership and system-specific Status.
- [ ] Bind acceptance to a version and complete terms.
- [ ] Revalidate tax, entity, currency, fulfillment and credit.
- [ ] Simulation is not order or inventory-reservation evidence.
- [ ] Read original keys after timeout, not a new intent.
- [ ] Separate draft, activated, fulfilled and invoiced change paths.
- [ ] Distinguish prepayment and receivables workflows.
- [ ] CRM state cannot conceal ERP/PSP partial completion.
- [ ] Include failed/human cases and complete TCO.

**Official sources, retrieved December 21, 2026 BJT**

- [S1 Dynamics dual-write prospect-to-cash](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/fin-ops/data-entities/dual-write-prospect-to-cash), updated September 1, 2026.
- [S2 Dynamics quotation origin and ownership](https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/fin-ops/data-entities/add-efficiency-in-quote-to-cash-concept), updated September 1.
- [S3 Salesforce CPQ order guidelines](https://help.salesforce.com/s/articleView?id=sf.cpq_guidelines_create_orders.htm&language=en_US&type=5); official indexed excerpt, direct page returned Loading.
- [S4 SAP Sales Order Simulate](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/19d48293097f4a2589433856b034dfa5/b64937ce2692427594ee794ad033b8b3.html); official indexed excerpt, direct body unavailable.
- [SAP follow-up orders in ERP](https://help.sap.com/docs/sap-cloud-for-customer/solution-guide-for-sap-sales-cloud/create-follow-up-sales-orders-from-sales-quotes-directly-in-erp-system-2dfd8bf89e604031aff6c4c24f3b4f9d); official indexed excerpt.

AI-assisted research; verify target licenses, configuration, permissions and production API behavior.
