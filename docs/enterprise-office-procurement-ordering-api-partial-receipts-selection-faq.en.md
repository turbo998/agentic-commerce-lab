# Office-procurement agents: approval for five kits is not acceptance of five, and not permission to reorder all five

[中文](enterprise-office-procurement-ordering-api-partial-receipts-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Employee onboarding supplies and indirect procurement from request through ERP approval, marketplace execution and reconciliation. `synthetic`, outcomes `not_measured`; no app registration, TrialMode or real orders.

## 📌 Executive selection

**Retain an established PunchOut/Punch-in procurement chain where it fits.** Use authorized Ordering API for custom conversational headless procurement only when prepared to manage suppliers, tolerances, line outcomes and recovery. Partner/customer onboarding and Order Placement access are prerequisites.[S1][S2][S4]

Approval concerns party, goods/units/quantity, permitted prices, supplier and budget. Marketplace outcomes concern current offers and fulfillable quantities. **HTTP200 can reject; approved PO is not accepted order; accepted quantity is not payment or delivery.**[S1][S2][S3]

If five requested units become three accepted and two rejected, preserve the three as real obligations to verify and propose only unmet demand next. Do not generate a new ID and reorder five or silently permit partial fulfillment contrary to approval.

## 🎯 Q&A: who confirms what?

### Q1: Does an employee request plus a stored company payment method authorize placement?

No. Verify enterprise actor/cost owner, BuyingGroup, destination, goods/units and policy, then ERP/business authority and budget. BuyerReference, group, stored method and PO number are execution context, not a substitute for application authorization.[S1]

Without API eligibility or adequate constraint expression, retain approved PunchOut/Punch-in/human flows. Punch-in starts on Amazon Business and returns a cart for requisition/approval/PO; PunchOut starts in procurement. Cart transfer is not completed purchase.[S4]

### Q2: Do ExpectedUnitPrice and Offer ID guarantee an absolute budget and the original seller?

Not from field presence alone. Expectations interact with group-admin safeguards/tolerances. Permitted price movement must fall within actual business approval; if strict ceilings cannot be expressed, do not enable automation or invent lower expected prices to game safeguards.[S2][S3]

A valid selected buying option is prioritized. With substitutions enabled, remaining quantity can come from other offers at different prices. Substitution constraints do not establish all compliance of the primary offer; independently validate it. Low-stock/unavailable settings can reject residual quantity, an entire line or the entire order.[S2]

### Q3: How should partial acceptance, timeout or unknown artifacts recover?

Correlate order/line external IDs and sum every accepted/rejected quantity. Verify native order identifiers, prices/fees and delivery artifacts. Multiple accepted items can carry separate prices and native references.[S1][S2]

Read original externalId with orderDetails before retry decisions; do not generate a fresh full order after uncertainty. New discriminator values may appear: preserve unknowns without silently treating financial meaning as approved. Missing evidence, nonconserved counts or unapproved partial fulfillment requires reconciliation/human handling—not assumed rollback or automatic cancellation/refund.

## 🧭 Procurement selection and end-to-end execution

[Interactive quantity reconciliation](../reports/2026-12-31-commerce-peer/study.html#office-procurement-partial) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/office-procurement-partial/architecture.svg)

```mermaid
flowchart TD
    A["Employee supply request"] --> B{"Systems and execution constraints?"}
    B -->|Established procurement/native shopping| P["PunchOut/Punch-in → ERP requisition/approval/PO"]
    B -->|Authorized headless API and expressible policy| H["Agent proposal → approval → Ordering API"]
    B -->|No access or inadequate constraints| M["Controlled human path, no bypass"]
    P --> C["Native accepted/rejected quantities and orders"]
    H --> C
    C --> R["Line/quantity/offer/charge reconciliation"]
    R --> N["New approval for residual demand, not full reorder"]
```

```mermaid
flowchart LR
    E["Employee intent"] --> A["Agent: catalog/unit/proposal"]
    A --> G["Control plane: identity/budget/ERP approval/supplier policy"]
    G --> S["Group safeguards + expectations"]
    S --> O["placeOrder: original order/line external IDs"]
    O --> Q["Accepted/rejected quantities and artifacts"]
    Q --> L["ERP PO execution ledger"]
    Q --> D["orderDetails/native orders/delivery"]
    L --> F["Invoice/payment/receipt verification"]
    D --> F
```

```mermaid
sequenceDiagram
    participant U as Employee
    participant G as Enterprise control plane
    participant A as Amazon Business
    participant E as ERP / buyer
    U->>G: Specific supply request
    G->>E: Party/cost/goods/quantity/price/substitution/partial policy
    E-->>G: Versioned approval or rejection
    G->>A: Approved context, expectations, original IDs
    A-->>G: Native accepted/rejected artifacts; 200 may reject
    G->>G: Reconcile quantities, original orders and charges
    G->>A: orderDetails(original externalId) for uncertainty
    G-->>E: Accepted obligations and unmet demand separately
    E-->>G: New residual approval; human handling if partial not authorized
    Note over G,A: No fresh full reorder; accepted is not paid/delivered
```

## 📊 Enterprise procurement paths

| Path | Fit/ecosystem | Integration/operations | Authority responsibility | Cost |
|---|---|---|---|---|
| ERP/procurement + PunchOut | Existing procurement platforms such as supported Ariba/Coupa setups | Identity/cart/requisition/approval/PO and reconciliation, subject to supported integration | Returned cart is not placement; approved PO and accepted order differ | Platform/integration contracts, numbers unverified |
| Punch-in + procurement | Employees start at Amazon while ERP retains control | Cart-to-requisition, status and PO chain | Submit-for-approval is not final purchase [S4] | Dual identity/state/exception effort unmeasured |
| Agent + Ordering API | Approved partner/customer requiring conversational headless purchasing | LWA, groups/roles, safeguards, artifacts and original-ID recovery | Application owns proposal/approval/quantity/substitution/budget expression [S1]–[S3] | Development, usage, reconciliation and exceptions; TCO unmeasured |
| Controlled human buyer | Low volume, exceptions, no API access or incompatible strict policy | Manual selection/approval with native evidence | Never report automatic success; preserve accepted versus residual demand | Measure labor/platform/remediation |

No claim of zero-configuration ERP connectors, universal API access or identical partial-outcome policies.

## 🧪 Valid procurement, cost and cards

Use authorized well-defined purchase lines/quantities as denominators. Track compliant accepted units, unmet demand, duplicate buying, correct suppliers, reconciliation and actual receipt/payment separately. HTTP success and PO approval overstate completed procurement.

`C = platform/channel terms + proposal/search + approval/budget service + order adapter + finance/delivery reconciliation + partial/exception handling`. Separate accepted obligations from residual budget reservations.

| Item | Status/provenance |
|---|---|
| Compliant completion, saved effort, duplicate rate, P95, actual fees | not_measured / JSON null |
| Five requested = three accepted + two rejected | Synthetic learning fixture, not actual response |
| Safeguard/partial behavior | Official contracts, not configured or called here |
| Numeric official_list_price | Unverified, not invented |

[Seven cards](../reports/2026-12-31-commerce-peer/office-procurement-partial/index.en.html) and the lab demonstrate quantity/authority interpretation only. Arithmetic validates neither identity, offer, price, native order, payment nor delivery, and grants no procurement authority.

**Capability watch**: current official Ordering/Punch-in guidance verified. API path 2022-10-30 and example dates are not launch dates or same-day popularity evidence.

## 🛠️ Production checklist

- [ ] Complete partner/customer onboarding and appropriate Order Placement access.
- [ ] Authorize actor/cost owner/group/buyer/shipping/payment context.
- [ ] Bind goods/units/quantity/supplier, price movement, substitutions and partial policy.
- [ ] Verify actual safeguards; no disabling controls or fabricated expectations.
- [ ] Maintain separate order/line external IDs; query originals after timeout.
- [ ] Interpret all quantities/artifacts; missing is not zero.
- [ ] Handle unapproved partial acceptance as real obligations needing review, not assumed rollback.
- [ ] New residual proposal/approval, not full reorder; cancellation/refund separately authorized.
- [ ] Reconcile PO, marketplace order, invoice, payment and receipt separately.
- [ ] TrialMode/sandbox also requires permission; no marketplace/financial operations here.

### Official sources

- [S1 · Placing orders: access, context, identifiers and outcomes](https://docs.business.amazon.com/docs/placing-an-order)
- [S2 · Ordering overview: original-ID lookup, partial quantities and sellers](https://docs.business.amazon.com/docs/ordering-api-overview)
- [S3 · Safeguards, tolerances and 200 business rejection](https://docs.business.amazon.com/docs/using-order-safeguards)
- [S4 · Punch-in/PunchOut procurement approval and PO chain](https://docs.business.amazon.com/docs/punch-in-integration-guide)

Original AI-assisted architecture study, not purchasing, payment or automatic refund authority.
