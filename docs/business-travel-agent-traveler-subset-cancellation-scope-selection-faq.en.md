# Business-travel agents: a partial refund is not permission to cancel only one traveler

[中文](business-travel-agent-traveler-subset-cancellation-scope-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no reservation divide, cancellation quote/confirmation, ticket, credit or refund was operated. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: One employee can no longer travel, but colleagues on the same booking must keep their flights. The agent's approval must name the actual traveler/segments, not merely the shared booking reference.

- **Travelport reservation divide** can move selected travelers to a new child reservation. Travelers omitted from the request remain on the parent. Divide is a separate operation, not cancellation.[1]
- **NDC support is channel/carrier-specific**. The API reference directs NDC divide to Smartpoint Cloud; the NDC plugin guide documents conditional divide restrictions, while a Cloud cancellation page still warns that all travelers must be canceled together.[1][2][3]
- **Duffel's cited v2 cancellation request is order-scoped**; the documented body has `order_id`, not a passenger-subset selector. A passenger ID on an airline-credit result is not cancellation targeting.[4][5]

Choose a verified supported divide/servicing path or authorized TMC handling. Do not execute a broader cancellation just because the requested subset is unsupported.

**Version/availability**: Travelport evidence is JSON Air **v11** plus explicitly named NDC plugin/Smartpoint Cloud help families; confirm the actual PCC/carrier/channel. Duffel evidence is **v2**. CFAR terms below were last updated **May 23, 2024**, not a new release or proof of current merchant enrollment.[6] No January 1 same-day release or live airline servicing was verified.

## 2. Business and architect Q&A

### Q1: Is dividing the reservation the same as canceling that person's ticket?

No. Travelport's divide operation removes the specified traveler identifiers from the original reservation into a new one; unsent travelers remain on the parent. The response is a child reservation, and divide receipts contain child and parent locators.[1]

After an authorized divide, retrieve and verify **both** reservations: the correct travelers, retained flights and linked locators. Then obtain the applicable cancellation/change quote for the actual resulting target. A successful divide does not establish ticket cancellation, a fare refund or a new approved itinerary.

The NDC plugin guide says a divide request cannot combine other changes, only one child is created at a time, and child files cannot be divided again. It also documents infant/primary-traveler association and name-entry restrictions.[2] Do not split repeatedly or alter passenger identity as a workaround.

The employee can authorize their own requested servicing only within the organization's rules. Agency connection/PCC permission is another gate; it does not imply consent to cancel colleagues' tickets.

### Q2: Which Travelport route should an agent actually use?

Keep the product surfaces separate. The JSON Air divide reference says only Smartpoint Cloud should currently divide an NDC booking.[1] The NDC plugin modification guide conditionally permits divide for supported carriers, with booking eligibility and other constraints.[2] The cited Smartpoint Cloud Cancel page separately says its multi-passenger cancellation flow cancels all travelers together.[3]

These pages do not establish a universal API or UI route that safely isolates a traveler for every NDC carrier. Record which channel/version, carrier and agency capability applies; if scope cannot be verified, route to authorized servicing without executing the broader cancellation.

Traditional/GDS cancellation also has segment-versus-ticket choices. Travelport documents canceling flight segments while taking no ticket action, and void/refund options with different effects. “Cancel all traditional reservations” can include hotel/car/passive content, while certain NDC/hotel API/rail segments are excluded.[3] A label containing “all” is not a safe shorthand for one employee.

### Q3: Can Duffel's refund quote or CFAR identify just the intended traveler?

The cited cancellation-create schema documents **only `order_id`** as its body selector. Check actual order `available_actions`, create an unconfirmed quote, and inspect scope, amount, destination and validity before separate confirmation.[4][5] Do not infer a passenger selector from an airline credit's `passenger_id`.

`refund_amount` can be unknown (`null`) or zero; neither changes cancellation scope. In applicable void cases, the total may span cash and reissued airline credit. Refund destination can differ, and the supplier/agency refund is not automatically a completed refund to the customer's card.[5] Confirm only the latest valid quote for the actual authorized order.

CFAR is a **different contractual product**, not a passenger-subset switch. The cited terms require purchase at booking for all passengers and all legs; exercising it cancels all legs, and paid add-ons are excluded from its refund basis. It is not insurance, cannot simply be added after booking, and has eligibility/exclusion/time limits.[6] A partial monetary refund does not mean only part of the traveling party was canceled.

If only one traveler is approved, stop before a whole-order/whole-party operation unless a supported isolated booking and matching authority have actually been established. Preserve everyone else's existing booking rather than buying replacement flights to repair an avoidable broad cancellation.

## 3. Decision and servicing architecture

```mermaid
flowchart TD
    A[Agent asked to cancel one traveler] --> B[Bind traveler segments booking and approval]
    B --> C{Verified subset servicing supported}
    C -->|Travelport supported divide| D[Separate authorized divide]
    D --> E[Read parent and child travelers tickets and locators]
    E --> F[Quote actual resulting cancellation target]
    C -->|Order-only or unknown NDC route| G[Authorized TMC review no broad cancellation]
    F --> H{Quote scope equals approval}
    H -->|No| G
    H -->|Yes| I[Confirm latest valid scoped quote]
    I --> J[Verify target cancellation and colleagues retained]
    J --> K[Separate supplier refund credit and customer money]
```

```mermaid
flowchart LR
    U[Employee request] --> A[Travel agent proposal]
    A --> C[Control plane<br/>Traveler Segment Company approval Agency/PCC]
    C --> T[Travelport<br/>Verified carrier/channel divide and linked bookings]
    C --> D[Duffel v2<br/>Order-scoped quote and actual available actions]
    C --> H[Authorized TMC<br/>Unsupported or ambiguous subset servicing]
    T --> Q[Actual target quote and separate confirmation]
    D --> Q
    H --> Q
    Q --> O[Airline reservation and ticket data plane]
    O --> R[Target canceled Others retained Refund/credit separate]
    R --> A
```

```mermaid
sequenceDiagram
    participant U as Employee
    participant A as Travel agent
    participant T as Authorized TMC/platform
    participant L as Airline records
    U->>A: Cancel my travel, keep colleagues
    A->>T: Read exact travelers tickets and supported channel
    T-->>A: Subset capability or manual servicing requirement
    A->>T: Separately authorized divide if supported
    T->>L: Divide only specified travelers
    T-->>A: Parent/child identifiers and actual membership
    A->>T: Quote actual isolated target
    A-->>U: Scope fees refund destination and expiry
    U-->>A: Approve exact supported cancellation
    T->>L: Confirm only authorized target
    A->>T: Read both bookings tickets and refund/credit
    A-->>U: Canceled target, retained colleagues and money status
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Travelport supported GDS divide + servicing | Isolate selected travelers before later action | New child identifiers; divide is not cancel/refund | JSON Air v11, agency access/PCC and actual ticket rules | GDS/TMC contract, divide/retrieve, servicing and reconciliation |
| Travelport NDC carrier/channel path | Conditional multi-traveler servicing | Conflicting help-family scope; carrier/name/infant/child restrictions | Verify exact plugin/Cloud capability; no universal API assumption | Carrier/TMC servicing, capability maintenance and manual exceptions |
| Duffel documented v2 order cancellation | Whole authorized order cancellation | No passenger selector in cited request; latest quote and refund destination matter | Order available_actions, supplier support and merchant customer-refund responsibility | Contract, quote/confirmation, cancellation and money reconciliation |
| Authorized manual TMC fallback | Unsupported/ambiguous traveler subset | Require scoped instruction and real servicing receipts | Original booking/airline channel remains authoritative | Human handling, response monitoring and ticket/refund follow-up |

CFAR terms describe a separate whole-booking product, not a cheap workaround for unsupported subset servicing. No uniform `official_list_price` or measured savings was verified.

## 5. Measurement plan and visual study

Planned cases: one of several travelers; omitted traveler stays on parent; divide response lost; child booking scope; unsupported NDC channel; infant association; partial refund on a whole order; latest quote changed; airline credit; and colleague-ticket retention.

| Measure | Value | Evidence class |
|---|---|---|
| Correct traveler/segment scope and retained colleagues | `null` | `not_measured` |
| Servicing completion, unintended cancellation and P95 | `null` | `not_measured` |
| Universal per-traveler cancellation cost | Unverified | Not `official_list_price` |
| Divide/cancellation cases and budgets | Architectural | `synthetic` |

`C_subset = model/proposal + capability/authority review + authorized divide/servicing + quote/confirmation + dual-booking/ticket/money reconciliation`. Count travelers and tickets, not only booking-reference updates.

[Interactive H5](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/traveler-subset-cancellation-scope/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind exact travelers, segments, tickets and original booking.
- [ ] Keep employee/company approval separate from agency/PCC capability.
- [ ] Verify actual carrier/channel subset support.
- [ ] Never broaden cancellation merely because subset is unsupported.
- [ ] Treat divide and later servicing as separate authorized operations.
- [ ] Preserve parent/child locators and verify both memberships.
- [ ] Respect infant/name/child-division restrictions.
- [ ] Don't infer passenger scope from credit result fields.
- [ ] Review latest quote, validity, amount and refund destination.
- [ ] Keep segment cancellation, ticket action and money separate.
- [ ] Do not treat CFAR or partial refund as partial-passenger permission.
- [ ] Verify colleagues' retained bookings and reconcile customer funds.

### Official evidence

1. [Travelport JSON Air v11 divide request and parent/child receipts](https://support.travelport.com/webhelp/jsonapis/airv11/content/air11/book/APIRef_ReservationDivide.htm)
2. [Travelport NDC plugin conditional divide and restrictions](https://support.travelport.com/webhelp/ndcplugin/Content/SPC/NDCModify.htm)
3. [Smartpoint Cloud cancellation scope and ticket/segment choices](https://support.travelport.com/webhelp/smartpointcloud/Content/SPC/Cancel.htm)
4. [Duffel v2 cancellation quote and separate confirmation guide](https://duffel.com/docs/guides/cancelling-an-order)
5. [Duffel cancellation schema and order-only create selector](https://duffel.com/docs/api/order-cancellations/create-order-cancellation)
6. [Duffel CFAR whole-booking terms, May 23, 2024](https://duffel.com/cfar_terms_and_conditions)

AI-assisted synthesis. Carrier eligibility and actual airline records were not tested. TMC and travel-policy owners must resolve channel-specific documentation differences before production.
