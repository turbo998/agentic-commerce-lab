# Team-hotel agents: mix room types, not people, conditions or incompatible payment contexts

[中文](ota-team-hotel-multi-room-type-allocation-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Synthetic five-adult/three-room team, new bookings/allocation rather than MICE contracts or single-room Hard Change. `synthetic`, business `not_measured`; no actual travelers, prices or bookings.

## 📌 Executive selection

**Approve the complete team and each room's terms before selecting a multi-room contract—not one rate multiplied by three.** Rapid MRT permits different room/rate types under one itinerary, with shared shopping context and individually presented rates, meals, cancellation and occupancy. Expedia/property collect cannot be mixed in that MRT.[S1]

Implementation limits **total room occupancies to eight**, not eight arbitrary hrefs/types with unlimited rooms. Count known request metadata, never decode/modify provider tokens. Carry native unique `traveler_reference` correlations through price check/create, not as names or financial authority.[S1]

Current Demand guidance links3.3 APIs. Static limits, request-specific availability, recommendations and exact `/orders/preview` serve different roles. **Preview success is not proof every colleague has accommodation.**[S3][S4]

## 🎯 Q&A: serve the whole team without leaving a colleague unallocated

### Q1: May one refundable breakfast rate be advertised for all mixed rooms?

No. Present each room's rates/amenities/cancellation/occupancy/totals. Approve room allocation, specific terms, aggregate budget and permitted alternatives without promoting one room's benefits to all.[S1]

MRT requires matching property/dates/currency/country/language/sales/travel/payment/billing shopping context and merchant of record. Display FX does not fix incompatible native quotes. Query context is not a nationality requirement; do not rewrite traveler facts.

One successful itinerary ID still requires original room/quote/intent mappings and native room-level verification. It does not prove every guest, payment or free group rollback.

### Q2: Why can availability and successful preview leave a guest unallocated?

Availability is request-specific. Any individual product need not fit the entire group. Use an appropriate recommendation combination or validate chosen products/static limits and exact allocation. Total-person arithmetic alone cannot validate a room/product.[S3][S4]

`occupancy_mismatch` identifies allocated/unallocated people; null indicates the requested allocation fits. v3.2 explicitly describes warning behavior without universally blocking creation and assigns responsibility for unstored extra guests. Current3.3-linked guidance recommends resolving before creation. **This enterprise policy never silently drops colleagues**: revise/preview, not API-nonblocking-as-approval.

Adult teams only here; family/extra-bed rules and endpoint/version DTOs require separate verification.

### Q3: May timeout or an initial retrieval404 trigger a fresh-reference full reorder?

No. Rapid says network/50x/unexpected responses can follow confirmed charged bookings. Retrieve by original `affiliate_reference_id`/email or returned itinerary/retrieve link; visibility can lag and404 is not universal failure.[S2]

The guide describes checking after90 seconds without a response, identical-detail/same-reference retransmission in its specified branch, already-exists recovery and retrieval for30 minutes before support. These are vendor operational instructions, not measured P95, success or automatic refund promises.

This study does not verify every fault/cross-room change/cancellation atomicity. Do not repair one room by freshly rebooking/canceling the whole party. Independent bookings need explicit partial-success, residual-budget and approval handling.

## 🧭 People→rooms→conditions→team approval→native evidence

[MRT structural preflight](../reports/2026-12-31-commerce-peer/study.html#team-multi-room) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/team-multi-room/architecture.svg)

```mermaid
flowchart TD
    A["Adult team/dates/allocation/budget"] --> B{"Platform/procurement path?"}
    B -->|Rapid MRT| R["Shared context/MoR, ≤8 rooms, individual terms"]
    B -->|Demand3.3| D["Complete guest request, products and exact allocation preview"]
    B -->|Separate bookings/TMC| T["Explicit non-atomic risk/contracts/owner"]
    R --> P["Current room quotes and team approval"]
    D --> P
    T --> P
    P -->|Missing guests/terms/evidence| H["Revise/preview/review, not silent truncation"]
    P -->|Actual contract satisfied| C["Native booking and room readback"]
    C --> F["Rooms/orders, payment and servicing separately"]
```

```mermaid
flowchart LR
    E["Employee references / adult allocation"] --> I["Approved team intent"]
    I --> Q["MRT or Demand adapter, no mixed DTOs"]
    Q --> P["Per-room price/meal/cancel/occupancy"]
    P --> C["Current price check / preview"]
    C --> B["Original-reference booking"]
    B --> R["Itinerary/order and room evidence"]
    R --> L["Durable guest/room/quote mapping"]
    L --> F["Budget/ERP/payment/recovery"]
```

```mermaid
sequenceDiagram
    participant U as Travel coordinator
    participant A as Team travel agent
    participant P as Native OTA API
    U->>A: Adult team, exact rooms and budget
    A->>P: Supported occupancy and shared-context search
    P-->>A: Individual prices/meals/cancellation/options
    A-->>U: Per-room conditions, team total and allocation gaps
    U->>A: Approve exact combination/scope
    A->>P: Current price check or exact-product/allocation preview
    P-->>A: Actual room/allocation result
    A->>P: Original reference and approved booking
    alt Unknown outcome
        A->>P: Original-reference/native retrieval, not a fresh reorder
    else Native success
        A->>P: Reconcile original room intentions
    end
    A-->>U: Confirmed rooms/payment separately; owned uncertainty
```

## 📊 Platform/execution matrix

| Path | Fit/access | Authority/execution | Integration/TCO |
|---|---|---|---|
| Rapid MRT | One property/shared context, mixed room/rate types | Eight-room total, same MoR, individual terms/refs | Availability fanout, MRT price check/session, booking/retrieval [S1][S2] |
| Demand current3.3 guide | Products/recommendation and allocation | Exact preview; outside-recommendation products require checks | Version/endpoint DTOs, previews and guest-room mappings [S4] |
| Separate native bookings | MRT not applicable and explicitly accepted | Independent transactions/partial success, no atomic group undo | Separate quotes/approval/refs and residual recovery |
| TMC/human team procurement | Real group contracts/complex unsupported arrangements | Contract/owner responsibility; API room cap is not hotel group policy | Contract, rooming governance and labor costs separately |

Keep native link/session tokens opaque and protected. Omitted sample fields do not establish free stays or absent payment requirements.

## 🧪 Team completeness, terms and costs

Measure complete/correct allocation, terms, original-request recovery, duplicate/wrong bookings and cost. A successful itinerary or preview is not a common denominator for all guests, payments and satisfaction.

`C = actual per-room prices/fees/payment terms + search/price checks/previews + booking/servicing + budget/ERP reconciliation + uncertainty/review`. Do not multiply a single rate or already-inclusive stay totals again.

| Data | Status/provenance |
|---|---|
| Actual stays/bookings/payments, conversion, P95, errors/duplicates and TCO | not_measured / JSON null |
| Rapid8-room/shared-context/recovery rules | Official protocol, not performance |
| Demand allocation/preview | Versioned/current documentation, not bookings |
| Numeric official_list_price / cheapest ranking | Partner terms unverified / not provided |

[Seven cards](../reports/2026-12-31-commerce-peer/team-multi-room/index.en.html) and preflight check hypothetical Rapid structure only: eight/nine boundary, context/MoR and terms. No token parsing, native reference-cardinality/occupancy validation or production booking/payment authorization.

**Capability watch**: MRT and current Demand3.3-linked allocation guidance. Different warning/advice wording is not evidence that a new API technically blocks everything. Account enablement, release-day/popularity unverified.

## 🛠️ Production checklist

- [ ] Preserve the full adult team and approved allocation, not inferred link counts.
- [ ] Verify all MRT shared context, property/MoR and eight-room total.
- [ ] Do not rewrite traveler/payment facts or display FX to repair quotes.
- [ ] Present/approve each room's price/meals/cancellation/payment conditions.
- [ ] Preserve native correlation refs without treating them as names/authority.
- [ ] Validate Demand products/recommendations/allocation per actual version/endpoint.
- [ ] This policy blocks missing guests; preview success is not full-team compliance.
- [ ] Refresh native price-check/session/preview after relevant changes.
- [ ] One itinerary is not payment or free atomic group rollback.
- [ ] Recover timeout/50x/404 with original request/reference, not fresh full bookings.
- [ ] Separately approve splits/cancellation/changes/compensation and residual budgets.
- [ ] Protect personal data/auth/tokens when sending necessary support transaction references.

### Official sources

- [S1 · Rapid MRT, room conditions and total-room validation](https://developers.expediagroup.com/rapid/lodging/booking/multi-room-type?locale=en_US)
- [S2 · Rapid original-reference recovery](https://developers.expediagroup.com/rapid/lodging/reference/handle-booking-reqs/)
- [S3 · Demand v3.2 allocation/warning semantics](https://developers.booking.com/demand/docs/accommodations/v3.2/occupancy-allocation)
- [S4 · Current3.3-linked allocation guide](https://developers.booking.com/demand/docs/accommodations/occupancy-allocation)

Original AI-assisted study, not actual rates, stock, reservations or payment.
