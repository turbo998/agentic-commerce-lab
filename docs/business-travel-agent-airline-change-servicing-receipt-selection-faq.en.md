# Flight-disruption agents: reporting an accepted change is not the same operation as accepting it with the airline

[中文](business-travel-agent-airline-change-servicing-receipt-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no booking, airline acceptance, ticket, support contact, refund or payment was operated. Commercial KPIs and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: An airline changes an employee's flight. A travel agent must compare the original approved itinerary with the actual proposed replacement, obtain the appropriate traveler/company decision and use the correct servicing owner—not merely mark an internal case “accepted.”

The distinctive Duffel v2 boundary is explicit: its AIC **Update** endpoint is for a merchant-own-IATA booking that Duffel cannot accept programmatically. The merchant must first resolve the change externally, then report the action taken. It is not a substitute for the separate **Accept** action.[1][2]

- **Duffel**: Inspect the particular airline-initiated change's `available_actions`, current order and servicing responsibility. Native accept and externally performed action reporting have different effects.[1][2]
- **Travelport**: Select the actual product/carrier workflow. Smartpoint Cloud NDC processing, legacy Universal API acknowledgment and provider-specific segment scope are not interchangeable.[3][4]
- **Amadeus Self-Service**: Ticketed changes depend on the contracted consolidator; a search/reservation API is not full post-ticketing servicing authority.[5]

**Dated development**: Travelport's official guide states the agency NORM setting and NDC status behavior changed from **February 5, 2026**; earlier bookings may still have the older ZK status until modified.[3] This is a documented operational change, not a January 1 launch. No same-day release was verified.

## 2. Business and architect Q&A

### Q1: What exactly can the agent conclude from an AIC object?

Duffel records original `removed` and replacement `added` slices/segments; replacement IDs may change. Bind the decision to those current references, travelers, actual flight dates, connections, baggage/seats and resulting service scope—not a cached array position.[1]

`action_taken` records accepted/cancelled/changed handling. The PATCH update is specifically the record-after-external-servicing route under its stated own-IATA/programmatic-limit conditions. The separate POST accept action accepts an eligible change; use the actual advertised action and do not invent a fallback by setting the reporting field.[1][2]

The associated `travel_agent_ticket` is nullable and marked **preview** in the rendered reference for some changes taking time. Null does not prove no outstanding servicing. Preserve original operation/support references and read current order/ticket outcomes before declaring travel ready.

### Q2: Does a normal segment status prove the traveler approved and the ticket was reissued?

No. Travelport's NDC guide explains automatically reflected airline changes, updated flight details and queues. Accepting supported changes can remove warnings/change segment status, while ticket revalidation or reissue varies by airline and disruption.[3] An HK label is not a universal ticket-servicing or customer-approval receipt.

For modification/refund, the same guide describes carrier-dependent waiver support and cases requiring direct airline handling. A nonzero difference must not be overwritten to create a fictional free exchange. Do not promise a universal delay threshold, refund amount or compensation rule.

Its canceled-held-booking section and FAQ use inconsistent wording about required action after time-limit expiry. Do not invent a universal automatic/acceptance policy from that conflict; verify the exact carrier/product case with the servicing owner.[3]

The legacy Travelport Universal API has another scope issue: acknowledgment can affect all segments/providers when called at the whole-record level, and Worldspan supports all-segment rather than individual-segment status changes. Galileo can remove stored fares associated with updated segments.[4] A decision for one disrupted leg must not accidentally authorize record-wide handling.

### Q3: When should platform selection favor native servicing versus the TMC/consolidator?

Use native operations only when the specific booking, carrier, agency qualification and requested action support them. Amadeus's official Self-Service FAQ says ticket-issued modifications require contacting the consolidator and refunds are handled offline; the agreement must actually include the required servicing.[5]

The agent proposes acceptance, an alternative or a handoff. The deterministic commercial control binds the original booking, current AIC/replacement, agency/customer scope, traveler/company approval, provider-backed change quote if required and any new payment/refund authority.

Keep acceptance, ticket fulfillment, ancillary handling, supplier refund and customer payment separate. If the result is uncertain, preserve the original association and ask the authorized servicing owner to reconcile it; do not create another ticket, refund or “accepted” record merely to clear the work queue.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Airline changes approved corporate itinerary] --> B[Read current original and replacement scope]
    B --> C{Supported servicing path}
    C -->|Duffel advertises accept| D[Traveler decision and native accept]
    C -->|Own-IATA external handling| E[Authorized carrier servicing then report action]
    C -->|Travelport| F[Exact product carrier and segment scope]
    C -->|Amadeus Self-Service ticketed| G[Contracted consolidator handoff]
    D --> H[Verify booking and required ticket/ancillary outcome]
    E --> H
    F --> H
    G --> H
    H --> I[Separate financial receipts and truthful traveler status]
