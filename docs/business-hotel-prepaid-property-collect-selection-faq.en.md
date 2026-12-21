# Corporate hotel agents: prepaid, property collection, deposits and guarantees

**Language**: English | [中文](business-hotel-prepaid-property-collect-selection-faq.md)  
**Shift**: December21,2026 · Round22  
[H5](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/index.en.html)

## ① 📌 Conclusions

**Total stay cost, current API charge, later property collection and guarantees are different amounts.** Preserve event dates, collector/payer, currencies, inclusion and payment-method requirements—not just pay-now/property labels.

| Channel | Selection basis | Gate |
|---|---|---|
| Booking.com Demand | Partner collection/timing/method/schedules | Property payment can include prepayment; zero-now can require a method |
| Expedia Rapid | Partner audience/Shop→Price Check→booking | Property-inclusive totals/currencies are not current charges |
| Duffel Stays | Rate→quote→booking/payment methods | Recheck availability, nullable deposit/local charges not zero |
| TMC/human | Complex VCC/forms/onsite exceptions | Company card does not prove all fees/holds covered |

No actual quotes/bookings/guests/cards/guarantees/payments. Conversion/availability/latency/fees `not_measured`.

## ② 🎯 Q&A

### Q1: Does pay_at_the_property mean no pre-arrival charge or payment details?

No. Demand documents property-payment schedules with prepayment. method_required=true needs a method at booking even when current charge is zero. Timing/method/schedule are independent.[S1][S2]

Collection models differ: partners may charge travelers and fund Booking.com by VCC, Booking.com may charge directly, or corporate/property flows may use VCCs and authorization forms.[S1]

Show now/pre-arrival/onsite charges and guarantees separately. Incomplete schedules do not justify invented exact totals. Confirm card acceptance/coverage under actual partner/property authorization rather than hiding potential traveler obligations.

### Q2: Should we simply add every property-inclusive, fee and deposit field?

No. Rapid property_inclusive includes base/platform/property taxes-fees for the stay. For Expedia Collect, its billable currency can be supplier/local currency, unlike inclusive using request currency.[S3] Two currency views are not two payments.

Retain original/display currencies, collector/date/inclusion before forming budgets and commands. Demand says display is for UI, pay for charging, and some extras sit outside API-upfront totals.[S2][S4]

Duffel deposit_amount is a portion of total_amount payable before check-in, not automatically another addition. Null can mean a non-deposit rate or incomplete deposit information; null due_at_accommodation_amount means unknown local charges.[S5] Verify inclusion rather than equate null with no cost.

### Q3: Can we charge the search price after quote/Price Check and call everything arranged?

No. Duffel quotes recheck selected rates before charging, then quote_id creates a booking. Availability/prices can change.[S6] Rapid similarly checks rates, returns changed prices/booking links where applicable, books and retrieves actual itinerary/confirmation/status.[S7]

Bind company approval to actual rate/stay/payment schedule/currency/cancellation/fee ownership and reconfirm out-of-scope changes. Confirmed booking does not prove all future payments or onsite requirements completed.

Reconcile unknown outcomes before rebooking. Quote is not an unlimited price lock, guaranteed special request or property acceptance of every payment arrangement.

## ③ 🧭 Architecture

Choose who collects, when and for whom.

```mermaid
flowchart TD
    A["Corporate hotel"] --> B{"Channel/settlement"}
    B --> K["Demand timing/method/schedule/partner"]
    B --> E["Rapid Shop/Price Check/booking"]
    B --> D["Duffel rate/quote/booking"]
    K --> V["Per-component payer/collector/date/currency/inclusion"]
    E --> V
    D --> V
    V --> P["Policy/disclosure/guarantee authority"]
    P --> C["Scoped payment/booking"]
    C --> R["Booking/funds/onsite separately"]
```

One scalar total cannot preserve payment responsibility.

```mermaid
flowchart LR
    Search["Candidate rates"] --> Preview["Current preview/quote/Price Check"]
    Preview --> Rules["Room/tax/prepay/local/guarantee classification"]
    Rules --> Budget["Expense budget versus liquidity holds"]
    Budget --> Consent["Approve payer/scope/currency/disclosure"]
    Consent --> Book["Booking adapter"]
    Book --> State["Original reservation/confirmation/status"]
    Book --> Pay["Scheduled funds/guarantees"]
    State --> Reconcile["Travel/expense/supplier reconciliation"]
    Pay --> Reconcile
```

No charge now is not no method or future obligation.

