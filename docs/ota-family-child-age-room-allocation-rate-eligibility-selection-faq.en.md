# OTA family booking agents: child ages, room allocation and occupancy-rate eligibility must stay linked

[中文](ota-family-child-age-room-allocation-rate-eligibility-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/family-occupancy-rates/index.en.html)

## ① Summary: one returned occupancy-price key does not mean only one room was requested

**Model the traveler party and each requested room separately from returned pricing keys.** Expedia Rapid Shopping permits repeated `occupancy` parameters for multiple rooms of the same type; identical occupancies return one pricing set, not a second copy for each room. Its launch requirements require each child's age **at check-in**, repeated confirmation of child counts/ages on booking pages, and accurate actual lead guests per room. [S1][S2]

**Synthetic case:** an OTA assistant helps a family compare eligible room allocations for a leisure stay. It must not hide a child, change an age to obtain a cheaper rate or infer a guaranteed extra bed from a “family-friendly” description.

This is **party-to-room eligibility and price-scope preservation**, not earlier hotel cancellation deadlines, corporate payment collection or cross-supplier travel sagas. No real traveler, reservation, availability search, price check, payment, cancellation or message was operated.

Official primary bodies accessed **2026-12-23 BJT**. Verify actual Rapid partnership, launch review, API/schema, point of sale, inventory/rate eligibility and property policies. The Shopping guide documents a normal maximum of **eight rooms per request** and directs larger groups to the account manager; this is a published product limit, not measured capacity or a universal group-booking guarantee. B2B/B2C share the Shopping schema but have different launch/compliance requirements. No new GA, launch date, contractual fee or SLA was established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial KPIs are `null`. Architecture readiness only, not a measured model benchmark.

## ② Q1 / Q2 / Q3: preserve the party the supplier actually priced

### Q1: why do child ages and room assignment belong in the quote identity?

S1 requires the integration to collect every child's age at check-in when child travelers are supported. Hotels configure their own child classifications; age restrictions and extra-occupancy/crib charges can change eligibility and cost. Do not copy one hotel's age threshold across all inventory or use the booking-day age for a later stay. This research handles only synthetic party facts, not names or birth dates. [S1]

Bind stay dates, adults/child ages per room, room count, property, room/rate/bed selection, market and currency to the returned quote. A changed party or allocation needs a newly validated eligible result, not a rewritten label on the old total. Keep guest factual age distinct from any supplier pricing category; the agent does not relabel guests to evade restrictions.

For identical room occupancies repeated in a request, one returned pricing set can legitimately serve more than one requested room. Preserve requested room instances and their occupancy mapping. Counting returned pricing keys as room count can underbook the family; multiplying a whole-itinerary total as though it were a per-room amount can overcharge it. Follow the actual response's amount scope rather than guessing from object cardinality. [S2]

### Q2: does a rejection reason or bed description establish all alternatives?

No. With `include=unavailable_reason`, Rapid can return codes for adult/child/infant thresholds, minimum child age, maximum occupancy or adults-only restrictions. The guide says not every unavailable property has an actionable reason, and multiple restrictions can apply even though only one reason is returned. Absence of a code does not establish availability; fixing the reported restriction does not guarantee every other condition is satisfied. [S2][S3]

The assistant may propose truthful alternative dates, properties or room allocations for the traveler to review. It must not remove children, change ages, falsely set travel purpose or split requests to conceal the actual group and evade limits. A normal multi-room plan can be valid, but inventory, adult supervision/minimum check-in age, per-room guests and supplier rules still need validation.

Display `checkin`, `checkout`, `fees`, `policies`, and both ordinary and special check-in instructions. When multiple `bed_groups` choices are returned, use the selection's returned Price Check link and disclose that the bed choice is a **request**, subject to property availability. Do not promise connecting rooms, cribs or rollaways from a descriptive amenity alone. Applicable extra-bed/crib policies and charges remain separate from the room's occupancy-price key. [S1]

### Q3: what must the traveler review before any authorized booking action?

