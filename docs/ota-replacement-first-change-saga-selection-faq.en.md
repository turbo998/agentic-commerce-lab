# OTA changes and repricing: replacement-first Saga selection FAQ

**Language**: English | [中文](ota-replacement-first-change-saga-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 3  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/ota/index.en.html)  
**Evidence**: Official API documentation and `synthetic` travel cases; savings, change success and latency are `not_measured`.

## ① 📌 Selection conclusions

**A cheaper discovered flight is not permission to buy it and safely refund the original.** Establish exchange eligibility, refund certainty and replacement fulfillment before estimating savings.

- **Supported native order change**: Prefer the supplier's change-offer → change → confirm workflow. Do not decompose it into a new purchase and cancellation without justification.[S1][S2]
- **Independent rebooking**: Only if fare rules, travel policy, peak funding and explicit approval permit it, verify replacement fulfillment before cancelling the old order. Temporary duplicate orders are not universally allowed.
- **Multiple suppliers or flight-and-hotel bundles**: Each component has independent states and refund boundaries. Do not promise atomic transactions across airlines, hotels and PSPs.
- **Unsupported servicing**: Hand off to the TMC, supplier or user. Browser automation cannot bypass airline support limits or payment challenges.

**Capability watch**: Duffel change offers expose expiry, change total, currency, conditions and refund destination. A permitted change is not necessarily executable through the API.[S2] No verifiable same-day release was found; this round establishes documented operational boundaries rather than inventing a daily breakthrough.

## ② 🎯 Business and architect Q&A

### Q1: Why not change automatically using the lowest search price?

The fare may exclude comparable baggage, seats, cabin, connections or change rights. Match passengers, slices and ancillary services before obtaining an executable supplier quote. Web prices support discovery, not payment authorization.

Duffel `change_total_amount` is the charge or return determined by fare conditions and can be negative. Do not substitute the difference between ticket prices or add a penalty twice without inspecting the supplier's breakdown.[S2] New-fare price, net change amount and settled refund are different measures.

### Q2: Does replacement-first mean always buying a new ticket before an exchange?

**No.** Native airline exchanges follow the supplier's contract for replacing slices. Creating a Duffel order change does not complete it; confirmation updates the airline booking and charges the specified amount.[S1]

Replacement-first applies only to supported **independent purchase plus cancellation** cases. Verify the replacement order and ticket evidence, not merely payment success, and observe duplicate-booking restrictions. Uncertain ticket status freezes further action and escalates; cancelling the original is not cleanup.

### Q3: Why is cancellation confirmation not proof of a refund to the traveler's card?

Duffel first creates a prospective cancellation and then confirms it. Only the most recently created cancellation can be confirmed; the refund amount can be unknown.[S3] The supplier refund can return to an agency's original funding source, such as Duffel balance, after which the agency must separately refund the traveler.

Track **order cancellation, supplier refund and traveler PSP refund** separately. Vouchers and airline credits are not cash savings. Payment, change or cancellation timeouts require original-object readback rather than a second purchase or refund.

## ③ 🧭 Visual architecture

Evaluate native support before independent rebooking.

```mermaid
flowchart TD
    A["Travel change"] --> B{"Supplier supports this order change via API?"}
    B -->|Yes| C["Get change offer; verify conditions and expiry"]
    C --> D["Approve net amount; native confirmation"]
    B -->|No| E{"Independent rebooking allowed and refund evaluable?"}
    E -->|No| F["TMC / airline / human servicing"]
    E -->|Yes| G["Approve peak funding and duplicate-booking limits"]
    G --> H["Verify replacement; cancel original; reconcile refunds"]
```

Flights, hotels and payments do not share atomic commit.

```mermaid
flowchart LR
    I["Traveler intent and corporate policy"] --> A["Agent itinerary comparison"]
    A --> Q["Executable supplier quote and conditions"]
    Q --> H["Traveler / enterprise approval"]
    H --> S["Durable change Saga"]
    S --> F["Air order and ticket status"]
    S --> R["Independent hotel order"]
    S --> P["PSP / TMC funding"]
    F --> E["Readback, reconciliation, exceptions"]
    R --> E
    P --> E
```

This sequence applies only to permitted independent rebooking, not native airline exchange.

