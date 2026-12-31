# SaaS corporate-billing Agent: invoicing headquarters does not authorize child Checkout card use

[中文](saas-agent-parent-billing-payment-owner-boundary-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no customer linking, transfer, invoice or charge. Outcomes/KPIs: `null / not_measured`.

## 1. Executive selection

**Case:** subsidiaries keep using a SaaS service while headquarters receives and pays invoices. The Agent must distinguish **subscription customer, invoice owner, payment owner and the merchant's business entity**. This is not a company-name edit.

- **Chargebee Account Hierarchy / API v2:** customer, invoice and payment responsibilities can differ, but an ancestor invoice owner must also be payment owner. Linking requires the same business entity.[1][2]
- **Zuora:** Owner Transfer can change subscription owner, invoice owner or both. Orders and Subscribe and Amend are separate paths with their own feature, hierarchy, currency and permission requirements.[3][4][5]
- **Chargebee cross-business-entity Customer Transfer** moves the merchant-side entity, not simply the buyer's payer. Subscription cloning and unresolved transactions require their own migration assessment.[6]

Choose native owner semantics and an **approved payment path**, preserving the actual service customer. Do not equate email domains with corporate authorization, cancel every child subscription or promise an atomic cross-system corporate reorganization.

**Eligibility/date:** Chargebee hierarchy is select-plan and support-enabled. Zuora requires the actual corresponding features. No January 1 release or universally available migration API was verified; retrieval is not release.

## 2. Business and architect questions

### Q1: How do parent, child, payer and portal access map?

Chargebee linking requires child and parent in the same business entity. Invoice owner is the child or an ancestor. If the child is invoiced, payment owner may be the child or an ancestor; if an ancestor is invoiced, that same invoice owner must pay.[2] Arbitrary “parent A receives, parent B pays” combinations are not supported by this contract.

For `parent_account_access`, “parent” usually means **payment_owner_id**; if that equals the child, it means parent_id instead. Names alone do not establish visibility. Hierarchy is merchant-level; customers cannot directly override relationships. Full/Limited/No access affects subscription edits, invoice downloads and emails.[1][2]

The Agent reads only authorized customer/entity data and proposes explicit owner/access differences. An authorized merchant operator approves the write. Corporate hierarchy does not replace employee/application RBAC or execute legal contract novation.

### Q2: Does a parent payment owner make every checkout and fallback safe?

No. Chargebee's specific **Checkout section** says a child cannot use the parent's payment method in Chargebee Checkout. A child buying there supplies its own payment information, creating a subscription override.[1] General feature-overview language does not override this surface-specific restriction.

For established payment relationships, a parent payer uses the parent's method and backup method. It **does not fall back to the child's card** merely because one exists. No parent payment method means failure.[1] The Agent must not silently charge a subsidiary or employee, or collect raw card data to bypass a restriction.

The API also separates invoice-owner `auto_collection` from payment-owner payment source; payment transactions belong to payment owner.[2] Zuora's documented parent card pays parent invoices, not every child's invoices. Its payment-method recreation guidance is not permission for an application to copy card data arbitrarily.[3]

Preview and approve the actual checkout/renewal/collection surface, owner, subscription override and collection settings. A relationship receipt is not a payment receipt.

### Q3: Do existing invoices, tax, revenue and Xero all follow the new relationship?

Chargebee **existing invoices, including pending invoices**, retain addresses, notes and line tax-exemption reasons saved at creation. Relationship/customer-address changes do not update those snapshots. Dedicated invoice-address operations are separately approved, with their own pending-recalculation and tax semantics.[1]

For Chargebee→Xero with **child invoiced, parent pays**, invoices and adjustable credit notes sync, but payments, refunds and refundable credit notes do not. Xero can remain **Payment Due**.[7] That is not permission to collect again: inspect original payment and the documented mapping, then reconcile under finance approval.

Zuora Subscribe and Amend owner-transfer documentation says related revenue schedules, including later-created schedules, retain the original customer account. Use subscription/invoice data for the new owner.[3] Do not generalize this limitation to every unverified Zuora Revenue/Orders configuration or assume historical accounting is rewritten.

Parent invoicing also does not guarantee one consolidated invoice; native consolidation conditions still apply. This is not a repeat invoice-grouping study. Keep separate evidence for native ownership, future invoices, actual payments and accounting projections.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Headquarters billing request] --> B{Buyer hierarchy or merchant entity move}
 B -->|Merchant entity| C[Separate migration review and approval]
 B -->|Buyer hierarchy| D{Native owner combination and surface supported}
 D -->|Unknown or unsupported| E[Clarify or use native human handling]
 D -->|Supported| F[Approve relationship and access change]
 F --> G[Verify invoice owner and actual payment]
 G --> H[Reconcile old invoices and accounting differences]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 R[Customer authority and merchant entity] --> O[Subscription invoice and payment owners]
 O --> H[Human access and payment-path approval]
 end
 subgraph DP[Data plane]
 C[Chargebee hierarchy APIv2]
 Z[Enabled Zuora Owner Transfer path]
 B[Future invoice and payment transactions]
 X[Xero or revenue projection]
 end
 H --> C --> B
 H --> Z --> B
 B --> X
 X --> Q[Read-only reconciliation no duplicate charge]
