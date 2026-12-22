# Corporate travel agents: does a seat hold guarantee price, and does a booking locator prove ticketing?

**Language**: English | [中文](business-flight-hold-price-guarantee-ticketing-selection-faq.md)

**Shift**: 2026-12-22 · Round 3 · [Seven cards](../reports/2026-12-22-commerce-selection/flight-holds/index.en.html)

## ① 📌 Executive selection summary

**Seat reservation, price guarantee, company approval, payment and ticketing are five states.** Duffel `awaiting_payment=false` is particularly ambiguous: it can mean payment completed or unpaid space expired. It cannot alone justify “ticket issued.”[S1]

| Route | Prefer when | Boundary |
|---|---|---|
| Duffel hold/later payment | The actual offer permits holding and approval fits its deadline | Held space need not have a guaranteed price; refresh price/itinerary and verify documents |
| Duffel instant | Current itinerary/budget are approved and immediate payment is appropriate/required | Booking first and asking permission later is not compensation; read payment/ticket outcomes |
| Travelport booking/ticketing workbench | An existing agency/TMC/GDS/NDC operation needs native ticketing | Workbench, held reservation and ticketing lifecycles differ; FOP is not payment |

Both vendors' official texts were read. No same-day launch is claimed. Old example/crawl dates are not release evidence. Amadeus URLs redirecting to its homepage were excluded as capability evidence.

## ② 🎯 Business and architect Q&A

### Q1: Must an approved trip be priced again?

Follow actual offer/order conditions. Duffel requires checking `payment_requirements.requires_instant_payment` per offer, not hardcoding airline eligibility. A non-null `price_guarantee_expires_at` guarantees the quote until that time **after a hold order is created**. Null can mean reserved space with a variable price. Price guarantee can expire before `payment_required_by`.[S1]

Before paying, retrieve original order amount, currency, itinerary and deadline. Following repricing, the guarantee may become another timestamp or null; it applies to the **currently retrieved price**, not perpetual protection of the first quote. Duffel does not expose order price history, so retain minimized, versioned approval evidence if needed.[S1]

Bind company approval to itinerary, passenger scope, currency, total-price cap, permitted changes and expiry. Material itinerary changes or out-of-scope increases require renewed confirmation, not merely a new amount in the payment call. Held orders may not receive schedule-change notifications before payment; `schedule_changed` is consequential.

### Q2: How should `awaiting_payment=false` or a payment HTTP 500 be handled?

False alone is insufficient: unpaid expiration releases space and also sets it false. The guide requires checking issued `documents` as well. Payment objects separately expose `pending`, `succeeded`, `failed` and `cancelled`; a finished HTTP request or pending payment is not a final funds result.[S1][S2]

For **create-payment HTTP 500**, Duffel explicitly says payment may already exist on the airline side and to contact support before trying again. Do not apply a generic retry/backoff policy. Retain request/order/payment correlation and verify within original account/mode scope; never publish passenger or payment data.[S2]

`price_changed` requires current pricing and applicable reapproval; retries cannot extend `past_payment_required_by_date`. Handle `schedule_changed` through the documented restart path and explain the new itinerary. If the optional fraud-rejection preview returns `high_fraud_risk`, documentation says not to retry: changing account/browser to complete the rejected transaction is not an alternative.

### Q3: Why does a Travelport locator not prove the traveler can fly?

Standard booking-workbench commit normally creates a **held, unticketed** reservation. Actual response expiry/payment limits govern. “Usually 24 hours” is not a universal SLA. A workbench's 30-minute lifetime is another clock.[S3]

Applicable ticketing requires **form of payment and payment**, then commit. Adding FOP alone is not paying; for NDC, FOP is not retained without payment in that same workbench. Verify actual ticket/document numbers, not merely a locator or successful workbench operation.[S4]