```mermaid
sequenceDiagram
    actor Buyer as Traveler
    participant Gate as Travel control service
    participant New as New supplier
    participant Old as Original supplier
    participant PSP
    Gate-->>Buyer: Replacement, original refund conditions, peak funding
    Buyer->>Gate: Explicit independent-rebooking approval
    Gate->>New: Idempotently create and confirm replacement
    Gate->>New: Read fulfillment and ticket status
    alt Replacement uncertain
        Gate-->>Buyer: Pause, preserve original, human handling
    else Replacement verified
        Gate->>Old: Obtain and confirm latest cancellation quote
        Old-->>Gate: Cancellation and supplier refund state
        Gate->>PSP: Refund traveler against original payment
        PSP-->>Gate: Terminal refund or processing
        Gate-->>Buyer: Distinct order and money states
    end
```

## ④ 📊 Selection matrix

| Option | Fit | Integration effort | Risk / compensation boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Duffel native order change | Supported existing paid orders | APIs, funding and lifecycle mapping | Expiry, conditions, confirmation and readback; some changes need support | Airline- and order-dependent | Contract and change quote; total unmeasured |
| Amadeus Enterprise ticketing | Enterprise issuance and ticket exchange | Commercial access, qualification and integration | Enterprise catalog separates issuance, exchange and void; do not assume Self-Service equivalence [S4] | Product contract and issuance eligibility | Negotiated, amounts unverified |
| TMC / airline servicing | Unsupported APIs and complex exceptions | Process and human integration | Traveler approval, accountable service owner and records | Service contract dependent | Human and service fees, `not_measured` |
| New purchase + cancellation Saga | Permitted rebooking with evaluable refund | Highest; dual order and funding states | Peak liquidity, duplicate-booking rules, refunds and dual servicing | Cross-supplier, not atomic | Purchase, cancellation, FX, funding and operations |
| Controlled browser handoff | API gap with supported website flow | Fragile page maintenance | User handles identity/payment challenges; no onboarding bypass | Website and terms dependent | Browser + human cost, `not_measured` |

Copilot Studio can be an employee entry point; Foundry with custom code can orchestrate complex Sagas. Neither is inherently a ticket issuer or obtains airline/hotel qualification automatically.

## ⑤ 🧪 Cost and seven cards

```text
Native-change incremental cost = final supplier change_total_amount
                               + explicitly excluded fees + hotel changes + FX/operations
Realized independent-rebooking benefit = original cash refund
                                       - new payment - other incremental cost
Vouchers / miles / airline credit: tracked separately, not cash
Unknown refund: not_measured, never zero or a realized expected refund
```

Do not subtract a penalty twice if already included in the refund or change total. Measure peak funding separately: the new purchase can precede the original refund. Randomize by complete itinerary and retain abandoned changes, failed refunds, support interventions and completed travel—not just created orders.

The [seven-card report](../reports/2026-12-20-commerce-selection/ota/index.en.html) explains native changes versus independent rebooking. It contains no fabricated latency, success-rate or savings bars.

## ⑥ 🛠️ Launch checklist

- [ ] Pay from executable supplier quotes, not lowest web prices.
- [ ] Match passengers, slices, baggage, seats and fare conditions.
- [ ] Distinguish native exchange from independent rebooking and observe duplicate-booking restrictions.
- [ ] Revalidate quote/cancellation versions, expiry and latest-object rules.
- [ ] Payment success is not ticket issuance.
- [ ] Preserve the original when replacement fulfillment is unverified.
- [ ] Separately approve peak funding, cash and credit refunds.
- [ ] Supplier balance credit is not traveler card settlement.
- [ ] Read original objects after timeout; enforce refund/cancellation idempotency.
- [ ] Show partially completed bundles and human handling explicitly.

**Official sources, retrieved December 20, 2026 BJT**

- [S1 Duffel: Order Changes](https://duffel.com/docs/api/v2/order-changes).
- [S2 Duffel: Order Change Offers](https://duffel.com/docs/api/v2/order-change-offers).
- [S3 Duffel: Order Cancellations](https://duffel.com/docs/api/v2/order-cancellations).
- [S4 Amadeus Enterprise Air Ticketing](https://admin.developers.amadeus.com/enterprise/category/air/api/ticketing); official indexed excerpt, not customer eligibility evidence.
- [Duffel: Changing an Order](https://duffel.com/docs/guides/changing-an-order).

Publication dates were not independently established; retrieval dates are not release dates. AI-assisted research, not ticketing guarantees or production certification.
