# OTA hotel cancellation: deadlines, waivers and refund authority

**Language**: English | [中文](ota-hotel-cancellation-deadline-refund-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round19  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/hotel-cancel/index.en.html)  
**Evidence**: Official API semantics + `synthetic` time; actual bookings/penalties/refunds/latency `not_measured`.

## ① 📌 Conclusions

**Cancellation success is not full refund, and permission to request a waiver is not approval.**

- Rapid uses returned offsets, current_refundability, penalty windows/nonrefundable nights; post-booking management is authoritative.[S1][S2]
- Demand v3.2 search/preview/post-booking policies differ. Normal hotel cancellation is synchronous; success confirms cancellation without mechanical polling.[S3][S4]
- Cancel for Less requires property approval and separate asynchronous/ambiguous handling.[S5]
- Custom control/human handoff handles uncertain scope or non-atomic supplier fee limits.

**Capability watch**: Current Rapid specifies tri-state/authoritative offsets; Demand separates hotel from car/insurance behavior.[S1][S3][S4] This research is hotels only.

## ② 🎯 Q&A

### Q1: Infer the deadline timezone from hotel geography?

No. Rapid's returned ISO8601 offset is authoritative, possibly supplier-configured; Demand timestamps are UTC.[S1][S3]

Synthetic December23 18:00+09 equals17:00 BJT, not18:00. Preserve originals; missing offset is unknown. Arrival/boundary semantics and buffers need evidence, not invented latency.

### Q2: Does refundable=true or price confirmation guarantee refund/rooms?

No. Rapid's tri-state, nonrefundable nights and per-stay rules coexist; regional California exceptions are not universal24-hour cancellation.[S1]

Price Check returns current price/booking link before booking. Hold and complete bookings differ; retrieve dates/room/confirmation/status.[S2][S6] Demand preview and current details supersede old search cards.[S3]

Read payer/timing/currency separately. Uncollected pay-at-property bookings do not create imaginary card refunds.

### Q3: Can a waiver-eligible property be presented as free cancellation?

No. A false refuses_free_cancellation_requests means possible approval; request_property_approval requests a waiver.[S5]

**Narrow doc ambiguity**: Cancel for Less says details currently do not expose approval, then suggests checking approval. Do not invent fields or infer success from absence; inspect actual status/applied fee/supplier confirmation or hand off.[S5]

Normal synchronous hotel success confirms cancellation, not refund receipt. Multi-room aggregate states can mask individual status.[S4] Unknown outcomes do not justify blind retry/rebooking.

## ③ 🧭 Architecture

Use current reservations and bounded approval.

```mermaid
flowchart TD
    A["Hotel cancellation"] --> B["Current booking/fee/offset"]
    B --> C{"Amount/scope/identity known?"}
    C -->|No| H["Human/supplier verification"]
    C -->|Yes| D{"Waiver request?"}
    D -->|Yes| E["Eligibility/property approval"]
    D -->|No| F["Authorized normal cancellation"]
    E --> G["Actual cancellation/fee/approval"]
    F --> G
    G --> R["Independent refund readback"]
```

Search, booking, cancellation and funds remain distinct.

```mermaid
flowchart LR
    S["Search/Price Check"] --> P["Complete policies/current price"]
    P --> B["Booking/hold"]
    B --> D["Current details/confirmation/scope"]
    D --> A["Buyer fee/cancellation approval"]
    A --> C["Supplier cancellation/waiver"]
    C --> E["Actual status/applied fee"]
    E --> F["Original funds/refund/currency"]
    F --> N["Traveller/corporate reconciliation"]
```

Success means different things across flows.

```mermaid
sequenceDiagram
    participant Agent
    participant Supplier
    participant Buyer
    participant Funds
    Agent->>Supplier: Current reservation/policy/fee
    Supplier-->>Agent: Deadline/currency/scope/status
    Agent->>Buyer: Fees and uncertainty
    Buyer-->>Agent: Bounded approval
    alt Normal Demand hotel cancellation
        Agent->>Supplier: Specific reservation cancellation
        Supplier-->>Agent: Synchronous success confirms cancelled
    else Waiver request
        Agent->>Supplier: Eligible approval request
        Supplier-->>Agent: Review/actual fee/status, not guarantee
    end
    Agent->>Funds: Verify original receipt/refund
    Funds-->>Agent: Money facts, not invented receipt
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Rapid | Rooms/itineraries | Partner access/links/policies/currency | Tri-state/offset/nonrefundable dates/room scope | Contract/room fees/refunds/integration |
| Normal Demand3.2 | Accommodation reservations | Preview/create/details/cancel/access | Synchronous cancelled, not card refund | Contract/current fees/funds |
| Cancel for Less | Fee-bearing eligible properties | Eligibility/async review/human | Possible approval; current field ambiguity | Penalties may remain |
| Custom control | Multiple OTAs/corporate | States/approval/dedup/reconciliation | Local checks not atomic supplier fee guarantees | Tools/hosting/review/penalties |
| Human/supplier | Unknown scope/data | Evidence/communication/approval | No unverified automatic capability claim | Operations/current policy |

All actual costs are unmeasured. Hotelbeds hotel-specific/Amadeus target FAQ evidence was insufficient; do not borrow activity/transfer/flight semantics.

## ⑤ 🧪 Time/cost illustration

**Synthetic**18:00+09 =17:00 BJT =09:00 UTC: the same instant, not assumed property geography.

```text
Cash effect = actual refund received - separately charged fees/FX not already deducted
Do not subtract embedded penalties twice; preserve provider signs/currencies
Uncollected pay-at-property has no imaginary card refund
TCO = platform/API + orchestration/review + penalties/refund/FX/recovery
Unknown amount/currency/status remains not_measured
```

No universal subtraction replaces nonrefundable/per-stay/supplier rules. [Cards](../reports/2026-12-20-commerce-selection/hotel-cancel/index.en.html) contain no actual cancellations/p95/refund rate.

## ⑥ 🛠️ Checklist

- [ ] Current booking, not search badges alone.
- [ ] Preserve offsets/test conversion and boundaries.
- [ ] Correct room/date/reservation scope.
- [ ] Complete nights/tiers/per-stay fees.
- [ ] Approve fees; no local atomic-cap guarantee.
- [ ] Separate synchronous cancellation/async waiver.
- [ ] Eligibility/request/approval distinct.
- [ ] Resolve ambiguous fields with scoped API evidence.
- [ ] Unknown outcome: readback/human, not blind retry.
- [ ] Original payer/amount/currency/refund method.
- [ ] Refund receipt distinct from cancellation.
- [ ] No forced automation of unverified exceptions.

**Official sources, retrieved December21,2026 BJT**

- [S1 Rapid policies](https://developers.expediagroup.com/rapid/lodging/shopping/constructing-cancellation-policies?locale=en_US).
- [S2 Manage](https://developers.expediagroup.com/rapid/lodging/manage-booking/about-mg-booking-api?locale=en_US).
- [S3 Demand policies](https://developers.booking.com/demand/docs/orders-api/cancellation-policies), distinguish3.1/3.2.
- [S4 Cancel](https://developers.booking.com/demand/docs/orders-api/cancel-order).
- [S5 Cancel for Less](https://developers.booking.com/demand/docs/orders-api/3.2/cancel-for-less), narrow ambiguity above.
- [S6 Booking path](https://developers.expediagroup.com/rapid/lodging?locale=en_US).

AI-assisted architecture, not traveller booking/refund execution. Verify policies/contracts.
