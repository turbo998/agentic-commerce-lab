# Contract-ramp agents: changing a term does not automatically move ramp dates or persist a quote

[中文](saas-agent-ramp-term-change-persistence-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no quote context, quote/order, contract term, ramp, invoice or payment was changed. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: A customer asks a revenue agent to extend or defer a ramped SaaS deal while preserving the agreed price/quantity schedule. A changed term header or returned context does not establish that the intended commercial timeline is now effective.

- **Salesforce Create/Update Ramp Deal** returns an updated transaction **context**. The guide requires a subsequent Place Sales Transaction using that context ID to apply changes.[1][2]
- **Salesforce Place Sales Transaction** commits the quote header before later configuration/pricing/component persistence. A later failure does **not** roll the header back. A quote ID can therefore coexist with incomplete commercial contents.[3]
- **Zuora** explicitly says a subscription term change does **not** auto-update Ramp Interval start/end dates. Its extension example separately updates the ramp to add the new interval.[4][5]

Choose the supported lifecycle path, approve every affected interval and reconcile actual persisted terms. This is a **change/persistence** study, not a general ramp-pricing, SSP or first-year billing guide.

**Version/qualification**: Salesforce references show v68.0 examples, with ramp operations available from 62.0 and Place Sales Transaction from 63.0; these are API availability labels, not release dates or proof of org licensing. Zuora requires Orders/Ramps access and relevant enabled settings.[1][2][3][4][6] No January 1 same-day release or production term extension was verified.

## 2. Business and architect Q&A

### Q1: Can the agent use the same ramp update for a draft sale and an existing contract?

No. Salesforce's Update Ramp Deal supports quantity/discount changes and describes trial/custom segment date changes **during initial sale before assetization**. It is not a blanket right to move any already-contracted yearly segment.[2]

The line-ramp APIs apply to line ramps. Group ramps use Place Sales Transaction with `groupRampActions` instead.[1][2] First classify the actual quote/order/asset lifecycle and line/group model.

Place Sales Transaction also explicitly does not support **creating** amendment, renewal or cancellation quotes/orders; use the relevant native operations for that entry point.[3] The cited initial-sale workflow does not establish an end-to-end existing-contract amendment route. Where the required combination is unverified, keep it unknown and route to the revenue owner.

The customer and authorized deal desk should approve concrete changed dates, quantities, discounts, trial and future obligations—not merely “extend the contract.” A salesperson's API permission does not replace acceptance of materially changed commercial terms.

### Q2: The ramp call succeeded and returned a context. Is the quote complete?

Not yet. The Create/Update Ramp guides require Place Sales Transaction with the returned context ID.[1][2] Context output and persisted quote contents are different evidence.

The persistence step itself is not a universal all-or-nothing transaction: the quote header commits first; later pricing/configuration/components can fail without rolling it back. Retrieve the original record and line/group state before recovery. Do not retry by creating another new quote merely because the first response was incomplete.[3]

Salesforce also requires requests to Place Sales Transaction for **one transaction** to be sent one at a time; requests for different transactions can run concurrently. Two agents editing the same commercial deal need ordered changes and revalidated approval, not independent overlapping saves.[3]

Verify persisted interval contents, actual pricing/configuration outcome and the commercial document before sending or accepting it. The API's estimated-tax support or an example that skips tax does not prove a complete customer payable amount.

### Q3: Does extending Zuora's term automatically create the extra ramp period?

No. The Ramps guide says interval dates are not automatically updated to match a term change. The official extension tutorial changes the term and updates the ramp to include an additional interval.[4][5] Approval must define whether old intervals stay fixed, move or receive a new interval and price; do not infer that from the new end date.

Verify Orders/Ramps access and enabled settings. The cited Ramps limits are 12 intervals and 50 rate plan charges. CPQ X requires its own related settings and documents additional restrictions; those are not interchangeable with Salesforce line/group behavior.[4][6]

Metrics are another boundary: Zuora can create orders with account-level discounts while generating **no Ramp Metrics**, and those discounts are unsupported by the cited preview/ramp-metric operations. Missing metrics are not zero contract value or proof that the order failed.[4]

Reconcile the actual subscription term, ramp dates/charges, accepted commercial version and resulting billing separately. A persisted ramp change does not itself prove invoices or payments, and a term extension does not authorize unlimited future seat or price changes.

## 3. Decision and contract-change architecture

```mermaid
flowchart TD
    A[Agent asked to extend or defer ramp deal] --> B[Read actual quote asset term intervals and approval]
    B --> C{Lifecycle and native model}
    C -->|Salesforce initial line ramp| D[Supported context update then required persistence]
    C -->|Salesforce group or existing asset| E[Verify group/amendment route not generic line update]
    C -->|Zuora Orders ramp| F[Term and explicit interval changes]
    D --> G[Approve exact changed commercial timeline]
    E --> G
    F --> G
    G --> H[Authorized ordered native change]
    H --> I[Read persisted header lines groups and intervals]
    I --> J{Matches approved scope}
    J -->|No or partial| K[Reconcile original record no duplicate quote]
    J -->|Yes| L[Separate document billing and payment evidence]
```

```mermaid
flowchart LR
    U[Customer and deal desk] --> A[Revenue agent proposal]
    A --> C[Control plane<br/>Customer Deal Version Lifecycle Interval approval]
    C --> S[Salesforce<br/>Line/group context then supported persistence]
    C --> Z[Zuora Orders<br/>Term change plus explicit ramp intervals]
    S --> R[Actual quote/order data plane<br/>Header Components Pricing Intervals]
    Z --> R
    R --> V[Commercial timeline and document verification]
    V --> B[Billing and invoice operations]
    B --> P[Actual payment and receivables]
    R --> E[Partial-state recovery on original record]
    E --> A
```

```mermaid
sequenceDiagram
    participant U as Customer
    participant A as Revenue agent
    participant H as Deal desk
    participant P as Native quote/billing platform
    U->>A: Extend term while preserving agreed ramp
    A->>P: Read lifecycle and every affected interval
    A->>H: Exact dates quantities prices and native supported path
    H-->>A: Approve explicit commercial version
    A->>P: Context update or native term/interval operation
    P-->>A: Context or possibly partial saved state
    A->>P: Required authorized persistence if applicable
    A->>P: Read original header components and intervals
    P-->>A: Actual persisted timeline and exceptions
    A-->>U: Confirm effective scope, not assumed invoices/payment
    A-->>H: Partial-state recovery or final evidence
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Salesforce initial-sale line ramp | Supported draft quantity/discount/trial/custom-date revision | Context is not persistence; lifecycle/date limits | Revenue Management capabilities and qualified org/API version | Contract, context/pricing, serialized save and component readback |
| Salesforce group/existing-contract path | Native group actions or appropriate amendment entry | Not interchangeable with line API; generic place cannot create amendment | Verify actual group/asset workflow, otherwise unknown | Feature contract, lifecycle integration and manual exceptions |
| Zuora Orders/Ramps | Explicit subscription-term and interval changes | Term doesn't shift dates; limits; discounted-order metrics can be absent | Orders/Ramps enabled; CPQ X configuration separately | Contract, interval/order operations, billing and metric reconciliation |
| Controlled revenue-agent adapter | Existing multi-system deal desk | Team owns version/approval binding and partial-state recovery | Native CRM/billing remain authoritative | Model, state, ordered mutations and quote-to-billing exception work |

No uniform `official_list_price`, model accuracy or faster-quote claim was verified. Budget per deal and affected interval, not just per chat.

## 5. Measurement plan and visual study

Planned cases: pre/post-assetization date request; line/group mismatch; context not saved; header saved but lines fail; two concurrent edits; term extended without interval update; limit exceeded; and account-discount order without Ramp Metrics.

| Measure | Value | Evidence class |
|---|---|---|
| Correct approved versus persisted commercial timeline | `null` | `not_measured` |
| Partial-state recovery, duplicate quotes and P95 | `null` | `not_measured` |
| Universal per-ramp-change charge | Unverified | Not `official_list_price` |
| Deal-change cases and budgets | Architectural | `synthetic` |

`C_change = model/proposal + lifecycle/approval review + context/pricing + ordered persistence + interval/billing reconciliation`. Missing commercial metrics remain unknown, not fabricated zero values.

[Interactive H5](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind customer/deal/version and initial-sale versus existing-asset lifecycle.
- [ ] Approve explicit interval/date/quantity/discount consequences.
- [ ] Separate Salesforce line and group ramp routes.
- [ ] Respect documented initial-sale date-change scope.
- [ ] Use proper amendment/renewal entry; keep unsupported combinations unknown.
- [ ] Persist returned ramp contexts through the required supported step.
- [ ] Serialize changes to the same sales transaction.
- [ ] Recover partial header/component state on the original record.
- [ ] Read Zuora term and ramp intervals independently.
- [ ] Verify actual Ramps access/settings and documented limits.
- [ ] Preserve absent metrics and account-discount preview limitations.
- [ ] Verify commercial document, invoices and payment as separate results.

### Official evidence

1. [Salesforce Create Ramp Deal: context and line/group scope](https://developer.salesforce.com/docs/revenue/revenue-management/guide/connect-resources-create-ramp-deal.md)
2. [Salesforce Update Ramp Deal: lifecycle/date conditions](https://developer.salesforce.com/docs/revenue/revenue-management/guide/connect-resources-update-ramp-deal.md)
3. [Salesforce Place Sales Transaction: serialization and partial persistence](https://developer.salesforce.com/docs/revenue/revenue-management/guide/connect-resources-place-sales-transaction.md)
4. [Zuora Ramps: unchanged dates, limits and missing-metric cases](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/ramps-and-ramp-metrics/overview-of-ramps-and-ramp-metrics)
5. [Zuora term extension with explicit ramp update](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/ramps-and-ramp-metrics/terms-and-conditions-of-ramp-deals-changes)
6. [Zuora CPQ X ramp prerequisites and creation limits](https://docs.zuora.com/en/zuora-cpq/manage-subscriptions/advanced-cpq-x-functionalities/ramp-deals-in-cpq-x/create-ramp-deals)

AI-assisted synthesis. No real contract change or financial calculation was independently reproduced; revenue operations and billing owners must approve actual lifecycle support.