Respect exceptions: NDC-only Instant Pay combines booking/ticketing; ticketless carriers have no separate ticketing step. Without appropriate two-step change handling, ordinary booking commit may create a changed booking and return a warning afterwards. That warning is not prior human confirmation.[S3][S5] This guide deliberately supplies no universal booking/exchange flag recipe because flow semantics differ.

## ③ 🧭 Visual architecture

**Decision tree: approval waiting must fit the actual offer.**

```mermaid
flowchart TD
    A["Corporate agent selects itinerary"] --> B{"Current budget/passenger/itinerary approval?"}
    B -->|No| C{"Offer allows hold and enough time?"}
    C -->|No| D["Approve first or search again; do not pay first"]
    C -->|Yes| E["Hold: separate seat and price clocks"]
    E --> F["After approval, refresh price/itinerary/deadlines"]
    B -->|Yes| F
    F --> G{"Still within approval and supplier deadline?"}
    G -->|No| H["Requote/reapprove or stop"]
    G -->|Yes| I["Authorized payment/ticketing"]
    I --> J["Original payment outcome and applicable documents"]
```

**Architecture: customer collection and supplier payment are separate.**

```mermaid
flowchart LR
    Search["Live offers/policy filters"] --> Quote["Itinerary/passengers/amount/currency/version"]
    Quote --> Approval["Company budget and human approval"]
    Quote --> Hold["Eligible hold/booking with original ID and clocks"]
    Hold --> Recheck["Original order/reservation readback"]
    Approval --> Recheck
    Recheck --> Gate["Deterministic authority/deadline checks"]
    Gate --> Supplier["Duffel payment or Travelport ticketing"]
    Customer["Authorized customer collection/company payment"] --> Ledger["Separate customer/supplier ledgers"]
    Supplier --> Ledger
    Supplier --> Ticket["Applicable documents/itinerary/passenger coverage"]
    Ledger --> Reconcile["Reconcile unknowns/support; no duplicate debit"]
    Ticket --> Notice["Truthful booked/paid/ticketed notification"]
```

**Sequence: the hold can remain valid after the original price guarantee expires.**

```mermaid
sequenceDiagram
    participant Agent
    participant Provider
    participant Manager as Company approver
    participant Gate as Transaction controls
    Agent->>Provider: Check actual hold eligibility and deadlines
    Agent->>Provider: Authorized hold/held booking
    Provider-->>Agent: Original ID/current quote/price and payment clocks
    Agent->>Manager: Explain unticketed state and approval deadline
    Manager-->>Gate: Approve defined scope
    Gate->>Provider: Refresh original price/itinerary/state/deadlines
    alt Material change or expiration
        Gate-->>Agent: Reconfirm/research; do not expand old approval
    else Still eligible
        Gate->>Provider: Authorized payment/ticketing
        alt Unknown supplier outcome
            Gate->>Provider: Reconcile/contact support as documented; no blind retry
        else Confirmed
            Provider-->>Gate: Original payment outcome and applicable documents
            Gate-->>Agent: Separate booking/payment/ticketing states
        end
    end
```

## ④ 📊 Platform and workflow matrix

| Route | Fit/ecosystem | Integration effort | Risk/fulfillment boundary | Fees/API costs |
|---|---|---|---|---|
| Duffel hold | Eligible deferred-payment corporate approvals | Offer eligibility, separate clocks, quote versions, payments/documents | Guarantee may expire first; payment 500 may have succeeded, contact support | Current public Flights pricing: USD 3 per confirmed order; additional applicable fees |
| Duffel instant | Approved itinerary/budget, appropriate immediate-payment path | Price/passenger confirmation and funds reconciliation still required | No unauthorized pay-first approval; unlimited test balance is not real funding | Verify plan/payment/carrier applicability |
| Travelport hold/ticket | Existing agency/TMC and GDS/NDC operations | Workbench/FOP/payment/content-specific ticketing and servicing | Workbench 30 minutes differs from ticket deadline; locator is not ticket; ticketless exception | Comparable public universal pricing not verified; contracted costs `not_measured` |
| Travelport NDC Instant Pay | Supported NDC content and one-workbench booking/ticketing | Carrier/content support and actual payment setup | Not a GDS capability; native warnings do not replace company approval | Verify commercial agreement |

