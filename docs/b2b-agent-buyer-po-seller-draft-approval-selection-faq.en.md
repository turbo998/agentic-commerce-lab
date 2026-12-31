# Wholesale shopping agents: buyer-company approval and seller draft review are not the same gate

[中文](b2b-agent-buyer-po-seller-draft-approval-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no company rule, PO, draft, approval, final order or payment was operated. Commercial KPIs and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: An employee asks an AI shopping agent to order wholesale office supplies. The buyer's manager may need to approve spend, the seller may need to review commercial terms, and the payer may still need to complete payment. Those are different control planes.

The concrete platform contrast:

- **Adobe Commerce B2B Purchase Orders** implement company-role approval rules. An approved PO may still require the creator to return and enter online payment details before final order placement.[1][2]
- **Shopify B2B checkout-to-draft** submits a company location's orders for the **merchant's** review and collects no payment at that initial checkout. It does not by itself prove the buyer's manager approved the spend.[3]
- A generic **Purchase Order offline payment method/PO number** is not the same feature as a company purchase-approval workflow.[1]

Choose native buyer-company workflow when that is the requirement; choose seller draft review for merchant confirmation. If both are needed, connect them deliberately rather than normalizing all “approved” states.

**Update/availability note**: Adobe's approval-rule guide was updated **December 20, 2026**.[2] Current Shopify docs place core B2B and checkout-to-draft on Basic/Grow/Advanced/Plus, not Starter/Retail; some catalogs and advanced-payment features remain plan-specific.[4] No January 1 same-day release or target-store production behavior was verified.

## 2. Business and architect Q&A

### Q1: Which “purchase order” did the agent create?

Adobe distinguishes its standard offline Purchase Order payment method, also available in Magento Open Source, from the **B2B extension's company PO workflow**. The latter requires B2B installation and Purchase Orders enabled for the company.[1] Selecting a payment label or entering a reference number does not create budget-manager approval.

The storefront API also distinguishes `placePurchaseOrder`—a PO from a cart—from `placeOrderForPurchaseOrder`, which converts an approved PO into a final order. The latter successful mutation sets PO status to `ORDER_PLACED`.[5][6] Tool names must describe the actual business effect, not merely contain “place order.”

For Shopify, record the buyer company/location and seller draft identity, with separate evidence for any required buyer-side procurement approval. Do not equate merchant confirmation with the employee's internal purchasing authority.[3]

### Q2: Does Approved prove that a manager reviewed the same current basket?

Not universally. Adobe permits configured autoapproval and company-administrator behavior. Its flow guide says a “submitted for approval” message appears even with no approval rules; in that case an order may proceed directly. Multiple applicable rules require all unique required approvers, subject to the documented role/autoapproval behavior.[1][2]

The approval-rule guide also has a specific sole-approver/creator autoapproval condition. Inspect effective roles, rule configuration and actual approval history; do not claim every Approved PO had a different human review it. The agent should use the employee's legitimate role, not a broader company-admin connection for convenience.

Adobe POs snapshot item prices, discounts and shipping prices at creation; the flow guide says the original price is retained after an item-price change. Yet disabled/out-of-stock products can still prevent order placement.[1] Preserve the approved snapshot while validating actual availability; do not silently reprice an approved PO or claim price approval reserved inventory.

### Q3: Can the agent finish the checkout automatically after approval?

Only through the documented payment/configuration path and actual payer authority. Adobe's offline-payment POs can convert automatically after required approval. Online-payment details are entered after approval; the cited approval-rule guide supports PayPal Express and Braintree, not every arbitrary online provider.[1][2]

Its flow guide requires in-context checkout and warns that out-of-context checkout is unsupported. It also documents unsupported mixing of gift cards/store credit/reward points with online PO payments. These are product-path limitations, not a reason to bypass approval with another UI.[1]

Shopify draft submission is unpaid initially; merchant review then leads to supported order/payment handling.[3] Current plan support must be read accurately: Basic/Grow/Advanced have three active B2B-market catalog assignments, while direct company/location catalogs and advanced payment features are Plus-specific.[4] This is not a payment-method display or credential-reuse study.

After an uncertain operation, reconcile the original PO/draft and final order before another placement. Read order, actual payment and fulfillment independently; payment terms or offline-order creation are not receipts of collected cash.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Employee asks Agent to buy wholesale supplies] --> B{Required approval}
    B -->|Buyer company budget| C[Adobe B2B PO or approved external procurement workflow]
    B -->|Seller terms review| D[Shopify checkout-to-draft merchant review]
    B -->|Both| E[Keep buyer and seller gates separate]
    C --> F[Verify actual roles rules and approved terms]
    D --> F
    E --> F
    F --> G[Validate product availability and supported payment path]
    G --> H[Authorized final order placement]
    H --> I[Independent order payment and fulfillment receipts]
