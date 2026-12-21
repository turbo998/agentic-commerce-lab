# Business travel ancillary agents: seats, extra bags and corporate policy

**Language**: English | [中文](business-travel-seat-baggage-ancillary-selection-faq.md)  
**Shift**: December21,2026 · Round9  
[H5](../reports/2026-12-21-commerce-selection/travel-ancillary/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/travel-ancillary/index.en.html)

## ① 📌 Conclusions

**A booked flight does not establish that seats and extra bags were purchased for every segment.** Map traveler, segment, included allowance, paid service, policy budget and actual document/service outcome. Selected UI is not booked inventory.

| Path | Consider first for | Required verification |
|---|---|---|
| Duffel Flights + Ancillaries component | Managed content and a custom travel experience | Airline/offer seat/bag support; selection events are not booking commands |
| Travelport JSON Air | Existing GDS/NDC agency servicing | Source/carrier/initial versus existing booking/workbench/payment/EMD |
| Amadeus Enterprise | Existing enterprise contracts or required enterprise capability | Current onboarding/content/servicing contracts, not old Self-Service tutorials |
| TMC/human service | Unsupported APIs and complex exceptions | Explicit owner and incomplete items, not invented automated success |

No searches, bookings, seats or payments executed. Coverage/success/latency are `not_measured`. Listed fees are official units, not an actual invoice.

## ② 🎯 Q&A

### Q1: Why not copy seat12A to every traveler?

Duffel seat maps are offer-scoped; an offer can have several segments, and purchasable seat services relate to passengers. Not all airlines/offers support selection, including some mixed-carrier offers.[S1] A preference is not a hold or a reusable service ID across passengers/segments.

Extra bags likewise reference `segment_ids` and `passenger_ids`. Purchased bags appear in order `services`, not only included `baggages`; combine the two for a complete view without buying/counting twice.[S2]

Check included allowance, quantity, amount/currency and corporate policy for the actual traveler/segment. Business travel does not authorize every upsell. Route sensitive traveler requirements through explicitly authorized servicing, not conversational inference.

### Q2: Do onPayloadReady or a Seat Book response mean ticketed-with-seat?

Duffel can emit `onPayloadReady` per ancillary selection flow: bags then seats can emit twice. Its guide says to create the order only after the user indicates readiness.[S3] Maintain a draft; validate final price/scope server-side and execute one corresponding business command. UI events must not directly purchase flights.

Travelport Seat Book adds a selection to a workbench, with support varying by GDS/NDC, carrier and workflow stage. A separate request is needed per segment. Supported GDS seat modifications replace the old assignment on successful commit; add-collect needs Add Payment in the same workbench. Do not extend these conditions to unsupported NDC paths.[S4]

Other ancillaries use Ancillary Book after Shop and, for NDC, Price; payment may also be needed in the same workbench. Seats use Seat Book.[S5] Track flight, seat, bag and payment/EMD independently. A pending seat neither erases a successful ticket nor authorizes buying it again.

### Q3: Can we budget only a few dollars per booking?

Duffel publicly lists **$3/confirmed order**, Managed Content **1% of total order value**, **$2/paid ancillary**, and **$0.005/excess search** above a monthly1500:1 search-to-book ratio; FX can add fees when conversion applies.[S6]

These are platform fees, not airline seat/bag prices. Component markup changes customer display, not the underlying Duffel ancillary price; merchants remain responsible for collecting correctly.[S3] Align traveler consent, corporate budget and transparent markup.

Amadeus's current site states its Self-Service portal was decommissioned on July17 and is now Enterprise-only.[S7] Old Seatmap/Flight Offers examples do not establish current self-serve production onboarding or historical prices. Confirm enterprise access/contracts and required content first.

## ③ 🧭 Architecture

Select actual transaction and servicing capability, not just a seat map UI.

```mermaid
flowchart TD
    A["Corporate seats/bags"] --> B{"Current ticketing/content channel"}
    B -->|Managed/custom experience| D["Duffel offers/seats/services"]
    B -->|GDS/NDC agency| T["Travelport source/workflow capability"]
    B -->|Amadeus agreement| M["Enterprise access/capability"]
    D --> G["Traveler/segment/included allowance/final price"]
    T --> G
    M --> G
    G --> C{"API and policy support?"}
    C -->|Yes| E["Idempotent scoped execution"]
    C -->|No/unknown| H["Explicit pending and TMC/human"]
```

Preferences/policy control execution; suppliers own inventory and travel documents.

```mermaid
flowchart LR
    U["Traveler preference/corporate approval"] --> P["Per-traveler/segment policy budget"]
    O["Current offer/seat map/services"] --> D["Selection draft"]
    P --> D
    D --> V["Reprice/scope/service-ID mapping"]
    V --> B["Unique booking/workbench command"]
    B --> A["Original flight/service/payment facts"]
    A --> R["Separate ticket/seat/bag receipt"]
    R --> X["Expense records and human recovery"]
```

