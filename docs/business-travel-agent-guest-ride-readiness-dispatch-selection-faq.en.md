# Business-travel agents: a flexible ride invitation is not a waiting driver

[中文](business-travel-agent-guest-ride-readiness-dispatch-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no rider details were submitted, invitation/message sent, ride dispatched, transfer booked or payment made. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: A meeting may finish late, so a corporate travel agent arranges a ride the guest can request when ready. It must distinguish **approved transportation, invitation, actual dispatch, accepted driver, completed trip and billed fare**.

- **Uber Guest Rides** separates on-demand, scheduled and flexible modes. Omitting scheduling information means **request immediately**, not “save an unspecified future ride.”[1]
- **Uber flexible dispatch** starts preparing a driver dispatch when the rider is ready within the allowed day/window. The documented 200 response is not a driver-assignment or completion receipt.[2][3]
- **Amadeus Transfers** documents search/offer → booking → cancellation for pre-arranged transport, with actual pickup-time/quote/terms. It is not documented as the same rider-ready invitation model.[5]

Choose the mode that matches the customer's readiness and company authority. Do not promise a waiting car from a sent invitation or silently replace a flexible request with an immediate dispatch.

**Scope/qualification**: Uber evidence is Guest Rides **v1**, organization-scoped endpoints and `guests.trips` authorization. Amadeus evidence is its official **v1 transfer-booking tutorial**, last updated **October 23, 2025**, using test examples—not proof of production market/provider eligibility. Lyft official pages returned 403; specific API/window/fare equivalence remains **unknown**, not established by search snippets. No January 1 new release or live ride was verified.

## 2. Business and architect Q&A

### Q1: What exactly has been arranged when a flexible trip is created?

Uber lets a guest receive instructions for requesting a ride on a pickup day or within supported redemption-window configuration. That differs from an immediate request and from a fixed scheduled timestamp. An omitted mode/date must not default an AI planning conversation into on-demand execution.[1][4]

Creating the native object can send rider communications. It is an outbound commercial action requiring the correct guest, organization, locations, product, timing and approved payer policy—not a harmless local draft.

The guest does not need an Uber account, but the coordinator/application still needs the actual organization authorization.[6] A phone number for rider communication is not a blanket grant to charge another organization or notify arbitrary contacts.

Keep the rider's readiness confirmation distinct from the company's budget/service approval. A supported coordinator may dispatch on the guest's behalf when ready; the architecture should not invent a mandatory app account or assume every guest must click a link personally.

### Q2: Does dispatch success prove that a driver and final price exist?

No. Uber's flex dispatch guide says it starts preparing dispatch and recommends retrieving the current trip for price/ETA details. It errors if the guest already redeemed the ride or the request is expired/wrong type/outside its valid time.[2] Read the original request before creating a replacement after an ambiguous error.

The trip reference exposes driver data only in specified states such as accepted/arriving/in-progress/completed; vehicle information is absent before dispatch. Final fare/currency fields are populated only after terminal states.[3] Missing values are not a free ride or a driver already waiting.

Use the actual estimate, valid `fare_id` and expiry where applicable for upfront pricing; an estimate ID does not lock every future invitation indefinitely. The estimate endpoint also distinguishes scheduling fields and flexible redemption windows.[1][4]

The endpoint requires `guests.trips`; third-party app requests also need the actual organization header. Bind that from trusted company context, not guest-supplied text. Final trip, cancellation/other charges and corporate billing must be reconciled separately.

### Q3: When should the agent choose a pre-arranged transfer instead?

When the required service has a defined pickup time/provider and the actual offer fits. Amadeus's tutorial separates Transfer Search, Transfer Booking and Transfer Management. A search result is not the booked reservation.[5]

The guide describes TAXI prices as estimated, includes provider terms/cancellation rules and shows a **pickup-time-changed warning**. Read the actual returned time rather than repeating the requested one. Optional extras have their own inclusion/bookability fields; don't promise waiting time or extras are free.

After customer/company approval, the authorized backend books the selected offer and retains the actual reservation identifiers. A reservation confirmation does not establish a live driver-location capability in the cited tutorial; that integration remains unverified. Do not copy test dates, payment details or sample prices into a production promise.

For Lyft Concierge, official body access was unavailable during this round. A real technical comparison requires its current approved API/contract/region documentation. We do not infer flexible windows, locked fares, cancellation fees or language guarantees from cached excerpts.

## 3. Decision and transportation architecture

```mermaid
flowchart TD
    A[Agent asked for a ride after uncertain meeting end] --> B[Bind guest company payer locations and readiness policy]
    B --> C{Desired transport mode}
    C -->|Ready now| D[Approved on-demand request]
    C -->|Specific pickup time| E[Scheduled or actual pre-arranged transfer offer]
    C -->|Guest chooses when ready| F[Supported flexible invitation/window]
    F --> G[Guest ready or authorized coordinator dispatch]
    D --> H[Read actual request and driver state]
    E --> H
    G --> H
    H --> I[Actual trip/reservation outcome]
    I --> J[Final fare charges and corporate billing separately]
```

```mermaid
flowchart LR
    U[Guest readiness] --> A[Corporate travel agent]
    A --> C[Control plane<br/>Company Guest Payer Mode Locations Time Approval]
    C --> B[Uber Guest v1<br/>Flexible request then valid dispatch]
    C --> T[Amadeus Transfers<br/>Actual time/quote offer then booking]
    C --> X[Lyft alternative<br/>Current technical evidence unknown]
    B --> R[Transportation data plane<br/>Request Reservation Driver Trip state]
    T --> R
    R --> N[Correct rider/coordinator notifications]
    R --> F[Actual terminal fare and corporate billing]
    N --> V[Commercial outcome reconciliation]
    F --> V
```

```mermaid
sequenceDiagram
    participant U as Guest
    participant A as Travel agent
    participant H as Company coordinator
    participant P as Transport platform
    U->>A: Need transport when meeting finishes
    A->>H: Approve payer mode locations and valid window
    H-->>A: Exact authorized transport plan
    A->>P: Supported flexible request if chosen
    P-->>U: Native rider instructions
    U-->>H: Ready to travel
    H->>P: Authorized dispatch if applicable
    P-->>H: Dispatch acceptance only
    A->>P: Read actual driver and current request
    A->>P: Read final trip/fare and billing outcome
    A-->>U: Real status, not an invented waiting-driver guarantee
```

## 4. Platform/mode selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Uber Guest flexible | Guest decides readiness within supported day/window | Invitation versus dispatch; already-redeemed race; final fields later | v1, actual org/application scope and service eligibility | Native fare/fees, messages, state and exception support |
| Uber Guest on-demand/scheduled | Ready-now or known-time request | Missing scheduling creates immediate request; estimate validity and actual driver state | Same provider but different approved mode | Actual fare, scheduling/cancellation terms and monitoring |
| Amadeus pre-arranged transfer | Known pickup/service provider and offer | Estimated TAXI prices; changed pickup warnings; reservation not live driver proof | v1 tutorial; production access/provider/market must be qualified | Supplier quote/extras/terms, booking and reconciliation |
| Lyft Concierge candidate | Alternative pending current official body/contract verification | **Unknown** detailed mode/window/fare/API behavior in this round | Official pages returned 403; not technically ranked as equivalent | **Unknown** fees/eligibility; obtain actual provider terms |

No same-scope `official_list_price`, driver-availability SLA, missed-ride reduction or fare saving was verified. Do not copy vendor marketing percentages into this architecture study.

## 5. Measurement plan and visual study

Planned cases: missing schedule fields; flexible invitation not redeemed; coordinator/guest dispatch race; expired window; no driver data yet; final fare unavailable; provider changed pickup time; estimated TAXI quote; and unknown alternative-provider capability.

| Measure | Value | Evidence class |
|---|---|---|
| Correct mode/readiness/org and actual trip state | `null` | `not_measured` |
| Completed rides, duplicate requests, cancellations and P95 | `null` | `not_measured` |
| Universal corporate-ride unit price | Unverified | Not `official_list_price` |
| Invitation/dispatch cases and budgets | Architectural | `synthetic` |

`C_ground = model/plan + company approval + native invitation/request + dispatch/state monitoring + actual fare/exception reconciliation`. Sent messages and created requests are not completed-ride counts.

[Interactive H5](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/guest-ride-readiness-dispatch/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind guest/coordinator/company/payer separately.
- [ ] Approve explicit on-demand, scheduled or flexible mode.
- [ ] Never let absent scheduling silently dispatch a future request now.
- [ ] Treat invitation creation/notifications as outbound actions.
- [ ] Verify actual org/application scope and supported region/product.
- [ ] Respect pickup day/redemption window and rider readiness.
- [ ] Re-read the original request after already-redeemed/ambiguous outcomes.
- [ ] Do not fabricate driver/fare fields that aren't populated.
- [ ] Verify estimate/fare validity and actual final billing.
- [ ] Review transfer pickup-time warnings, extras and cancellation terms.
- [ ] Keep unverified alternative-platform claims explicitly unknown.
- [ ] Distinguish invitation, dispatch, trip completion and payment receipts.

### Official evidence

1. [Uber Guest request modes, rider and communication fields](https://developer.uber.com/docs/guest-rides/guest-ride-api-build-guide/requesting-a-trip)
2. [Uber flexible dispatch scope and current-trip follow-up](https://developer.uber.com/docs/guest-rides/references/api/v1/guest-trips-request_id-dispatch-post)
3. [Uber current trip, driver-state and terminal-fare fields](https://developer.uber.com/docs/guest-rides/references/api/v1/guest-trips-request_id-get)
4. [Uber estimates, fare validity and scheduling/window inputs](https://developer.uber.com/docs/guest-rides/references/api/v1/guest-trips-estimates-post)
5. [Amadeus official Transfers tutorial and offer/booking distinction](https://amadeus4dev.github.io/developer-guides/resources/cars-transfers/)
6. [Uber Guest overview and account-free guest scope](https://developer.uber.com/docs/guest-rides/introduction)

AI-assisted synthesis. No real guest data, transport request or payment was tested; corporate travel and provider owners must verify live eligibility and commercial terms.
