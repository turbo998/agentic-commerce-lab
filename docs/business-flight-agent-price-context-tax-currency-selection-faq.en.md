# Corporate flight agents: changing the display currency can change the priced offer context

[中文](business-flight-agent-price-context-tax-currency-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/flight-price-context/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/flight-price-context/architecture.en.svg)

> Retrieved 2026-12-31 BJT. `synthetic` architecture cases only; no travel, payment or tax operations. Correctness, savings, payment success and latency are `null / not_measured`.

## 1. Executive selection conclusions

**Business decision**: A corporate travel agent compares the approved itinerary with a proposed alternative in one display currency. It must preserve the **corporate fare/pricing context**, selected baggage/seats, quote scope and actual payment currency. A tidy tax table is not the authoritative all-in total.

The distinctive boundary is Travelport AirPrice reference requests: if no price modifiers are sent, cached Search modifiers carry over; sending **any** price modifiers discards **all** cached Search modifiers and uses only those newly supplied. An agent adding only a currency override can unintentionally lose the earlier pricing context, including account-code/fare selections.[1]

- **Travelport TripServices**: Preserve the full intended modifier set when repricing, and validate actual returned itinerary/brand and PCC/agency context.[1]
- **Duffel v2**: Use current priced-offer/order totals with their currency and selected-service scope. `tax_breakdown` explains charges but explicitly must not be used to calculate or reconcile totals.[2][3]
- **Amadeus Self-Service**: Distinguish `total`, `grandTotal` including selected additional services, and `billingCurrency`, which can differ from requested currency. Use the actual priced offer, not schema examples as a fare quote.[4][5]

**Dated development**: Duffel announced `tax_breakdown` on **September 28, 2026**. It is returned on single priced offers/orders, not search results; pre-launch orders have an empty list.[6] No December 31 same-day release was verified. The Amadeus schema revision read is `d64e4c75f6f1a352824cddead504b3d582bc1b53` (committed 2024-09-30), not a newly released 2026 API.

## 2. Business and architect Q&A

### Q1: Why can “show both options in USD” invalidate the comparison?

Display conversion and supplier repricing are different operations. Travelport's currency override changes the default results currency configured for the PCC. A reference AirPrice request that introduces any modifiers replaces the complete cached Search set.[1] Preserve all intended modifiers, such as corporate account codes, fare selection, sale location and validating carrier, and inspect warnings and the actual resulting offer.

Do not infer that a previously negotiated fare survives because the flight number is unchanged. Nor should the agent silently add account codes it is not authorized to use. Map authenticated employee/delegated travel arranger to approved company, travel policy and TMC agency/PCC or access group; provider app credentials alone do not prove this right.

For comparison-only FX, keep original amount/currency plus a separately labeled evaluation rate/source/time. That conversion is not a supplier currency lock, payment authorization or settlement guarantee. If the returned payable currency, service scope or terms change, obtain fresh scope/cost approval before any purchase or change.

### Q2: Why not reconstruct a “more accurate” fare from tax lines?

Duffel documents that the breakdown can be empty, partial or in line currencies different from `tax_currency`. Lines missing code, currency or amount are dropped, and some airlines itemize only part of tax. Even same-currency lines may sum to less than `tax_amount`. The reference explicitly says **do not reconcile against it or use it to compute a total**.[2][3]

Treat an empty array as “no usable breakdown,” not tax-free travel. Nullable `carrier_imposed` is unknown, not false; a fuel surcharge label does not prove government tax, recoverability or refund eligibility. The agent can explain available evidence but cannot invent missing tax amounts or provide a tax-credit guarantee.

Scope also differs: Duffel offer `total_amount` covers all passengers and taxes but excludes additional services that might be booked; order `total_amount` covers booked flights and services including taxes. `intended_payment_methods` may cause the returned total to use the airline's charging currency rather than the organization's billing currency.[2][3] Compare equivalent selected baggage/seats and actual scope, not similarly named fields.

