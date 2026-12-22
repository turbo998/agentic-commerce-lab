# OTA lodging booking recovery: a timeout and an early 404 do not authorize a new reservation

[中文](ota-booking-unknown-outcome-affiliate-recovery-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/ota-booking-recovery/index.en.html)

## ① Summary: retain the original booking identity until the supplier outcome is resolved

**Expedia Rapid warns that a lost response, 5xx or malformed response can occur after a reservation was charged and confirmed.** Its recovery procedure uses the original `affiliate_reference_id` and booking email, or the returned itinerary/retrieve link. A retry of the same booking details keeps the original affiliate reference; a transport error is not permission to invent a new one. [S1][S2]

**Synthetic case:** a corporate traveler approves a hotel booking, but the create response is lost. An agent must explain the unknown outcome and recover the original, not immediately create a cheaper replacement or issue a refund. No booking, retrieval, traveler record, charge, cancellation or support message was sent.

This is **single-reservation unknown-outcome recovery**, distinct from multi-supplier itinerary sagas and family-room eligibility. Primary bodies accessed **2026-12-23 BJT**. S1 covers several Rapid businesses but notes differences; this design is scoped to **Lodging**, not a universal Flight/Car retry contract. Actual partner access, version, payment model and terms must be verified; no GA date, fee or SLA is established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Vendor troubleshooting recommendations are not measured results of this study.

## ② Q1 / Q2 / Q3: classify the original outcome before any replacement

### Q1: what identity survives timeout, and what does a 404 establish?

S1 says each new booking uses a unique affiliate reference; resending the **same request details** uses the **same reference**. Persist it before sending, along with an internal request fingerprint, approved selection, original identity mapping and response/transaction correlation. The fingerprint is an application design aid, not a claim about a new vendor API guarantee.

A Retrieve request must use the exact original reference/email or the supplied itinerary/retrieve context. Do not silently substitute another email, room, date or reference after an error. Access links and traveler email stay in a controlled adapter, not public reports or model logs.

S1 says an early 404 can mean still processing or failed; S2 qualifies its not-created interpretation by correct retrieval parameters and retrying an early retrieval. Therefore **one early 404 is not a definitive negative**. S1 describes retrying the same create request with the same reference; a duplicate-itinerary response can indicate that the original is still completing, prompting retrieval rather than a new booking.

### Q2: how do incomplete retrieval, expired links and price mismatch differ?

S2 notes that even a successful lodging booking can temporarily retrieve a **hold/resume-like minimal response** while its pending flag clears. Do not infer that the traveler deliberately selected a hold or automatically call resume/cancel because those links appear. Continue the documented retrieval and inspect the actual completed itinerary. S3 separately describes genuine held-booking minimal responses, so the shape alone is ambiguous.

S4/S2 say a first-attempt `503` can indicate the short-lived Booking link expired; obtain a new link through the supported price-check path and follow the documented recovery with the original identity. This is a specific branch, not “every 503 means no booking.” Repeated/uncertain errors still require original-outcome recovery.

For `409 price_mismatch`, S2 says repeat Price Check to obtain a fresh Booking URL, and the same affiliate reference can be used. **A refreshed link is not approval for a higher price or different room.** Revalidate actual amount/currency/policies and the user's approval scope; obtain renewed authority if materially changed. Do not invent a fixed Booking-link TTL: S4 says only a short period.

S3 says retrieved itinerary totals are in **billable currency**, not request-currency totals. Reconciliation must not compare those numbers as though they shared one currency or infer an FX gain.

### Q3: when should recovery escalate, and what should the customer see?

S1/S2 document Lodging guidance around **90 seconds** and retrieving through a **30-minute** degradation/recovery period before support escalation. These are **vendor recommendations**, not our performance observations, promised completion times or an SLA. Apply current product-specific guidance and bounded request/rate-limit handling, not tight polling or a blind infinite loop.

Keep the customer-facing state explicitly **outcome unknown / recovery in progress** until sufficient native evidence is available. If escalation is needed, preserve the original create/retrieve timing, outcome and transaction correlation for authorized support. Do not announce a new confirmed booking merely because the UI timed out or the agent's task ended.

S1 requests diagnostic request/response and header context for disputes. Capture it only in approved restricted support storage, excluding credentials and minimizing traveler/payment data in ordinary telemetry. Public architecture artifacts must contain no real headers, booking links or guest details. No customer data was used here.

A replacement, cancellation or refund is a **new commercial action** with separate authority and native outcome evidence. Unknown original state is not a safe basis for automatic compensation or a new reference; a retrieved reservation is also not proof of a later bank settlement/refund.

## ③ Three diagrams: recovery decision, original identity and authorized sequence

