# Enterprise air/hotel agents: multi-supplier itinerary Sagas

**Language**: English | [中文](enterprise-air-hotel-itinerary-multi-supplier-saga-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round30  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/trip-saga/index.en.html)  
**Evidence**: Official APIs + synthetic trip; booking/tickets/funds/recovery/TCO `not_measured`.

## ① 📌 Conclusions

**One itinerary card is not an atomic transaction;1 confirmed leg does not guarantee both air/hotel legs.**

- Duffel/Demand retain separate objects; hotel preview is not booking and flight hold not paid ticket.[S1][S2]
- Rapid lodging/flight channels use their own confirmations/holds.[S3]
- Unified travel services need actual contract/supplier validation, not assumed rollback.
- Durable Sagas expose partial/unknown/recovery with bounded approval.

**Capability watch**: Current Demand token/total/payment/null semantics and Duffel mixed-credit/unknown refund fields require explicit mapping.[S1][S2][S4]

## ② 🎯 Q&A

### Q1: Book flight first and automatically refund if hotel fails?

Not universally. Policies/holds/funding/reversibility differ. Choose order and worst-case recovery under corporate rules; unknown original results do not justify replacements.

Synthetic flight300/hotel200 totals500, with1 leg meeting declared confirmation criteria: partial, not guaranteed500 or proof of paid300. Alternatives/cancellation need original scope and current costs.

### Q2: Are IDs/preview enough?

No. Demand preview does not create reservations; successful hotel creation/payment timing differ. Changed selections need new preview.[S1]

Duffel distinguishes instant/hold/payment_status/documents/references/airline-sync; allowed conditions do not guarantee API actions.[S2] Rapid has separate price-check/booking/hold/retrieve semantics.[S3]

### Q3: Is refund_amount all customer-card cash?

No. Duffel prospective cancellation must be confirmed; original funds such as balance can require a separate customer refund. Mixed cash/credit void totals may include reissued airline credits; unknown can be null.[S4]

Hotel cancellation and money/waiver policies differ.[S5] Compensation is not database rollback or proof of all customer cash received.

## ③ 🧭 Architecture

Choose responsibility/reversibility.

```mermaid
flowchart TD
    A["Enterprise air/hotel"] --> B{"Channel/responsibility"}
    B -->|Independent providers| C["Provider facts/durable Saga"]
    B -->|Unified travel service| D["Contract/suppliers verified"]
    B -->|Unknown scope| E["Human"]
    C --> F["Total/leg approval/worst recovery"]
    D --> F
    E --> F
    F --> G["Complete/partial/unknown/funds"]
```

Two objects are not one transaction.

```mermaid
flowchart LR
    U["Traveller/corporate approval"] --> Q["Quotes/currencies/policies"]
    Q --> S["Durable itinerary Saga"]
    S --> A["Air order/hold/ticket facts"]
    S --> H["Hotel preview/create/confirmation"]
    A --> R["Orders/funds/credits/states"]
    H --> R
    R --> C["Partial/unknown/recovery proposal"]
    C --> P["Authorized bounded action"]
```

Failures do not trigger unlimited rebooking.

```mermaid
sequenceDiagram
    participant Agent
    participant Saga
    participant Air
    participant Hotel
    participant Reviewer
    Agent->>Saga: Current selections/total/leg scopes
    Saga->>Air: Policy-permitted bounded booking
    Air-->>Saga: Original order/funds/fulfillment facts
    Saga->>Hotel: Current preview/bounded create
    Hotel-->>Saga: Confirmation/failure/unknown
    alt All conditions met
        Saga-->>Agent: Complete itinerary and funds states
    else Partial/unknown
        Saga->>Reviewer: Originals/costs/options
        Reviewer-->>Saga: Explicit approval, not expansion
        Saga->>Saga: Read unknown originals/approved action
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Duffel/Demand | Custom trips | Two schemas/funds/Saga | Separate confirmations/refunds/credits | Contracts/transactions/review/penalties |
| Flight/Rapid | Multi-channel lodging | Links/holds/retrieve/air | Vendor hold/success semantics differ | Channels/operations/recovery |
| Corporate travel service | Existing channels | Actual contract/API/ERP | Unified UI not atomic cancellation | Service/operations |
| Custom Saga | Multi-supplier control | Durable IDs/dedup/state | Coordination not supplier reversibility | Tools/DB/models/review/loss |
| Human | Uncertain fulfillment/cost | Evidence/supplier/customer | No forced unverified automation | Review/current policy |

All costs unmeasured; no invented full coverage/minimum-price guarantee.

## ⑤ 🧪 Synthetic trip/cost

Same-USD flight300/hotel200/plan500,1 of2 confirmed legs. Declared state, not measured success rate; actual funds/refunds/full trip unknown.

```text
Complete = required leg conditions + consistent total/leg approvals
Budget uses valid currency amounts; unknown fees not zero
Recovery = supported actions + bounded approval + funds/credit readback
TCO = channels/transactions/operations + review/penalties/FX/refunds/funding
```

[Cards](../reports/2026-12-20-commerce-selection/trip-saga/index.en.html) contain no actual travel/refunds.

## ⑥ 🛠️ Checklist

- [ ] Current prices/timing/currencies/leg policies.
- [ ] No silently changed guests/rooms/dates.
- [ ] Preview/hold/create/ticket distinct.
- [ ] Total/leg/recovery approvals explicit.
- [ ] Durable original IDs/idempotency.
- [ ] Partial/unknown not complete.
- [ ] Read unknown originals before replacements.
- [ ] Supplier/airline-credit/customer cash separate.
- [ ] Provider cancellation/waiver semantics.
- [ ] No cross-supplier atomic rollback promise.
- [ ] Funds/FX/ERP/human recovery.
- [ ] Unknown costs/speeds/rates not fabricated.

**Official sources, retrieved December21,2026 BJT**

- [S1 Demand](https://developers.booking.com/demand/docs/orders-api/order-preview-create).
- [S2 Duffel](https://duffel.com/docs/api/orders).
- [S3 Rapid](https://developers.expediagroup.com/rapid/lodging?locale=en_US).
- [S4 Cancel](https://duffel.com/docs/api/v2/order-cancellations).
- [S5 Hotel cancel](https://developers.booking.com/demand/docs/orders-api/cancel-order).

AI-assisted business architecture, not actual travel/payment guarantees or legal package classification.