Duffel's current public page also lists 1% of confirmed order value for managed content, USD 2 per paid ancillary, USD 0.005 per excess search above a 1500:1 search/book ratio, and a 2% fee on the exchange rate when currency conversion occurs. These are **`official_list_price`**, not an observed invoice or an all-inclusive airfare.[S6]

## ⑤ 🧪 Approval, cost and seven-card report

**Synthetic budget:** 100 monthly confirmed orders, all under the stated managed-content condition, USD 50,000 order value, 150 paid ancillaries and 200,000 vendor-defined billable searches, with no FX. These are not customer observations.

```text
Orders        = 100 * 3.00                         = USD 300
Managed       = 50,000 * 1%                        = USD 500
Ancillaries   = 150 * 2.00                         = USD 300
Excess search = max(0, 200,000 - 100*1500) * 0.005 = USD 250
Limited listed-fee subtotal                        = USD 1,350
Excluded: airfare/taxes, payment fees, FX, refunds/changes, labor and contract exceptions
Actual cost/conversion/ticketing success/end-to-end p95 = not_measured
```

List prices were accessed 2026-12-22. Recheck search-meter definitions, cancellation billing and enterprise discounts. Holding does not establish savings: measure hold acquisition, approval delay, expiration, repricing, authorized payment and actual ticketing separately. Missing data stays null, without invented latency bars.

The [deck](../reports/2026-12-22-commerce-selection/flight-holds/index.en.html) includes planned cases for expired-but-false, guarantee expiry, unknown 500 and FOP-only. No real passenger, booking or payment was tested.

## ⑥ 🛠️ Launch and architecture checklist

- [ ] Check hold eligibility per offer, not airline hardcoding.
- [ ] Track offer, guarantee, payment, workbench and company-approval clocks separately.
- [ ] Use explicit UTC/timezones; example dates and “usually 24h” are not SLAs.
- [ ] Do not label every hold price-guaranteed or ticketed; show null guarantees.
- [ ] Bind approval to passenger scope, itinerary, currency, cap and permitted changes.
- [ ] Refresh original order/reservation before payment; never expand approval silently.
- [ ] Handle held-order schedule-notification limitations and schedule_changed.
- [ ] Verify false awaiting_payment against original payment/applicable documents.
- [ ] Separate pending, succeeded, failed and cancelled payment states.
- [ ] Follow Duffel's support-first rule for create-payment 500, not blind retry.
- [ ] Do not retry or reroute around final fraud rejection.
- [ ] Distinguish Travelport FOP, payment, commit and documents.
- [ ] Separate NDC/GDS/ticketless/booking/exchange flows and flags.
- [ ] Do not assume atomicity between customer collection and supplier payment.
- [ ] Perform cancellation/refund/manual remediation under actual order contracts.
- [ ] Verify price scope, metering, discounts and actual invoices.

**Official sources, accessed 2026-12-22 BJT**

- [S1 Duffel hold guide](https://duffel.com/docs/guides/holding-orders-and-paying-later)
- [S2 Duffel payments](https://duffel.com/docs/api/payments/create-payment)
- [S3 Travelport booking guide](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Book/BookingGuide.htm)
- [S4 Travelport ticketing guide](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Ticketing/TicketingGuide.htm)
- [S5 Travelport workbench commit](https://support.travelport.com/webhelp/JSONAPIs/Airv11/Content/Air11/Workbench/APIRef_WorkbenchCommit.htm)
- [S6 Duffel pricing](https://duffel.com/pricing)

Original synthetic architecture/budget, not a ticket, fare or SLA guarantee. No actual passenger or funds actions.