Show actual room instances, allocated adults/children and child ages, requested bed choice, stay dates, full supplier-returned price breakdown and due-now versus property-collected amounts. A “children stay free using existing bedding” condition, where returned, is not a blanket promise of free extra beds, breakfast or local charges. Do not manufacture a universal free-child rule. [S1]

Use the selected Price Check contract before booking: matched price returns a booking link; changed price returns new details/link; unavailable inventory returns a new Shop link. Re-evaluate the **same intended party** and get review appropriate to changed price/conditions rather than silently accepting increases or reclassifying travelers. An available result or successful price check is not an actual booked itinerary. [S2]

An authorized booking must use actual main guest names for each room and the documented unique `affiliate_reference_id`. For uncertain results, reconcile the original reference rather than create another reservation. In multi-room bookings, each booked room gets a separate confirmation ID; retain the room-to-confirmation mapping instead of presenting one room's confirmation as success for the whole party. The launch guide requires separate room-level servicing evidence. This architecture executed no booking or cancellation. [S1]

## ③ Three diagrams: party eligibility, architecture and authorization/order sequence

Text labels describe logical roles; there are no invented vendor icons.

### Party and rate eligibility decision tree

```mermaid
flowchart TD
    A["Synthetic family stay request"] --> B["Actual ages at check-in and room allocation"]
    B --> C{"Party and partner-supported room scope complete?"}
    C -->|No| H["Ask authorized traveler to clarify; do not guess ages"]
    C -->|Yes| D["Shop exact stay and per-room occupancies"]
    D --> E{"Eligible supplier result?"}
    E -->|No or unknown| F["Interpret partial reason; propose truthful alternatives"]
    E -->|Yes| G["Preserve room instances and returned occupancy-price mapping"]
    G --> I["Review policies, requested beds and all price scopes"]
    I --> J["Price Check selected rate for intended party"]
    J --> K{"Terms still accepted and booking authorized?"}
    K -->|No| H
    K -->|Yes| L["Unique original booking reference; verify every room"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Traveler and policy control plane"]
        T["Authorized traveler party facts"] --> A["Agent alternative-allocation proposal"]
        A --> V["Age-at-check-in, room, market and authority validation"]
    end
    subgraph DP["OTA data plane"]
        V --> Q["Exact occupancy shopping adapter"]
        Q --> R["Rates and optional unavailable reasons"]
        C["Property instructions and bed/fee policies"] --> P["Room-instance and price-scope ledger"]
        R --> P
        P --> H["Traveler review of party and commercial terms"]
        H --> K["Selected Price Check"]
        K --> B["Authorized booking adapter"]
        B --> L["Original reference and per-room confirmations"]
        L --> S["Party-level completeness and support reconciliation"]
    end
```

### Authorization and room-completeness sequence

```mermaid
sequenceDiagram
    participant T as Traveler
    participant A as Agent
    participant L as Party and room ledger
    participant R as Rapid adapter
    T->>A: Actual party, ages at check-in and acceptable room allocation
    A->>L: Preserve each requested room and party facts
    L->>R: Shop exact per-room occupancy and stay
    R-->>L: Pricing keys, selected rate and applicable policies
    L->>L: Map unique pricing sets to requested room instances
    L-->>T: Room/age/bed-request and price breakdown review
    T->>L: Approve exact intended party and terms
    L->>R: Selected Price Check
    R-->>L: Current price/link or changed/unavailable result
    opt Terms accepted and actual booking authorized
        L->>R: One intended booking with original affiliate reference
        R-->>L: Actual itinerary and per-room confirmations or unknown result
        L->>L: Reconcile every requested room before whole-party success
    end
```

## ④ Comparison matrix: choose by eligibility and amount scope, not the cheapest label