Two selection events do not create two tickets.

```mermaid
sequenceDiagram
    participant Traveler
    participant UI
    participant Gate as Server control
    participant Supplier
    Traveler->>UI: Select bags
    UI-->>Gate: Update draft, no booking
    Traveler->>UI: Select seats
    UI-->>Gate: Update draft again
    Traveler->>Gate: Confirm current total/scope
    Gate->>Supplier: Contract-compliant offer/service/price checks
    alt Outside approval or unavailable
        Gate-->>Traveler: Reconfirm/alternative/human
    else Supported and authorized
        Gate->>Supplier: Idempotent booking or workbench/payment
        Supplier-->>Gate: Original order/service/document states
        Gate-->>Traveler: Per-item success or explicit pending
    end
```

## ④ 📊 Selection matrix

| Path | Fit/ecosystem | Integration effort | Risk/coverage boundary | Fee/API costs |
|---|---|---|---|---|
| Duffel API + component | Custom travel frontend/managed content | Offers/seat maps/services/server booking/reconciliation | Not every airline/offer; repeated selection events; displayed is not collected | `official_list_price`: $3/order, Managed1%, $2/paid ancillary, excess searches |
| Travelport JSON Air | Existing agency/GDS/NDC | Workbenches/source-specific flows/documents | Initial/post-booking/source differences; commit/payment/EMD | Actual enterprise/agency contract, `not_measured` |
| Amadeus Enterprise | Enterprise travel/existing channels | Enterprise onboarding/API/content/servicing | Old Self-Service is not current access | Contract quote; no verified universal rate |
| TMC/human | Unsupported/complex cases | Tickets/state/reconciliation handoff | Handoff is not API completion | Service/review/recovery TCO |

Build a carrier/route/source/ancillary/servicing matrix for the customer's actual travel profile. No coverage, booking-success or ancillary-conversion percentage is claimed without real bookings.

## ⑤ 🧪 Cost illustration, validation plan and seven cards

Synthetic month:100 confirmed orders, $50000 Managed Content value,100 paid ancillaries,200000 searches; assume listed rates apply and no FX. USD.[S6]

```text
Orders:100×$3=$300
Managed Content:$50000×1%=$500
Ancillary platform fees:100×$2=$200
Excess searches:max(0,200000-100×1500)×$0.005=$250
Total platform fees:$1250
Excludes airfare/carrier seat-bag prices, payment/tax, travel platform/model/human/servicing
Workload synthetic; rates official_list_price; actual TCO/conversion/p95 not_measured
```

[H5](../reports/2026-12-21-commerce-selection/travel-ancillary/workbench.html) covers repeated selection, separate purchased bags and uncommitted workbenches. [Cards](../reports/2026-12-21-commerce-selection/travel-ancillary/index.en.html) are architecture readiness, not a benchmark.

**Daily watch**: This shift read the actual Amadeus Enterprise-only notice in a browser, not just a search index. Current Travelport docs describe conditional GDS seat modification, not universal NDC support.[S4][S7] No verified same-day launch was found; do not invent momentum or performance.

## ⑥ 🛠️ Launch checklist

- [ ] Verify source/carrier/offer/initial versus post-booking capability.
- [ ] Bind traveler/segment/service ID/currency exactly.
- [ ] Combine included bags and purchased services without duplication.
- [ ] Distinguish unsupported/unknown from purchasable.
- [ ] Selection events update drafts, not orders.
- [ ] Final total includes services, markup and applicable fees.
- [ ] Corporate policy/traveler approval cover current scope.
- [ ] Reconfirm out-of-scope price/service changes.
- [ ] Read back workbench addition/commit/payment/documents separately.
- [ ] Respect Seat Book versus Ancillary Shop/Price/Book differences.
- [ ] Recover safely; a pending seat does not justify another flight purchase.
- [ ] Persist per-item success/failure/human-pending into expenses and support.
- [ ] Budget paid-ancillary/search/FX fees separately.
- [ ] Minimize traveler data; paid/production trials require separate authorization.

**Official sources, accessed December22 BJT**

- [S1 Duffel seats](https://duffel.com/docs/guides/adding-seats)
- [S2 Duffel bags](https://duffel.com/docs/guides/adding-extra-bags)
- [S3 Component/events/markup](https://duffel.com/docs/guides/ancillaries-component)
- [S4 Travelport Seat Book](https://support.travelport.com/webhelp/jsonapis/airv11/content/air11/Seats/APIRef_SeatBook.htm)
- [S5 Travelport Ancillary Book](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Ancillaries/APIRef_AncillaryBook.htm)
- [S6 Duffel pricing](https://duffel.com/pricing)
- [S7 Amadeus current notice](https://developers.amadeus.com/), read live in browser, not authenticated API/production acceptance.

Unchanged official Duffel SVG identifies the product, with source/hash provenance; no endorsement. AI-assisted research, no actual travelers/bookings.
