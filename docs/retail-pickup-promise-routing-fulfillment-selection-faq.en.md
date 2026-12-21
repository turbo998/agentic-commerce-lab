# Retail pickup agents: inventory promises, transfers and handover

**Language**: English | [中文](retail-pickup-promise-routing-fulfillment-selection-faq.md)  
**Shift**: December21,2026 · Round2  
[H5](../reports/2026-12-21-commerce-selection/pickup/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/pickup/index.en.html)

## ① 📌 Conclusions

**Selectable pickup is not ready now; ready, collected and payment completion differ.** Agents use current merchant fulfillment, not indexed stock.

- Shopify pickup can include transfers and mixed fulfillment, subject to eligibility.[S1][S2]
- Dynamics separates reservation/preparation/notifications/handover/payment-posting.[S3][S4]
- Adobe ready creates shipments/emails with explicit permissions.[S5][S6]
- Custom OMS coordinates facts, not invented handover authority.

No actual orders/stock/payments; commercial KPIs `not_measured`.

## ② 🎯 Q&A

### Q1: Why not promise immediate pickup from available status?

Shopify transfer availability includes estimated transfer time, not physical readiness.[S1] Mixed orders need line/fulfillment-level promises. Dynamics likewise separates reservations/preparation.[S3] No invented minutes or guarantees.

### Q2: Is ready notification a harmless communication tool?

No. Adobe's ready endpoint creates shipment/emails and requires resource permission, with per-order failures.[S6] Staff preparation and authorized actions establish readiness, not customer urgency/model claims.[S1]

### Q3: Does quick pickup skip payment; does unpick refund?

No. Dynamics10.0.50+ documented experience requires features/profiles/configuration. It invoices/captures applicable authorizations or eligible account credit without checkout UI.[S4]

Extra carry-out purchases need checkout/configuration/approval. Unpick reverses picking, not order cancellation or collected-goods refunds. Verify deployed version/capture/privacy requirements; not a same-day release claim.

## ③ 🧭 Architecture

Use actual ecosystems/fulfillment granularity.

```mermaid
flowchart TD
    A["Pickup agent"] --> B{"Merchant platform"}
    B -->|Shopify| C["Pickup/transfers/fulfillment"]
    B -->|Dynamics| D["Commerce/SCM/POS"]
    B -->|Adobe| E["Sources/stock/pickup"]
    C --> F["Current order/store/line promise"]
    D --> F
    E --> F
    F --> G["Prepare/ready/identity-payment/handover"]
```

Discovery, inventory and handover differ.

```mermaid
flowchart LR
    I["Intent/agent"] --> S["Candidate stores/indexed stock"]
    S --> O["Current cart/order eligibility"]
    O --> R["Reservation/transfer/fulfillment"]
    R --> P["Actual preparation"]
    P --> N["Authorized ready/notification"]
    N --> H["Identity/amount/handover scope"]
    H --> L["Collected/payment/inventory-posting"]
```

Unknown preparation cannot notify ready.

```mermaid
sequenceDiagram
    participant Agent
    participant OMS
    participant Store
    participant Buyer
    participant Pay
    Agent->>OMS: Current line/store
    OMS-->>Agent: Reservation/transfer/estimate, not ready
    Store->>OMS: Actual preparation/authorized ready
    OMS-->>Buyer: Scoped notification
    Buyer->>Store: Identity/collection
    Store->>Pay: Amount/authorization/eligible account
    alt Unknown conditions
        Store-->>Buyer: Human handling, not false completion
    else Valid
        Store->>OMS: Actual quantities/payment/posting
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Shopify | Existing stores | Locations/transfers/fulfillments | Selectable transfer not ready; mixed scope | Plans/payments/logistics/review |
| Dynamics | Enterprise stores | HQ/POS/sync/payments/profiles | Reservation not picking; quick not free; unpick not refund | ERP/POS/sync/staff |
| Adobe | Source/stock architecture | Geography/API/access/shipments | Ready side effects; Cloud API differences | Version/hosting/staff |
| Custom OMS | Heterogeneous stores | Originals/access/events/reconciliation | No framework-derived handover/refund authority | Models/tools/DB/recovery |

All actual costs unmeasured. Adobe Cloud Service requires GraphQL rather than the documented REST pickup search; no API executed.[S6]

## ⑤ 🧪 Acceptance/cost

**Synthetic**need2/storeA on-hand1/transfer1 in transit: not2 ready. Only actual prepared authorized scope can notify; partial pickup depends on merchant capabilities.

```text
Plan partial stock/in-transit/duplicate-ready/wrong-store/repeated-handover/unknown payment
TCO = platform/POS/sync + transfer/preparation/staff + recovery/messages
Use actual delivered lines/quantities, not available-store clicks
Conversion/wait/accuracy/cost: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/pickup/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/pickup/index.en.html) declare scenarios, not performance.

**Daily watch**: Official July7 roadmap covers Plus/Enterprise mixed pickup, October12 Cart partial availability and July1,2027 qualified default rollout—not a December21 launch. Verify opt-in/eligibility.[S2]

## ⑥ 🛠️ Checklist

- [ ] Discovery/reservation/transfers/ready/collected distinct.
- [ ] Correct store/line/quantity/method/choice.
- [ ] No whole mixed-order completion.
- [ ] Transfer estimate not physical readiness.
- [ ] Authorized ready shipment/notification side effects.
- [ ] Idempotent quantities/repeated collection.
- [ ] Proxy identity/privacy/retention verified.
- [ ] Version/feature/profile/payment conditions.
- [ ] New carry-out purchases within approval.
- [ ] Unpick/cancel/return/refund separate.
- [ ] Cloud/API/plan boundaries.
- [ ] No invented wait/stock/conversion SLA.

**Official sources, accessed December21/22 BJT**

- [S1 Shopify](https://help.shopify.com/en/manual/fulfillment/setup/delivery-methods/pickup-in-store), indexed/direct403.
- [S2 Roadmap](https://shopify.dev/changelog/blog/next-gen-fulfillment), July7.
- [S3 Architecture](https://learn.microsoft.com/dynamics365/guidance/reference-architectures/supply-chain-commerce-bopis-architecture)
- [S4 POS](https://learn.microsoft.com/dynamics365/commerce/process-order-pickup-pos)
- [S5 Adobe](https://experienceleague.adobe.com/en/docs/commerce-admin/stores-sales/delivery/basic-methods/shipping-in-store-delivery), October27.
- [S6 API source](https://github.com/AdobeDocs/commerce-webapi/blob/main/src/pages/rest/inventory/in-store-pickup.md)

AI-assisted architecture, not actual store/payment/interoperability acceptance.