```

```mermaid
flowchart LR
    N[Airline notification] --> A[Agent explains original versus replacement]
    A --> C[Control plane<br/>Order AIC Agency Traveler approval Action scope]
    C --> D[Duffel<br/>Native accept or external-action reporting]
    C --> T[Travelport<br/>NDC workflow or provider-specific acknowledgment]
    C --> M[Amadeus<br/>Consolidator servicing owner]
    D --> R[Data plane<br/>Booking history Ticket Ancillary references]
    T --> R
    M --> R
    R --> P[Independent payment refund and company records]
    R --> V[Servicing completion or pending case]
    P --> V
    V --> C
```

```mermaid
sequenceDiagram
    participant U as Traveler or company approver
    participant A as Travel agent
    participant C as Commercial control
    participant P as Booking platform
    participant S as Carrier or consolidator
    A->>P: Read current AIC and affected booking
    P-->>C: Added removed actions and servicing facts
    C-->>U: Current replacement and unresolved service/cost changes
    U->>C: Approve exact supported decision
    alt Native acceptance available
        C->>P: Perform supported accept
    else External handling required
        C->>S: Authorized servicing handoff
        S-->>C: Evidence of actual handling
        C->>P: Report completed external action where supported
    end
    C->>P: Read booking and ticket/ancillary outcome
    C-->>U: Ready or pending with separate funds status
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Duffel v2 native AIC accept | Specific supported change; existing Duffel order | Current actions and replacement IDs; acceptance still requires actual outcome checks | Airline/order-specific; no blanket servicing equivalence | Platform/booking contract, servicing work, state and exceptions |
| Duffel external-action update | Stated own-IATA and unsupported-programmatic acceptance case | Report only after actual external handling; not a substitute accept/refund operation | Merchant/airline servicing responsibility | Agency/carrier service, evidence reconciliation and support |
| Travelport Smartpoint NDC | Existing qualified agency workflow | Airline-specific ticket/waiver behavior; current status is not all evidence | Product/PCC/NORM prerequisites; desktop/version differences | Agency contract, supported service actions, ticketing and review |
| Travelport Universal API acknowledgment | Existing legacy integration | Whole-record/provider scope; provider-specific limitations and stored-fare changes | Not the same API as Smartpoint Cloud or current JSON TripServices | Legacy integration, provider constraints and recovery work |
| Amadeus Self-Service + consolidator | Search/booking with contracted post-ticketing support | Ticketed servicing and refunds not generic Self-Service modifications | Market/consolidator agreement and actual service owner | API, consolidator/carrier, gateway and manual exceptions |

No universal `official_list_price`, “free rebooking” or measured handling-time ranking was verified. Select on accountable servicing and recoverable business outcomes.

## 5. Measurement plan and visual study

Planned cases: external update before actual acceptance; changed segment IDs; only one leg approved but record-wide acknowledgment proposed; booking status updated while ticket servicing remains pending; carrier waiver unsupported; and an uncertain accept response.

| Measure | Value | Evidence class |
|---|---|---|
| Correct servicing route and approved segment scope | `null` | `not_measured` |
| Travel-ready completion, duplicate tickets, P95 | `null` | `not_measured` |
| Universal per-AIC handling fee | Unverified | Not `official_list_price` |
| Cases and budgets | Architectural | `synthetic` |

`C_AIC = event/current-order retrieval + model explanation + actual carrier/TMC servicing + ticket/ancillary reconciliation + financial exceptions`. A cleared queue or updated AIC field is not a measured travel-ready outcome.

[Interactive H5](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/airline-change-servicing-receipt/index.en.html).

## 6. Commercial launch checklist

- [ ] Preserve original booking, current AIC and changed slice/segment associations.
- [ ] Read actual available actions and agency/IATA servicing ownership.
- [ ] Bind traveler/company approval to the current replacement and scope.
- [ ] Never substitute an external-action reporting field for native acceptance.
- [ ] Record real external handling before updating its status.
- [ ] Treat nullable preview support fields as unknown, not complete.
- [ ] Verify product/provider acknowledgment scope before touching one or all legs.
- [ ] Verify required ticket revalidation/reissue and ancillary outcomes.
- [ ] Escalate unsupported waiver/refund cases rather than forcing zero amounts.
- [ ] Resolve conflicting documentation with the actual servicing owner.
- [ ] Reconcile original uncertain operations before new ticket/refund attempts.
- [ ] Separate traveler readiness from payment/refund and work-queue status.

### Official evidence

1. [Duffel v2 AIC schema and external-action update](https://duffel.com/docs/api/v2/airline-initiated-changes)
2. [Duffel v2 separate native accept action](https://duffel.com/docs/api/v2/airline-initiated-changes/accept-airline-initiated-changes)
3. [Travelport Smartpoint Cloud NDC disruption workflow](https://support.travelport.com/webhelp/smartpointcloud/Content/SPC/OCN.htm)
4. [Travelport Universal API acknowledgment scope and exceptions](https://support.travelport.com/webhelp/uapi/Content/Booking/Modify/Schedule_Changes/Accepting_All_Schedule_Changes.htm)
5. [Official Amadeus Self-Service servicing/consolidator FAQ](https://amadeus4dev.github.io/developer-guides/faq/)

AI-assisted synthesis. Duffel's native-accept operation and preview badge were verified in isolated headless Edge because the static page places large examples before the operation. No travel or financial API call was executed. TMC/carrier and payment owners must review.