### Q3: How should approval and financial receipts work after repricing?

Bind the proposal to original and alternative itinerary references, travelers, current provider quote, selected extras, intended payment method context, actual payable currency, unresolved charges and validity. This is a proposed enterprise control record, not a universal API contract.

Amadeus's official Flight Offers Price schema v1.3.0 and Create Orders schema v1.10.0 define `grandTotal` as including fees and **selected** additional services; `billingCurrency` can differ from the requested currency.[4][5] Do not automatically sum every listed service on top, and do not treat an optional unreturned field as zero. The public guide/FAQ also separates collecting money from the customer from settling with a consolidator; a reservation is not proof of either payment.[7]

For a ticketed itinerary change, obtain the provider's actual change quote and servicing eligibility, not just a fresh search price. Preserve the original when the replacement/servicing outcome is uncertain; do not turn a tax-display discrepancy into automatic cancellation/rebooking. Verify supplier order/ticket, processor charge and employee/company invoice evidence separately.

## 3. Decision and transaction architecture

```mermaid
flowchart TD
    A[Agent compares approved trip with alternative] --> B{Comparison FX or supplier repricing}
    B -->|Display only| C[Keep original amounts and labeled evaluation FX]
    B -->|Travelport AirPrice| D[Send complete intended modifier context]
    B -->|Duffel priced offer| E[Use total currency and selected-service scope]
    B -->|Amadeus price| F[Read selected grand total and billing currency]
    C --> G[Comparable scope and known payable evidence]
    D --> G
    E --> G
    F --> G
    G --> H{Current business and payment approval}
    H -->|Missing or changed| I[Review rather than charge]
    H -->|Valid| J[Supported booking or change with independent receipts]
```

```mermaid
flowchart LR
    U[Employee or delegated arranger] --> A[Agent comparison proposal]
    A --> C[Control plane<br/>Corporate identity Fare context Extras Currency Approval]
    C --> T[Travelport<br/>Search modifiers AirPrice returned offer]
    C --> D[Duffel<br/>Priced offer Total plus service scope]
    C --> M[Amadeus<br/>Grand total Billing currency]
    T --> Q[Current provider-backed payable quote]
    D --> Q
    M --> Q
    Q --> P[Authorized booking or servicing]
    P --> R[Data plane<br/>Order Ticket Processor payment Invoice]
    X[Partial tax breakdown<br/>Explanation only] --> A
    R --> V[Commercial reconciliation]
    V --> C
```