```

```mermaid
flowchart LR
    U[Buyer employee] --> A[Shopping agent proposal]
    A --> B[Buyer control plane<br/>Company Role Budget PO approval]
    A --> S[Seller control plane<br/>Company location Draft Terms acceptance]
    B --> D[Adobe B2B PO workflow<br/>Approval then supported placement]
    S --> H[Shopify B2B draft workflow<br/>Merchant review then order/payment]
    D --> P[Data plane<br/>Final order and actual payer operation]
    H --> P
    P --> R[Invoice Payment Fulfillment evidence]
    R --> L[Commercial reconciliation]
    L --> B
    L --> S
```

```mermaid
sequenceDiagram
    participant U as Employee
    participant A as Shopping agent
    participant B as Buyer approval
    participant S as Seller platform
    participant P as Payer
    U->>A: Buy exact wholesale items
    A->>B: Company role budget and proposed terms
    B-->>A: Required approval or actual autoapproval facts
    A->>S: Supported PO or draft submission
    S-->>A: PO/draft state not final cash receipt
    A->>S: Validate snapshot availability and merchant review
    A-->>P: Complete supported payment step if required
    P->>S: Authorized payment or agreed offline terms
    A->>S: Read original final-order and payment outcome
    A-->>U: Buyer approval seller review order and funds separately
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Adobe Commerce B2B company POs | Native buyer-company role/rule purchasing control | Autoapproval differs from human review; snapshot price and live availability differ | B2B enabled per company; supported payment/checkout paths | Commerce/B2B contract, rule/role management, approval and placement integration |
| Adobe offline PO payment method | Record the agreed offline payment option/reference | Not the B2B approval feature; order can remain uncollected | Adobe Commerce/Magento Open Source payment configuration | Payment administration, receivables and reconciliation |
| Shopify B2B checkout-to-draft | Merchant reviews business order before confirmation | Seller review is not buyer budget approval; initial checkout unpaid | Core B2B on supported plans; direct catalogs/advanced payments vary | Plan/apps, buyer-approval integration, seller review and payment operation |
| Agent + external procurement approval | Both buyer governance and merchant workflows | Team owns principal/terms binding, state mapping and duplicate-placement recovery | Existing buyer procurement and seller commerce systems remain authoritative | Models, adapters, approval state, exceptions and finance operations |

No numerical vendor fee or uniform `official_list_price` was verified. One approval UI is not a substitute for the other party's authority.

## 5. Measurement plan and visual study

Planned cases: offline PO label without workflow; submitted banner with no rules; sole-approver autoapproval; multiple required approvers; approved price with unavailable stock; unsupported online payment path; seller draft approved without buyer approval; and uncertain final placement.

| Measure | Value | Evidence class |
|---|---|---|
| Correct buyer/seller approval and final-order scope | `null` | `not_measured` |
| Authorized order completion, duplicate orders, P95 | `null` | `not_measured` |
| Uniform per-approved-purchase rate | Unverified | Not `official_list_price` |
| Cases and operating budgets | Architectural | `synthetic` |

`C_purchase = model/cart + company role/rule operation + buyer approval + seller review + supported payment/placement + reconciliation`. Separate approved POs, seller-confirmed drafts, final orders and collected payments.

[Interactive H5](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/buyer-po-seller-draft-approval/index.en.html).

## 6. Commercial launch checklist

- [ ] Distinguish offline PO reference/payment from company approval workflow.
- [ ] Keep buyer manager, employee, seller reviewer and payer identities separate.
- [ ] Verify actual B2B edition/company/plan settings.
- [ ] Read effective roles, rule conditions and actual approval history.
- [ ] Do not treat a banner or autoapproved status as independent human review.
- [ ] Preserve the approved PO snapshot and validate current availability.
- [ ] Distinguish create-PO from final place-order operations.
- [ ] Verify supported online/offline and in-context payment paths.
- [ ] Do not bypass unsupported checkout or mixed-payment limitations.
- [ ] Track Shopify seller review separately from buyer procurement approval.
- [ ] Reconcile original PO/draft before another final placement.
- [ ] Verify final order, cash/terms and fulfillment as separate facts.

### Official evidence

1. [Adobe B2B company PO flow and payment limits](https://experienceleague.adobe.com/en/docs/commerce-admin/b2b/purchase-orders/purchase-order-flow)
2. [Adobe approval rules, December 20 update](https://experienceleague.adobe.com/en/docs/commerce-admin/b2b/purchase-orders/account-dashboard-approval-rules)
3. [Shopify company/location checkout-to-draft review](https://help.shopify.com/en/manual/b2b/checkout-and-orders/checkout-settings.md)
4. [Shopify current B2B plan features](https://help.shopify.com/en/manual/b2b/getting-started/plan-features.md)
5. [Adobe PO functions and distinct placement operations](https://experienceleague.adobe.com/en/tools/commerce-storefront/dropins-b2b/purchase-order/functions/)
6. [Adobe placeOrderForPurchaseOrder final-order mutation](https://developer.adobe.com/commerce/webapi/graphql/schema/b2b/purchase-order/mutations/place-order)

AI-assisted synthesis. No real roles, approvals or payment behavior were tested. Buyer procurement, seller commerce and payment owners must review actual deployed rules.
