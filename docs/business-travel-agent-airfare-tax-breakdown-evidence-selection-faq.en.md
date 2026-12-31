# Travel-finance Agent: tax details can sum below reported tax and are not a reconciliation total

[中文](business-travel-agent-airfare-tax-breakdown-evidence-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/architecture.en.svg)

> Retrieved 2027-01-01 BJT for the 2026-12-31 shift. `synthetic`; no flight query, change, expense import or accounting. Tax amounts/success: `null / not_measured`.

## 1. Executive selection

**Case:** finance asks an Agent to explain airfare taxes, draft cost-center classifications and connect priced orders to expense evidence. More detailed fields do not authorize a reconstructed total or deductible VAT amount.

- **Duffelv2:** `tax_breakdown` can be incomplete, quoted in currencies different from billing tax currency and sum below `tax_amount` even in one currency. The reference says not to reconcile or compute totals from it.[1]
- **Travelport Universal API Airv34+:** FareInfo component TaxAmount is approximate/informational, may not sum to exact tax and is not carried into reservation/modify requests.[2]
- **Travelport JSON Flights:** Price describes itinerary totals and PTC breakdown. Do not copy separate UAPI field semantics into this surface.[3]

Preserve **native totals, currency/coverage and order revision**, escalating unknown classification to finance. Do not overwrite price from a summed table or infer VAT eligibility from a code/name.

**Verified development:** Duffel's **September28,2026** release introduced the field, excludes search, returns empty lists for prelaunch orders and replaces details after later price changes.[4] Not a January1 launch or measured result.

## 2. Business and architect questions

### Q1: What do empty lists, carrier_imposed=null and incomplete totals mean?

Duffel says empty means no usable itemization, not no tax. Lines lacking airline code/currency/amount are dropped, and carriers can itemize only part of tax. Do not zero-fill the difference or classify it as government tax.[1]

Lines may retain airline-original currency while `tax_currency` reflects billing conversion. Even matching currencies do not prove completeness. Unclassified `name`, `description` and `carrier_imposed` can be null; null is not false.[1]

The Agent may assist explanations/invoice itemization while labeling partial coverage/unknown classification and retaining context. Neither model confidence nor a native code proves deductibility; finance/tax owners need appropriate evidence.

### Q2: Can search, an older order and a changed order reuse the same tax explanation?

No. Duffel provides the field on retrieved/priced/upsold single offers and orders, **not search**. Prelaunch orders return empty. Order changes, added services or paying a held order at a new price replace the itemization for the new tax amount.[4]

Bind offer/order ID, actual read version/time, priced context, native tax totals and breakdown. Do not attach an old snapshot to a new total or invent older tax details when absent. Reread native data after changes.

Offer totals have surface-specific service inclusion/exclusion. Never add tax/fees twice to an already-inclusive native total or treat display details as a booking-price override.[1]

### Q3: Do Travelport or Perk turn these details into one reconcilable tax invoice?

UAPI component TaxAmount is informational; its guide says not to send it into reservation/record-modify requests, where it is ignored.[2] This is not a tax-write interface.

The JSON Flights guide describes itinerary Price and PTC base/tax/fee breakdown, distinct from TermsAndConditions. It does not establish that all fields obey UAPI reconciliation rules or that both APIs are identical.[3]

Perk expense import is another projection: VAT display requires company tax enabled and a matching country-applicable rate. Missing mapping can omit VAT; draft/unissued invoices may lack PDFs.[5] No expense VAT does not prove no original tax, and invoice/card/expense records need not be one-to-one.

Read only company-authorized booking/order/expense records and propose classification/differences. Verify current totals, issuer documents, accounting policy and finance approval independently. No autonomous rebooking, document fabrication, rate change or refund.

## 3. Three architecture diagrams

```mermaid
flowchart TD
 A[Airfare explanation and finance classification] --> B{Native surface and priced revision known}
 B -->|Unknown| C[Authorized original evidence or finance]
 B -->|Known| D[Check currency missing lines and nullable labels]
 D --> E{Contract permits summation}
 E -->|Prohibited or unknown| F[Preserve native total and coverage]
 E -->|Explicitly supported| G[Verify actual contract]
 F --> H[Match order revision issuer document and expense]
 G --> H
 H --> I[Finance approves classification or accounting]
```