```

```mermaid
sequenceDiagram
 participant A as Corporate-billing Agent
 participant O as Authorized merchant operator
 participant B as Native billing platform
 participant F as Finance
 A->>B: Read entity hierarchy owners and surface
 B-->>A: Current relationship and constraints
 A->>O: Owner/access differences and payment path
 O->>B: Execute supported change after approval
 B-->>A: Native relationship or order receipt
 A->>B: Verify later invoice and actual payment
 A->>F: Old-invoice and accounting differences
 F-->>A: Reconciliation not another child-card charge
```

## 4. Platform paths and TCO

| Path | Fit/integration | Reliability risks | Ecosystem/ownership | TCO units |
|---|---|---|---|---|
| Chargebee hierarchy v2 | Buyer central payment within merchant entity; medium | Checkout override, payer fallback, access semantics; old invoices preserved | Merchant settings; separately reviewed portal access | Licenses, relationship cases, validation/review minutes; amount unverified |
| Zuora Subscribe and Amend | Existing surface owner changes; medium-high | Same currency; parent card not arbitrary child invoices; documented revenue limitation | Enabled feature and versioned SOAP fields | Licenses, amendments, bill runs, accounting checks |
| Zuora Orders | Orders-enabled equivalent business case; medium-high | Hierarchy/Owner Transfer/permission prerequisites; not copied SOAP | Actual Orders or Harmonization and merchant approval | Licenses, order actions, bill runs, tests and operations |
| Chargebee MBE transfer | Actual merchant-business-entity migration; high | Not a parent-payment shortcut; cloning and unresolved payments | Migration team and payment/tax approval | Migration cases, billing cycles, payment/accounting verification |

Xero compatibility can change the automation boundary; “connector installed” is not completion. Verify actual plan/region/merchant/gateway eligibility. `official_list_price=null`; no universal rate was verified. Potential reductions in invoices or collection work are not measured savings.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/parent-billing-payment-owner-boundary/architecture.en.svg)

Synthetic cases cover same/cross merchant entity, child invoice/parent payer, an ancestor invoice with another payer, new Checkout overrides, parent failure with a child card, old pending-invoice addresses, expected Xero Payment Due and both Zuora surfaces. Test routing and evidence only, without actual linking, authorization or migration.

A separately authorized pilot could measure owner mistakes, unauthorized visibility, duplicate collection, projection discrepancies and review time. Current values/denominators, success, latency and savings are `null / not_measured`. The study's `volume * (primary + operations)` is planning arithmetic, not tax or invoice/payment calculation. Missing stays missing; checkboxes grant no write authority.

## 6. Launch checklist and official evidence

- [ ] Clarify buyer organization versus merchant business entity; verify authority and currency.
- [ ] Specify subscription/invoice/payment owners, access and actual surface.
- [ ] Check plan/features, same-entity and native combinations; do not loosen site policy to remove blockers.
- [ ] Approve relationship and portal visibility; never domain-merge or cancel children automatically.
- [ ] Verify Checkout overrides and parent-only fallback; no raw-card collection or unauthorized payer change.
- [ ] Separate old/future invoices, actual payments and accounting; do not collect again from Xero Payment Due.
- [ ] Keep MBE migration, tax-invoice correction, payment and accounting approval/receipts separate.

Official bodies retrieved 2027-01-01 BJT:

1. [Chargebee hierarchy, including Checkout and existing-invoice behavior](https://www.chargebee.com/docs/billing/2.0/customers/account-hierarchy)
2. [Chargebee API v2 linking: owner combinations and business entity](https://apidocs.chargebee.com/docs/api/customers/link-a-customer)
3. [Zuora Subscribe and Amend owner, payment and revenue limits](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/subscribe-and-amend/amend-subscriptions/change-owners-of-subscriptions)
4. [Zuora Orders ownership tutorial](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/order-actions-tutorials/owners-of-subscriptions-changes)
5. [Zuora Orders parent-account prerequisites](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/order-actions-tutorials/owners-of-subscriptions-changes/create-consolidated-invoices-for-parent-accounts/prerequisites-for-creating-a-consolidated-invoice)
6. [Chargebee MBE customer transfer: a different operation](https://www.chargebee.com/docs/billing/2.0/multi-business-entity/mbe-customer-transfer-faq)
7. [Chargebee Xero hierarchy sync matrix](https://www.chargebee.com/docs/billing/2.0/integrations/xero-mapping#account-hierarchy-and-xero-sync)

AI-assisted research; `synthetic`, `independently_reproduced=false`. Not verified billing/payment behavior, tax or accounting advice.