Logical roles are shown without invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Create Booking response uncertain"] --> B["Retain original affiliate reference and approved request"]
    B --> C["Retrieve exact original booking context"]
    C --> D{"Complete native result available?"}
    D -->|Yes| E["Reconcile itinerary, billable currency and payment state"]
    D -->|Early missing or incomplete| F["Documented bounded recovery with same identity"]
    F --> G{"Native duplicate or pending-like response?"}
    G -->|Yes| C
    G -->|Unresolved through support threshold| H["Restricted support escalation; disclose unknown"]
    E --> I{"Changed price, replacement or cancellation requested?"}
    I -->|Yes| J["Separate revalidation and commercial approval"]
    I -->|No| K["Explain original confirmed or refused outcome"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Travel commercial control plane"]
        U["Authorized traveler or travel manager"] --> A["Agent proposal"]
        A --> P["Exact selection, price, policies and recovery scope"]
    end
    subgraph DP["Booking recovery data plane"]
        P --> L["Durable original request and affiliate-reference ledger"]
        L --> B["Supported Booking adapter"]
        B --> R["Rapid reservation processing"]
        R --> T["Original-context Retrieve"]
        T --> O["Complete, refused or unknown outcome"]
        O --> L
        O --> F["Itinerary and billable-currency reconciliation"]
        O --> E["Restricted support evidence"]
        F --> S["Accurate customer status"]
        E --> S
    end
```

### Authorization and unknown-outcome recovery

```mermaid
sequenceDiagram
    participant U as Authorized traveler
    participant A as Agent and policy service
    participant L as Original-request ledger
    participant R as Rapid adapter
    U->>A: Approve exact hotel selection, price and policies
    A->>L: Persist original affiliate reference and unchanged request identity
    L->>R: Supported Create Booking request
    R-->>L: Lost, 5xx or incomplete outcome
    L->>R: Retrieve with exact original context
    alt Early 404 or pending-like minimal response
        L->>L: Keep unknown; bounded documented recovery
        L->>R: Same-reference recovery or later Retrieve as documented
    else Complete native itinerary
        R-->>L: Original reservation and billable-currency details
    end
    L-->>A: Actual confirmed, refused or unresolved evidence
    opt New commercial action proposed
        A->>U: Changed price or replacement/cancel scope for separate approval
    end
```

## ④ Comparison matrix: retrieval is not rebooking or compensation

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Original-reference Retrieve | Recover a lost create outcome | Original reference/email or returned itinerary link | Early missing/incomplete response not final refusal | Rapid Lodging recovery | API/partner terms and recovery operations |
| Same-reference resend | Documented recovery of unchanged request | Durable exact identity and native duplicate handling | Do not silently change selection or treat identity as unlimited permission | Supplier-specific recovery contract | Attempts, monitoring and exception handling |
| Fresh Price Check/link | Expired link or documented price mismatch | Refresh supported link, price and policy validation | Fresh link is not renewed price authority; no invented TTL | Shopping-to-Booking handoff | Calls, changed commercial terms and review |
| Incomplete/pending-like Retrieve | Native processing not yet visible | Read documented state rather than link-shape guesses | Resume/cancel links alone do not prove a deliberate hold | Manage Booking response interpretation | Recovery and customer support |
| Restricted support escalation | Original remains unresolved | Correlation, sanitized diagnostics and authorized support | No public booking links, headers or guest data | Contracted support, not guaranteed success | Review and support workload |
| Replacement/cancel/refund | Separately approved service change | Resolve original, revalidate policy and execute supported action | Not transport-error compensation or automatic rollback | New commercial authority | New fare/rate, penalties, refunds and exposure |

## ⑤ Cost and benefit: published recovery guidance is not measured latency

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/ota-booking-recovery/index.en.html) retains `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. We deliberately do not reuse vendor aggregate success/latency percentages as our coordinates or results.

- `Recovery_identity = Original_affiliate_reference + Original_lookup_context + Unchanged_booking_intent`.
- `Confirmed_commitments = Verified_native_reservations`, not create attempts, UI success or new reference counts.
- `C_total = Applicable_partner_and_booking_terms + Durable_recovery_state + Retrieve_operations + Support_review + Customer_service + Authorized_change_exposure`.
- `B_net = Verified_avoided_duplicate_bookings_and_work - Incremental_cost - Verified_loss`; no measured recovery rate, savings or ROI.

**Official prices:** no numeric partner/API/booking/support price list was verified. Vendor sample booking amounts are not this case's prices. Synthetic usage, elapsed time and loss exposure are unspecified, not zero. The documented timing recommendations are not a synthetic workload or performance bar.

## ⑥ Launch checklist and official sources

- [ ] Confirm actual Rapid Lodging access, version and payment model.
- [ ] Persist one original reference before the first create attempt.
- [ ] Keep unchanged retry identity distinct from a genuinely new booking.
- [ ] Preserve exact original lookup context in a restricted adapter.
- [ ] Do not infer failed booking from transport/5xx/malformed output.
- [ ] Validate Retrieve parameters before interpreting not-found.
- [ ] Treat early 404 and incomplete responses as potentially unresolved.
- [ ] Handle duplicate-itinerary responses without creating new references.
- [ ] Distinguish pending-like minimal responses from deliberate holds.
- [ ] Follow current bounded product-specific recovery and rate guidance.
- [ ] Reprice expired links without inventing their TTL.
- [ ] Obtain renewed authority for changed prices or selections.
- [ ] Compare retrieved totals in actual billable currency.
- [ ] Sanitize support diagnostics and exclude real credentials/traveler data from public artifacts.
- [ ] Expose unresolved state honestly to customer-service owners.
- [ ] Require separate authority for replacement, cancellation and money movement; none executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Handling booking requests](https://developers.expediagroup.com/rapid/lodging/reference/handle-booking-reqs): original-reference recovery, early 404/duplicate cases, bounded escalation guidance and diagnostic correlation.
- **S2** [Common error responses](https://developers.expediagroup.com/rapid/lodging/reference/error-responses): transient booking outcomes, incomplete hold-like retrieval, qualified 404, price mismatch and link refresh.
- **S3** [Manage Booking](https://developers.expediagroup.com/rapid/lodging/manage-booking/about-mg-booking-api): returned links, genuine hold response and billable-currency totals.
- **S4** [Booking API](https://developers.expediagroup.com/rapid/lodging/booking/about-booking-api): Price Check selection, successful response links and short-lived Booking-link guidance.

AI-assisted original architecture synthesis. Travel, finance and customer-service owners approve actual bookings and recovery actions; none executed.