```mermaid
flowchart LR
 subgraph CP[Control plane]
 I[Company traveler and finance-task scope] --> A[Agent tax explanation and differences]
 A --> R[Finance and document policy]
 end
 subgraph DP[Data plane]
 D[Duffel priced offer or order]
 T[Actual Travelport JSON or UAPI surface]
 C[Coverage currency and revision checks]
 E[Issuer evidence and Perk expense projection]
 end
 D --> C --> A
 T --> C
 R --> E --> F[Approved accounting handling]
```

```mermaid
sequenceDiagram
 participant A as Travel-finance Agent
 participant N as Native travel platform
 participant E as Expense or issuer evidence
 participant F as Finance
 A->>N: Read scoped priced offer or current order
 N-->>A: Native totals and available itemization
 A->>A: Check currency coverage nullable labels and revision
 A->>E: Match issued evidence and expense projection
 E-->>A: Available documents or missing information
 A->>F: Partial details classification and discrepancies
 F-->>A: Approve or request evidence not a replacement summed total
```

## 4. Selection matrix and TCO

| Path | Fit/integration | Reliability/boundary | Ownership/ecosystem | TCO units |
|---|---|---|---|---|
| Duffelv2 tax_breakdown | Price/order explanation; medium | Not search; partial, mixed currency, nullable; not total computation | Airline itemization through Duffel; finance chooses use | Offer/order reads, explanation cases, review, retention |
| Travelport JSON Flights | Actual TripServices pricing; medium-high | Itinerary/PTC totals and terms; not UAPI fields | Carrier/PCC/content eligibility separately verified | Pricing requests, content integration and checks |
| Travelport UAPI Airv34+ | Existing component-tax explanation; medium-high | Approximate components not summable/reservation writes | Deployed schema/provider support | Legacy adapter, cases, schema tests and people |
| Perk expense/issuer evidence | Expense projection and finance reconciliation; medium | VAT mappings and PDF issuance affect visibility | Company expense roles distinct from issuer | Expense lines, matching, review and storage |

These are different business layers, not a speed/rate ranking. `official_list_price=null`; no uniform fees, VAT recovery, FX costs or savings were verified. Tax fields are not AI-platform cost measurements.

## 5. Validation and visuals

[Seven cards](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/index.en.html) · [Study](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/airfare-tax-breakdown-evidence/architecture.en.svg)

Synthetic cases cover empty lists, prelaunch orders, partial codes, airline/billing currencies, null carrier flags, changed orders, approximate UAPI components and missing Perk VAT/PDF. Verify evidence handling only, without connecting actual travel/finance systems.

An authorized pilot could measure incorrect summation/classification, stale revisions, missing evidence and review time. Current amounts, rates, denominators, latency and savings are `null / not_measured`. The `volume * (primary + operations)` budget computes no tax/FX/payable; missing stays missing and checkboxes authorize no accounting/refund.

## 6. Launch checklist and official evidence

- [ ] Bind company/traveler access and exact API surface; do not mix JSON/UAPI fields.
- [ ] Match current priced offer/order revision, native total and breakdown.
- [ ] Preserve empty/partial/null/mixed-currency cases without zero-fill or unsupported sums.
- [ ] Respect informational field purposes; no booking writeback or total override.
- [ ] Reread after price changes; do not fabricate historical missing details.
- [ ] Match issuer evidence, expense mapping and finance policy, not tax names as VAT eligibility.
- [ ] Separately approve classification/accounting, travel, tax settings and money; no business writes here.

Official bodies retrieved 2027-01-01 BJT:

1. [Duffelv2 Offers schema and tax_breakdown contract](https://duffel.com/docs/api/v2/offers/price-offer)
2. [Travelport UAPI component taxes and informational use](https://support.travelport.com/webhelp/uapi/Content/Air/Air_Pricing/Air_Pricing_with_Taxes_and_Surcharges.htm)
3. [Travelport JSON Flights Pricing Guide](https://developer.travelport.com/docs/flights/guides/flights-pricing-guide)
4. [Duffel September28 release: surfaces, old orders and replacement](https://changelog.duffel.com/announcements/tax-breakdown-on-offers-and-orders)
5. [Perk official article API: VAT/PDF projection conditions](https://support.perk.com/api/v2/help_center/en-us/articles/22004055638172.json)

AI-assisted research, `synthetic`, `independently_reproduced=false`. Not verified fares, tax-document eligibility, accounting or tax amounts.