| Contract / path | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Exact child-age occupancy | Family shopping | Each child's check-in age and per-room adults/children | Property classifications vary; no invented ages or universal free-child policy | Specific stay and room/rate, not generic property marketing | Search/validation, support and actual eligible rates |
| Repeated identical occupancies | Multiple rooms of the same type | Requested room multiplicity plus one returned price set per occupancy | Unique price keys are not room count; amount scopes matter | Normal room request limit, not unrestricted group inventory | Actual room multiplicity, taxes and property charges |
| Unavailable-reason handling | Explain failed searches and propose alternatives | Explicit include parameter and supported code/data | Only one reason may return; absence/fix not proof of eligibility | Actionable diagnostic, not booking or exhaustive policy | Reshopping, traveler review and exception work |
| Bed/policy presentation | Set realistic family expectations | Content instructions, fees, policies and selected bed-group link | Bed choice/request not guarantee; crib/extra-bed rules separate | Property-specific fulfillment, not agent promise | Conditional property services and support |
| Price Check and room confirmation ledger | Authorized booking with correct party | Current selected link, unique reference and room confirmation mapping | Changed terms require review; uncertain result not new reservation | Price validation versus actual booked room states | Partner terms, booking operations and recovery |

## ⑤ Cost and benefit: preserve per-room multiplicity without duplicating itinerary totals

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/family-occupancy-rates/index.en.html) has `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned allocation cases have not run.

- `Trip_price = Sum_of_correctly_scoped_room_charges + Nonduplicated_stay_level_charges`, using actual returned inclusions, currencies and pay-now/pay-property distinctions. Do not add a separately displayed fee again when already included in the applicable total.
- `Required_room_coverage = Every_authorized_room_instance_has_its_expected_booking_state`, not count of unique occupancy keys.
- `C_total = Applicable_partner_costs + Search_and_validation + Policy_display + Traveler_review + Booking_and_room_reconciliation + Exception_support`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no conversion, family savings, room success rate or model latency was measured.

**Official list prices:** no numeric hotel, extra-bed, crib, partner or commission schedule was verified. Source-page sample prices are illustrative, not quotes for this scenario. Use actual selected property/rate/party response and partner contract; synthetic quantities/prices remain unspecified and unknown is not zero.

## ⑥ Launch checklist and official sources

- [ ] Confirm partnership, API/schema, audience and launch-review eligibility.
- [ ] Collect only necessary party facts and each child's actual check-in age.
- [ ] Preserve factual age independently from supplier pricing categories.
- [ ] Bind dates, market, currency, room/rate/bed and party to quote identity.
- [ ] Map every requested room even when identical occupancy pricing is deduplicated.
- [ ] Verify actual amount scopes before multiplying or summing prices.
- [ ] Respect normal room limits; larger groups require the documented partner path.
- [ ] Treat unavailable reasons as partial diagnostics, not exhaustive policy.
- [ ] Offer truthful alternatives without hiding children or manipulating ages/purpose.
- [ ] Display check-in, special instructions, fees and relevant property policies.
- [ ] Distinguish requested beds, connecting rooms and extra-bed/crib commitments.
- [ ] Reiterate child counts and ages before authorized booking.
- [ ] Use selected Price Check links and review changed commercial terms.
- [ ] Preserve original affiliate reference for uncertain-outcome reconciliation.
- [ ] Record and verify each room's confirmation, not one whole-party success flag.
- [ ] Report price/availability/booked/unknown states honestly; no live tests occurred.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Expedia Rapid lodging launch requirements](https://developers.expediagroup.com/rapid/setup/launch-requirements/lodging-launch-reqs?locale=en_US): SP1/BP7 child ages, AP1/BP2 bed/instruction display, TR1/TR5/TR6 references, actual guests and per-room confirmations.
- **S2** [Rapid Shopping overview](https://developers.expediagroup.com/rapid/lodging/shopping/about-shopping-api): repeated occupancy, deduplicated pricing sets, eight-room normal limit, partial unavailable reasons and Price Check.
- **S3** [Rapid unavailable reason codes](https://developers.expediagroup.com/rapid/lodging/shopping/unavailable-reason-codes): child/infant/adult, age, occupancy and adults-only restrictions.

AI-assisted original synthesis. Property, contract and traveler-review responsibilities remain with the authorized travel provider.