```mermaid
sequenceDiagram
    participant U as Travel approver
    participant A as Agent
    participant C as Commercial control
    participant P as Provider or TMC
    participant F as Financial records
    A->>C: Original and alternative with proposed display currency
    C->>P: Price using authorized complete corporate context
    P-->>C: Current offer payable currency services and conditions
    C->>C: Preserve totals and classify partial tax explanation
    C-->>U: Comparable trip scope payable amount and unknowns
    U->>C: Approve exact current proposal
    C->>P: Supported booking or change action
    C->>P: Read original operation outcome and ticket/order
    C->>F: Read actual charge and invoice records
    C-->>U: Separate travel outcome and money outcome
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Travelport TripServices AirPrice | Existing TMC/agency; reference/full payload and pricing modifiers | Any new modifier replaces cached set; corporate fare and returned brand must match | PCC/agency provisioning, negotiated codes and carrier-specific NDC support | Contracted search/price/booking calls, TMC fees, selected extras and support |
| Duffel v2 priced offers/orders | Product teams building travel flows; object-scope and currency mapping | Tax lines incomplete/multicurrency; offer total excludes extra services; order total includes booked services | Airline is source of truth; current order and payment context remain important | Booking/platform contract, actual services/payment fees, FX and operations |
| Amadeus Self-Service + consolidator | Search/price/order with separately contracted issuance/servicing | `grandTotal` selected extras and payment currency; no inference from examples/missing fields | Public schemas pinned; consolidator contract/market and post-ticketing service separate | API requests, consolidator/servicing, gateway, state and exceptions |
| Enterprise agent + existing TMC APIs | Unified employee experience across backends | Application owns comparable scope, FX display labels and approval rebinding | Do not replace agency qualification or create a universal fare engine | Models, adapters, quote state, reconciliation and human reviews |

These are not equivalent sources of tax-recovery rights or an all-in “lowest cost” guarantee. Product versions and contracted carrier/market access must be checked in the target environment.

## 5. Measurement plan and visual study

Planned cases: currency-only AirPrice modifier after corporate-code search; empty/partial tax breakdown; tax lines in another currency; included versus selectable baggage; changed payment currency; and uncertain booking/change outcome.

| Metric or input | Value | Evidence class |
|---|---|---|
| Incorrect comparison/approval rate | `null` | `not_measured` |
| Realized savings, conversion, P95 | `null` | `not_measured` |
| Uniform USD/trip platform rate | Unverified | Not `official_list_price` |
| Tax/FX/approval examples | Architectural | `synthetic` |

`C_case = models + search/price calls + platform/TMC scope + state/reconciliation + human exceptions`. Ticket principal, selected extras, payment/FX costs and software operation are separate cost categories. Do not equate a tax itemization gap with savings or recoverable VAT.

[Interactive H5](../reports/2026-12-31-commerce-selection/flight-price-context/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/flight-price-context/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/flight-price-context/index.en.html). All inputs begin blank; synthetic selections authorize no booking, card charge or tax filing.

## 6. Commercial launch checklist

- [ ] Preserve employee/arranger delegation, company and actual agency/PCC scope.
- [ ] Separate comparison-only FX from provider repricing and payment currency.
- [ ] Send the full intended Travelport modifier set when overriding any modifier.
- [ ] Recheck negotiated fare eligibility, itinerary, brand and returned warnings.
- [ ] Compare equal selected services and traveler scope.
- [ ] Do not sum Duffel tax lines to calculate or reconcile payable totals.
- [ ] Treat empty breakdown and null classification as unknown, not zero/false.
- [ ] Distinguish Duffel offer totals from booked-order totals.
- [ ] Read Amadeus selected-service grand total and actual billing currency where returned.
- [ ] Reapprove changed payable scope/currency; do not infer payment permission from a quote.
- [ ] Preserve original bookings on uncertain servicing; no automatic duplicate purchase.
- [ ] Reconcile ticket/order, processor charge and invoice independently.

### Official evidence

1. [Travelport current Flights Pricing Guide](https://developer.travelport.com/docs/flights/guides/flights-pricing-guide)
2. [Duffel v2 Offer schema: tax and service/currency scope](https://duffel.com/docs/api/v2/offers/schema)
3. [Duffel v2 Order schema: booked total and tax evidence](https://duffel.com/docs/api/v2/orders/update-order-by-id)
4. [Amadeus Flight Offers Price v1.3.0, pinned source](https://github.com/amadeus4dev/amadeus-open-api-specification/blob/d64e4c75f6f1a352824cddead504b3d582bc1b53/spec/json/FlightOffersPrice_v1_swagger_specification.json)
5. [Amadeus Flight Create Orders v1.10.0, pinned source](https://github.com/amadeus4dev/amadeus-open-api-specification/blob/d64e4c75f6f1a352824cddead504b3d582bc1b53/spec/json/FlightCreateOrders_v1_swagger_specification.json)
6. [Duffel September 28, 2026 tax-breakdown announcement](https://changelog.duffel.com/announcements/tax-breakdown-on-offers-and-orders)
7. [Official Amadeus developer FAQ: payment and consolidator boundaries](https://amadeus4dev.github.io/developer-guides/faq/)

AI-assisted synthesis of official live evidence. No model evaluation or commercial API execution. Airline/TMC, payment and finance owners must review; tax labels do not establish tax advice or recovery rights.
