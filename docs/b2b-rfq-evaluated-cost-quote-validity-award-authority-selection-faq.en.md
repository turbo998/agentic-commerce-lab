# B2B RFQ comparison: evaluated landed cost, quote validity and purchasing authority need separate evidence

[中文](b2b-rfq-evaluated-cost-quote-validity-award-authority-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/rfq-evaluated-validity/index.en.html)

## ① Summary: the best evaluated rank is not the supplier's payable price or a valid commitment

**Keep comparable cost, supplier terms and executable purchasing authority separate.** Oracle cost factors distinguish external commercial costs from buyer-defined internal evaluation adjustments. Its award date is informational, not application-enforced. D365 acceptance can generate a PO, purchase agreement or requisition update depending on RFQ purchase type; even PO `Approved` can arise automatically without a human approval workflow. A low rank or familiar status does not establish a current, fully authorized supplier commitment. [S1–S7]

**Synthetic case:** a retail business compares supplier quotes for resale packaging and office consumables. One quote has a lower unit price but different delivered quantity, freight responsibility and lead time; approval may occur after the supplier's stated offer validity.

This is an **evidence-preserving quote-normalization and award gate**, not a repeated sourcing-vendor ranking, auction optimization or quantity/pack eligibility study. No RFQ, supplier contact, order, message or payment was operated. `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial KPI values remain explicit `null`, not a model benchmark.

Primary bodies accessed **2026-12-23 BJT**. Oracle sources are release-labelled **26D**; tenant rollout, licensed Sourcing/Procurement scope, business-unit permissions and negotiation style still need verification. D365 behavior depends on purchase type, vendor collaboration and change-management settings. Documentation is not new GA, contractual price validity, supplier acceptance or legal advice.

## ② Q1 / Q2 / Q3: normalize what is quoted, what is estimated and what is authorized

### Q1: what belongs in a genuinely comparable landed-cost view?

First align product/service scope, accepted substitutes, offered quantity, unit, destination and delivery conditions. D365's comparison guide explicitly says the quoted quantity may differ from the RFQ quantity; its net amount is quoted line price minus discounts, and receipt-date deviation is a separate comparison fact. Do not rank incomplete supply as a full-demand solution. [S2]

Request incidental charges such as shipping and relevant payment/discount terms. Record whether each freight, insurance, duty, handling and nonrecoverable-tax component is included, separately quoted, buyer-estimated, not applicable or unknown. Unknown is not zero. Avoid double-counting charges already included in a delivered price; separate recoverable taxes from actual economic cost under finance policy. These are proposed comparison controls, not universal tax/Incoterms advice. [S1]

Oracle external cost factors can be fixed, per unit or percentage-based. Internal cost factors are buyer-defined evaluation adjustments and can be positive or negative; their transformed rank is not automatically an amount payable to the supplier. Keep the unadjusted quote, external commercial charges and internal analytical assumptions visible. Overall ranking is not calculated for some partial/restricted responses, so absence of rank is not a cheap or free offer. [S4][S5]

### Q2: which deadline proves that the quote is still valid?

None of the workflow dates alone. D365 vendor collaboration allows saving or recalling a bid before the RFQ expiration date/time; that describes the submission workflow. Oracle close date governs further supplier-portal responses, while buyers can still create surrogate responses. Oracle's award date is explicitly **informational and not enforced**. These dates must not be presented as supplier-guaranteed price-validity periods. [S2][S6]

Extract any supplier validity, conditions, stock/delivery assumptions and currency terms from the actual submitted offer/approved contract evidence. A proposed application field such as `supplier_quote_valid_until` must include its source, timezone, version and unresolved conditions; it is not asserted to be a common native API field. If no validity is established, mark it unknown and obtain authorized clarification rather than inventing a default.

The Oracle negotiation overview supports configured currencies/exchange rates. Preserve the comparison FX rate, source/date and evaluation currency independently of supplier invoice currency and actual settlement FX. A normalized comparison is not an FX lock or all-in quote guarantee. At award and order release, revalidate the exact supplier version, quantities, terms and permitted commitment window. Expiry or changed scope requires authorized reconfirmation/reapproval, not automatic acceptance of a cached result. [S7]

### Q3: when does ranking or awarding become an authorized purchasing commitment?

In D365, acceptance outcome depends on RFQ purchase type: PO, purchase agreement or requisition update. A purchasing agreement is not itself every future release order; an updated requisition is not a dispatched PO. Preserve actual resulting document identities and downstream policy. RFQ lowest/highest statuses also aggregate lines at different stages, so a header maximum must not authorize all lines. [S1]

D365 POs without change management can be `Approved` immediately upon creation, and firmed planned purchase orders can be auto-approved. The status therefore does not prove a specific human approved this purchase. Confirmation follows the vendor agreement and creates a journal plus applicable accounting/budget checks; a **pro-forma confirmation only creates a report and no journal**. Inspect configured policy, approval evidence, supplier response and actual confirmation version. [S3]

The agent proposes comparisons and flags stale/missing evidence. The deterministic award gate verifies delegated authority, budget, current offer, supplier/site, selected lines and intended output document. Record one business operation identity, then inspect generated documents after unknown responses before retrying; do not generate duplicate commitments or contact suppliers through an unapproved path.

## ③ Three diagrams: comparable-cost decision, architecture and authorization/order sequence

Logical roles are text-labelled; diagrams use no substitute product icons.

### Quote and commitment decision tree

```mermaid
flowchart TD
    A["Synthetic RFQ comparison"] --> B["Normalize scope, quantity, unit and destination"]
    B --> C{"All material costs and conditions classified?"}
    C -->|No| D["Incomplete comparison; unknown is not zero"]
    C -->|Yes| E["Separate supplier payable costs from internal adjustments"]
    E --> F{"Current supplier validity and terms evidenced?"}
    F -->|No or expired| G["Authorized clarification or reconfirmation"]
    F -->|Yes| H{"Budget, authority and intended document approved?"}
    H -->|No| I["Keep recommendation nonbinding"]
    H -->|Yes| J["Award exact lines with unique business identity"]
    J --> K["Read resulting PO, agreement or requisition"]
    K --> L["Verify downstream supplier confirmation and release"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer and finance owner"] --> A["Agent comparison proposal"]
        P["Approved procurement and tax policy"] --> V["Award authority validator"]
        A --> V
    end
    subgraph DP["Procurement data plane"]
        Q["Versioned supplier offers and attachments"] --> N["Scope, costs, currency and date normalization"]
        X["Dated FX and buyer assumptions"] --> N
        N --> L["Raw, comparable and evaluated cost ledger"]
        L --> V
        V --> O["Unique authorized award outbox"]
        O --> E["D365 or Oracle procurement adapter"]
        E --> D["Actual purchasing documents and versions"]
        D --> R["Supplier confirmation and commitment reconciliation"]
        R --> L
    end
```

### Authorization, award and order sequence

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant P as Authority and cost service
    participant Q as Approved supplier evidence
    participant E as Procurement adapter
    participant L as Commitment ledger
    B->>A: Compare current RFQ replies
    A->>P: Raw offers, cost classes and assumptions
    P->>Q: Verify current quote version and validity evidence
    Q-->>P: Terms, conditions or unresolved gap
    alt Missing costs, expired offer or changed scope
        P-->>B: Nonbinding comparison and authorized clarification
    else Comparable, current and approved
        B->>P: Authorized award approval for exact lines
        P->>E: Unique vendor-specific acceptance action
        E-->>L: Actual resulting document references
        L->>E: Read document type, approval and confirmation version
        E-->>B: PO, agreement or requisition state with evidence
    end
```

## ④ Comparison matrix: select the artifact and interpretation, not just a price column

| Route / artifact | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| D365 RFQ comparison | ERP-native bid quantities, dates, charges and selected-line awards | Submitted reply, line identity, deviations, purchase type and resulting document | Header status aggregates lines; quantity can differ; acceptance not always PO | RFQ to purchasing workflow, not supplier-price guarantee | Licensed ERP, normalization, review and downstream document work |
| Oracle 26D Sourcing cost factors | Negotiated external costs plus explicit internal evaluation | Fixed/per-unit/percentage factors, transformed amounts, currency and style | Internal positive/negative factors are not supplier invoices; partial rank limitations | Evaluation model distinct from contractual payable and actual landed invoice | Sourcing scope, configuration, integration and assumption maintenance |
| Supplier validity evidence | Establish offer window and conditions | Submitted version, explicit terms, source/timezone and reconfirmation | RFQ deadline/close/award date not a guaranteed quote-validity clock | Actual commercial offer/contract, not a workflow-date inference | Supplier clarification, approval effort and verified repricing exposure |
| Purchase agreement / requisition output | Appropriate framework or approval-stage result | Exact output type, release/requisition workflow and references | Not a dispatched, supplier-confirmed PO | Intermediate procurement artifact, not proof all demand is ordered | Agreement/requisition processing and later authorized releases |
| Confirmed PO with policy evidence | Record approved commitment and vendor agreement | Approval configuration, exact confirmation journal and budget checks | Auto-Approved may not mean human approval; pro-forma report is not journal | Committed purchasing record; fulfillment/invoicing remain separate | Actual contracted goods, charges, operations and exceptions |

## ⑤ Cost and benefit: preserve quoted, economic and evaluated totals

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/rfq-evaluated-validity/index.en.html) is synthetic; `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Proposed stale-offer/cost-gap checks were not executed.

- `Quoted_payable = Quoted_line_consideration - Quoted_discounts + Applicable_external_quoted_charges + Applicable_invoice_tax`, in the actual supplier currency and contract context.
- `Comparable_economic_cost = Normalized_quoted_cost + Buyer_borne_freight_insurance_duties + Other_applicable_nonrecoverable_costs`, without double-counting included charges; material unknown components make the result incomplete, not zero.
- `Evaluated_cost = Comparable_economic_cost + Approved_internal_adjustments`. Internal risk/logistics assumptions are disclosed estimates, not supplier charges or measured losses.
- `C_process = Platform_scope + Integration + Normalization + FX_and_terms_evidence + Review + Reconfirmation + Reconciliation + Exceptions`.
- `B_net = Verified_realized_cost_difference - Incremental_process_cost - Verified_loss`; displayed comparison savings are not realized commercial savings.

**Official price lists:** no numeric ERP/Sourcing license, freight, duty, tax, FX or supplier price was verified/quoted. Obtain actual current contracts and official applicable tariffs separately from synthetic usage and evaluation assumptions. Unknown fees are not zero; quote validity is not a product SLA.

## ⑥ Launch checklist and official sources

- [ ] Match scope, offered quantity, unit, substitute and destination before ranking.
- [ ] Classify each cost as included, quoted, estimated, not applicable or unknown.
- [ ] Separate recoverable taxes and avoid double-counting delivered-price charges.
- [ ] Keep original supplier payable and buyer internal adjustments independently visible.
- [ ] Detect partial responses and missing overall ranks without inventing cheap totals.
- [ ] Preserve evaluation FX source/date separately from invoice and settlement currencies.
- [ ] Distinguish RFQ submission expiry, close date, award date and actual offer validity.
- [ ] Obtain source-backed supplier validity and conditions; unknown stays unknown.
- [ ] Revalidate offer version and scope at award and release.
- [ ] Verify delegated buyer authority, budget, supplier/site and selected lines.
- [ ] Inspect D365 purchase type and actual PO/agreement/requisition output.
- [ ] Do not treat auto-Approved or a header maximum as human/all-line approval.
- [ ] Require actual supplier agreement and confirmation evidence, not pro-forma report.
- [ ] Reconcile unknown responses before retrying an award or creating a commitment.
- [ ] Plan changed charges, expired quotes, partial quantities and alternate output types without reporting unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [D365 RFQs overview](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/request-quotations): incidental charges, purchase types, acceptance outputs and line-aggregate statuses.
- **S2** [D365 enter/compare bids and award](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/tasks/enter-compare-rfq-bids-award-contracts): offered quantity/net amount/date deviations, recall deadline and selected-line acceptance.
- **S3** [D365 approve/confirm POs](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-order-approval-confirmation): automatic approval, supplier agreement, journal and pro-forma distinction.
- **S4** [Oracle 26D negotiation lines](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/negotiation-lines.html): line scope, cost factors, outcomes and alternatives.
- **S5** [Oracle 26D cost factors](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/cost-factors-and-cost-factor-lists.html): external/internal factors, transformed ranking and partial-response limitations.
- **S6** [Oracle 26D negotiation controls](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/negotiation-controls.html): supplier close controls, surrogate responses and informational award date.
- **S7** [Oracle 26D supplier negotiations](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/oracle-supplier-negotiations.html): currencies/exchange rates, business-unit scope and separately configured contract integration.

AI-assisted original synthesis. No bulk copying or supplier/order operations. Procurement, tax and binding commitments require accountable review.