```mermaid
sequenceDiagram
    participant Traveler as Traveler/company owner
    participant Agent
    participant Channel
    participant Gate as Company control
    Traveler->>Agent: Stay/budget/responsibility
    Agent->>Channel: Current rate/preview/quote/payment terms
    Channel-->>Gate: Events/amounts/currencies/guarantees/unknowns
    Gate-->>Traveler: Now/later/onsite/hold disclosure
    Traveler->>Gate: Approve exact scope
    Gate->>Channel: Authorized method/guarantee/idempotent booking
    Channel-->>Gate: Original result/retrieval context
    Gate->>Channel: Contracted booking/funds readback
    Gate-->>Traveler: Confirmation and separate pending/unknown/onsite steps
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Risk/operations | Fee/revenue boundary |
|---|---|---|---|---|
| Demand | Approved partner/corporate models | Preview/timing/method/schedules/roles | Multi-event/property prepay/guarantees/pay-display/version | Partner/payment/FX/VCC/local/support |
| Rapid | B2B/B2C partners | Shop/check/book/retrieve | Property-inclusive currency/inclusion; same schema not same launch rules | Contract/commission/payment/FX/service |
| Duffel Stays | Search/quote/book flow | Separate Stays access/IDs | Stage-specific rates/nullable fees/not booked from quote | Public page lists completed-stay profit share, no universal percentage |
| TMC/human | Complex card/onsite exceptions | Cases/approvals/forms/state handoff | Handoff is not API-paid success | Service/operations/reconciliation/recovery |

Duffel Flights order/ancillary fees are not Stays pricing. Stays completion for profit share is guest checkout.[S8] Estimated marketing fees are not measured net profit.

## ⑤ 🧪 Cost/guarantee illustration and seven cards

Synthetic same-currency case: online300, mandatory local tax20, separate temporary guarantee hold50—not room prepayment.

```text
Known mandatory cost=300+20=320
Not current API charge320, nor expense320+50
Online timings follow schedule, local20 is collected as disclosed
Hold50 separately tracks liquidity/release conditions, not assumed captured/released
Not an actual quote/tax/refundable-deposit guarantee
```

```text
Plan:property prepayment/zero-now method/multi-currency/unknown local fees
     /deposit inclusion/price changes/unknown booking/duplicate events
TCO=channel/contracts/payments + quotes-bookings-state + taxes/FX/guarantees
   + approvals/reconciliation + onsite/cancellation/support recovery
Actual fees/conversion/latency/settlement/disputes:not_measured
```

[H5](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/hotel-payment-schedules/index.en.html) describe readiness, not outcomes.

**Daily watch**: This shift read current Demand/v3.2 schedules, Rapid property-inclusive currencies and nullable Duffel fields. Old sample dates or “live” descriptions do not establish same-day releases or actual availability. No production searches/trials.

## ⑥ 🛠️ Launch checklist

- [ ] Match property/room/rate/stay to actual needs.
- [ ] Separate search/preview/quote/check/booking.
- [ ] Preserve payer/collector/date/currency/inclusion.
- [ ] Property payment does not imply no prepayment/method.
- [ ] Disclose online/local/deposit/guarantee separately.
- [ ] Do not charge display values or double-add currency views.
- [ ] Keep unknown fees/deposit semantics, never zero-fill.
- [ ] Do not add a deposit already included in total.
- [ ] Separate expense budget/hold liquidity/reimbursement.
- [ ] Confirm VCC/forms/property acceptance/coverage.
- [ ] Reapprove out-of-scope changes, no silent overcharge/rebooking.
- [ ] Reconcile original unknown bookings before duplicates.
- [ ] Track future charges/refunds/hold releases independently.
- [ ] Authorize actual guests/cards/bookings/payments/trials separately.

**Official sources, accessed December22 BJT**

- [S1 Demand responsibilities](https://developers.booking.com/demand/docs/payments/overview)
- [S2 v3.2 schedules](https://developers.booking.com/demand/docs/payments/3.2/payments-schedules)
- [S3 Rapid prices/currencies](https://developers.expediagroup.com/rapid/lodging/shopping/about-shopping-api?locale=en_US)
- [S4 Demand display/missing data](https://developers.booking.com/demand/docs/payments/payments-display)
- [S5 Duffel quote](https://duffel.com/docs/api/v2/quotes)
- [S6 Stays flow/access](https://duffel.com/docs/guides/getting-started-with-stays)
- [S7 Rapid flow](https://developers.expediagroup.com/rapid/lodging)
- [S8 Product-specific Duffel pricing](https://duffel.com/pricing)

AI-assisted research, no actual travelers/funds; Flights icons are not used to represent Stays.
