# 🏆 Hospitality, Hotel & Car-Rental Incremental Authorization (`TID Incremental Auth`), `<5s 0420` Deposit Release & Dual-Window Folio Split Agent Selection: `Adyen + Oracle OPERA Cloud` vs. `Mews PMS + Stripe` vs. `FreedomPay / Shift4` vs. `Sertifi / Canary` Architecture Guide (🏆 930th SVG & 380th Sandbox Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing check-in authorization holds, in-stay incremental authorizations, OTA Virtual Card (`VCN`) folio splitting, and post-checkout dispute-safe settlement agents for hotel chains, resorts, car-rental fleets, and Property Management Systems (`PMS`)
> - **Milestone Badge**: **🏆 930th SVG Architecture Diagram Major Milestone (`#930`) & 380th Interactive Policy Sandbox Major Milestone (`#380`) Dual Major Milestone! Also Round 487, 606th Bilingual SA Decision Guide, 221st Pillar-3 Retail/OTA Guide & 1,484th Deterministic Unit Test!**
> - **Core Scenarios**: Firing a second standalone `$1,950` authorization when a guest extends their stay instead of an **`ISO 8583 0100 Incremental Authorization` linked to the original `15-digit TID`** (freezing `$3,450` of the guest's credit limit), failing to send an immediate **`ISO 8583 0420 Partial Reversal`** at check-out for unused incidental deposits (`30-day` hold lock + Visa/Mastercard Misuse of Auth fees), routing a guest's `$180` minibar/spa charges onto an Expedia/Navan **`Room + Tax Only` Single-Use `VCN`** and causing the entire `$1,380` room capture to decline, and unilaterally charging `$500` post-checkout smoking or vehicle-damage penalties to the card on file in violation of **Visa Dispute Condition 13.5 / Mastercard Delayed-Charge Rules (`100%` chargeback loss)**
> - **Language / 双语版本**: [**English (Current)**](hospitality-hotel-car-rental-incremental-auth-adyen-stripe-930th-svg-faq.en.md) | [**中文 (`hospitality-hotel-car-rental-incremental-auth-adyen-stripe-930th-svg-faq.md`)**](hospitality-hotel-car-rental-incremental-auth-adyen-stripe-930th-svg-faq.md)

![Hospitality, Hotel & Car-Rental Incremental Auth, 0420 Deposit Release & Split Folio Architecture](../assets/svg/930-hospitality-hotel-car-rental-incremental-auth-930th-svg-2026-12-02.svg)

---

## 1. 📌 Executive Summary

In lodging (`MCC 3501–3999 / 7011`) and vehicle rental (`MCC 3351–3441 / 7512`), the final transaction amount is unknown at check-in or vehicle pick-up. Applying standard e-commerce single-auth/single-capture logic to a hospitality or car-rental agent creates three severe financial and guest-experience failures:
1. **Standalone Re-Auth Double-Holds & `30-Day` Frozen Deposits (`Missing TID Incremental & 0420 Reversal`)**: A guest checks in with a `$1,500` pre-authorization (`$1,200` room + `$300` incidentals) and later extends their stay or charges `$450` at the resort restaurant. If the PMS fires a new standalone `$1,950` authorization instead of a **`TID`-linked `ISO 8583 0100 Incremental Authorization` (`+$450`)**, the guest's card has `$3,450` frozen simultaneously. Worse, if the final bill at check-out is `$1,240` and the PMS captures `$1,240` without immediately emitting an **`ISO 8583 0420 Partial Reversal`** for the unused `$260`, that `$260` remains frozen on the guest's card for up to `30 days` and triggers card-network **Misuse of Authorization System Fees (`$0.09–$0.45+` / `0.35%–0.50%`)**;
2. **OTA / TMC Virtual Card (`VCN`) Incidental Routing Collisions (`Over-Cap VCN Decline`)**: Single-use virtual cards issued by OTAs (`Booking.com / Expedia`) or corporate travel platforms (`Navan / Concur`) are hard-capped at `Room_Rate + Mandatory_Tax = $1,200.00`. Merging `$180` of guest minibar or spa charges onto Folio Window A (`OTA VCN`) causes the `$1,380` capture to fail with `Decline Code 51/61`;
3. **Unconsented Post-Checkout Smoking / Damage Charges (`100%` `Visa 13.5 / 10.4` Chargeback Defeat)**: Under **Visa and Mastercard Lodging & Car-Rental Delayed/Amended Charge Rules**, a merchant may process post-checkout delayed charges (`<= 90 days`) **only** for unbilled F&B, minibar, or toll charges—**never** for room smoking fines, broken furniture, or vehicle collision damage without a **separate, post-inspection cardholder signature**.

**Architect's Selection Verdict at a Glance**:
- **Global Hotel Chains, Luxury Resorts & Car-Rental Fleets Standardized on `Oracle OPERA Cloud PMS`**: Choose **`Adyen Hospitality` + `Oracle OPERA (OPI)`**;
- **Cloud-Native Boutique Hotels, Serviced Apartments & Self-Service Check-In Kiosks**: Choose **`Mews PMS + Mews Payments / Stripe Terminal`**;
- **North American Casino Resorts, Multi-Outlet F&B & Theme Parks (`Micros POS + PMS` sync)**: Choose **`FreedomPay` or `Shift4`**;
- **Eliminating Paper/Fax Credit-Card Authorization Forms & Capturing Signed Post-Inspection Damage Consent**: Choose **`Sertifi` or `Canary Technologies`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we increase a guest's authorization hold mid-stay without double-freezing their card limit, and how do we release unused incidental deposits in `<5 seconds` at check-out?
- **Root Cause**: Treating in-stay folio increases as independent `0100` authorizations and relying on passive 30-day issuer expiration for unused deposit balances.
- **Deterministic Architectural Redline (`HTTP 422 STANDALONE_REAUTH_DOUBLE_HOLD_OR_MISSING_0420_REVERSAL_BREACH`)**:
  1. **`15-Digit TID` Chained `ISO 8583 0100` Incremental Authorizations**: Persist the initial check-in authorization's `15-digit Transaction Identifier (TID)`; whenever cumulative folio charges approach the hold ceiling, emit an incremental authorization referencing that exact `TID` for the delta (`+\Delta$`) only;
  2. **Atomic Check-Out Capture + `<5s ISO 8583 0420 Partial Reversal`**: At check-out, if `Total_Authorized_Hold > Final_Captured_Folio`, dispatch an explicit `0420 Partial Reversal` for `Unused_Hold = Total_Authorized_Hold - Final_Captured_Folio` within `<5s` (`HTTP 422` if standalone re-auth is attempted or `0420` is omitted).

### Q2: How do we prevent `$180` minibar or room-service charges from causing an OTA Virtual Card (`VCN`) to decline at check-out?
- **Root Cause**: Failing to partition folio windows by payment-instrument scope at check-in.
- **Deterministic Architectural Redline (`HTTP 403 OTA_VCN_INCIDENTAL_FOLIO_ROUTING_COLLISION_VETO`)**:
  1. **Automated Dual-Window Folio Split (`Folio A: OTA VCN` vs. `Folio B: Guest Personal Card`)**:
     - **Folio Window A (`OTA / Corporate VCN`)**: Restricted exclusively to `Transaction_Codes IN (ROOM_RATE, OCCUPANCY_TAX, CITY_TAX)` with `Capture_Cents <= VCN_Exact_Ceiling_Cents`;
     - **Folio Window B (`Guest Personal EMV / Apple Pay Card`)**: Automatically receives all `F&B`, `MINIBAR`, `SPA`, `PARKING`, and `UPGRADE` line items (`HTTP 403` if any incidental code is routed to Window A).

### Q3: Why do hotels and car-rental agencies lose `100%` of chargebacks on post-checkout smoking fines and vehicle damage charges—and how do we make them dispute-proof?
- **Root Cause**: Pushing unilateral penalty/damage charges onto the original check-in authorization token, which violates **Visa Dispute Condition 13.5 / Mastercard Delayed-Charge Rules**.
- **Deterministic Architectural Redline (`HTTP 451 UNCONSENTED_POST_CHECKOUT_DAMAGE_OR_SMOKING_CHARGE_BREACH`)**:
  1. **Hard Filter on Unconsented Post-Checkout Penalty Codes**: Restrict automated post-checkout delayed charges strictly to `ITEMIZED_MINIBAR / LATE_RESTAURANT_VOUCHER / ELECTRONIC_TOLL`;
  2. **Separate Post-Inspection `3DS2 / FIDO2` Signed Damage Settlement Link**: Block direct MIT charges for `SMOKING_FINE / PROPERTY_DAMAGE / COLLISION_DEDUCTIBLE` (`HTTP 451`) and automatically dispatch an itemized `Sertifi / Canary` digital settlement link containing timestamped inspection photos/particulate logs for separate `3DS2 / Passkey` authorization.

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + End-to-End Lodging Control Plane + Incremental Auth & `0420` Sequence)

### 3.1 Hospitality, Hotel & Car-Rental Payment Selection Decision Tree
```mermaid
flowchart TD
    A[Hospitality, Hotel & Car-Rental Payment Agent Selection] --> B{Property Scale & Existing PMS Stack?}
    B -->|Global Hotel Chains / Luxury Resorts / Car-Rental Fleets<br/>Running Oracle OPERA Cloud PMS & global acquiring| C["Adyen Hospitality + Oracle OPERA (OPI)<br/>(Native 15-digit TID incremental auth + <5s 0420 deposit release)"]
    B -->|Cloud-Native Boutique Hotels / Serviced Apartments<br/>Needs kiosk check-in & automated OTA VCN folio routing| D["Mews PMS + Mews Payments / Stripe Terminal<br/>(Automated Window A/B OTA VCN vs. guest card split)"]
    B -->|North American Casino Resorts & Multi-Outlet F&B<br/>Needs Micros POS room-charge sync & hardware P2PE| E["FreedomPay / Shift4 Hospitality<br/>(Cross-outlet POS/PMS token sharing + P2PE encryption)"]
    B -->|Corporate Third-Party Billing & Post-Checkout Damage<br/>Needs PCI-compliant digital auth & signed damage links| F["Sertifi / Canary Technologies<br/>(Replaces fax auth forms with 3DS2 + signed damage consent)"]
```

### 3.2 End-to-End `TID` Incremental Auth, Dual-Window Folio Split & `<5s 0420` Control Plane
```mermaid
flowchart LR
    subgraph Events["Check-In, In-Stay & Check-Out Events"]
        E1["Check-In + 2-Night Extension + F&B Charge"]
        E2["OTA Prepaid VCN ($1,200) + $180 Minibar"]
        E3["Check-Out Deposit Release / Smoking Claim"]
    end

    subgraph ControlPlane["Deterministic Incremental Auth, Split Folio & Delayed-Charge Gate"]
        G1["Gate 1: TID Incremental Auth & <5s 0420 Gate<br/>Chain 15-digit TID + Instant 0420 release (HTTP 422)"]
        G2["Gate 2: Dual-Window OTA VCN Folio Split Gate<br/>Room+Tax -> Window A / Incidentals -> B (HTTP 403)"]
        G3["Gate 3: Visa 13.5 Damage Consent Gate<br/>Block silent damage charge + Send 3DS2 link (HTTP 451)"]
    end

    subgraph Networks["Card Networks & Acquiring Ledger"]
        N1["Visa / Mastercard 15-Digit TID Lifecycle<br/>(0 Double-Holds · 0 Misuse Fees)"]
        N2[("Hotel / Rental Settlement Ledger<br/>(0% Visa 13.5 Chargeback Loss)")]
    end

    E1 --> G1
    E2 --> G2
    E3 --> G1
    E3 --> G3
    G1 -->|Pass| G2
    G2 -->|Pass| G3
    G3 -->|0100 Incremental / 0420 Reversal| N1
    N1 -->|HTTP 409/200 Exact Settlement| N2
```

### 3.3 Check-In Hold, `TID` Incremental Auth, Dual-Folio Split & `<5s 0420` Deposit Release Sequence
```mermaid
sequenceDiagram
    autonumber
    participant G as Guest
    participant PMS as Hotel PMS & Checkout Agent
    participant GATE as Lodging Auth & Folio Gate
    participant ISS as Card Network / Issuer (Visa/MC)

    G->>PMS: 1. Check-in (OTA VCN covers $1,200 Room+Tax; Guest taps personal card for $300 incidentals)
    PMS->>GATE: 2. Initialize Folio Window A (OTA VCN: Room+Tax only) & Window B (Guest Card: Incidentals)
    GATE->>ISS: 3. Place $300 initial auth on Guest Card -> Receive 15-digit TID = 998877665544332
    G->>PMS: 4. Charge $450 restaurant dinner to room (exceeding initial $300 hold)
    PMS->>GATE: 5. Request hold increase: Block standalone re-auth! Send Incremental Auth (+$250) on TID 998877665544332
    ISS-->>GATE: 6. Single hold smoothly increased to $550 (Zero double-hold on guest card)
    G->>PMS: 7. Check-out: Folio A captures $1,200 on OTA VCN; Folio B totals $450 ($100 unused hold)
    GATE->>ISS: 8. Atomic Check-Out: Capture $450 + emit <5s ISO 8583 0420 Partial Reversal for $100 (HTTP 409)
```

---

## 4. 📊 4-Platform Hospitality & Car-Rental Payment Selection Matrix

| Evaluation Dimension | `Adyen Hospitality + OPERA Cloud` | `Mews PMS + Mews Payments` | `FreedomPay / Shift4` | `Sertifi / Canary Technologies` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Global hotel chains, luxury resorts & international car-rental fleets | Cloud-native boutique hotels, aparthotels & self-check-in kiosks | North American casinos, resorts & multi-venue F&B complexes | Digital credit-card authorization forms & post-checkout damage consent |
| **`TID` Incremental Auth & `<5s 0420` Release** | **Best-in-Class** (native Oracle OPI integration with automated `0420` release) | **Best-in-Class** (unified PMS + payments auto-adjusts and releases holds) | **Strong** (supports major legacy PMS incremental auth workflows) | Single-event digital authorization links |
| **Automated `OTA VCN` Dual-Folio Routing** | BIN-level VCN detection & OPERA routing rules | **Best-in-Class** (auto-parses Channel Manager VCN rules into Window A/B) | Driven by upstream PMS routing rules | Automates virtual-card fax/email ingestion into PMS |
| **Post-Checkout Damage / Smoking Consent** | Omnichannel tokenization & representment defense | Mobile check-out folio sign-off | Cross-venue signature capture | **Best-in-Class** (purpose-built `3DS2` digital consent forms with inspection evidence) |
| **Reference Pricing (`official_list_price`)** | `€0.11` processing + `Interchange++` (+ OPERA license) | Per-bed/room PMS fee + integrated acquiring MDR | Gateway tx fee + negotiated acquiring | `$150–$450/property/mo` SaaS subscription |

---

## 5. 🧪 Hospitality Incremental Auth & Folio Split Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_hospitality_incremental_auth_930th_policy` in `lab/webiq_commerce_demo.py` modeling a `$470,000/quarter` standalone re-auth misuse fee, `OTA VCN` incidental over-cap decline, 30-day deposit-hold complaint, and unconsented post-checkout damage chargeback loss risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; provider pricing labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$470,000/quarter` auth misuse fee, `OTA VCN` decline, and post-checkout damage chargeback risk pool, enforcing `TID` Incremental Auths + `<5s 0420` Releases + Dual-Window Folio Splits + Damage Consent Locks cuts net loss to `$267,900`, **saving `$202,100/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks a standalone `$1,950` re-authorization and missing check-out `0420` reversal (`HTTP 422`), and intercepts a `$180` minibar charge routed to a `Room+Tax` `OTA VCN` (`HTTP 403`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (unprotected baseline), `HTTP 422` (standalone re-auth double-hold or missing `<5s 0420` partial reversal), `HTTP 403` (routing guest incidentals to `Room+Tax` `OTA VCN`), `HTTP 451` (unconsented post-checkout smoking/damage charge violating `Visa 13.5`), and `HTTP 409` (optimized hospitality settlement confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `HospitalityIncrementalAuth930thPolicyInput` and the `TID` incremental + `0420` conservation rules. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `100.0%` instant deposit release and `0.00%` `OTA VCN` over-cap declines across 100 multi-night stay extension and F&B room-charge simulations. |
| **Card 6** | `6/7 · LATENCY` | Local folio routing and `0420` reversal delta calculation complete in `< 0.9ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Hotels, resorts, car-rental fleets, cruise lines, and EV charging holds; **Not for**: Instant-settlement fixed-price convenience stores. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **`15-Digit TID` Chained `ISO 8583 0100` Incremental Authorizations**: Never fire a second standalone authorization when a guest extends their stay or adds F&B charges; always append to the original `TID` (`HTTP 422`).
- [ ] **Check-Out `<5s ISO 8583 0420 Partial Reversal` for Unused Deposits**: Immediately release `Total_Authorized - Final_Captured` at check-out to eliminate 30-day card holds and card-network Misuse of Auth fees.
- [ ] **Automated Dual-Window Folio Split (`Window A: OTA VCN [Room+Tax]` vs. `Window B: Guest Card [Incidentals]`)**: Prevent minibar, F&B, and spa charges from colliding with capped OTA/Corporate virtual cards (`HTTP 403`).
- [ ] **Ban Unconsented Post-Checkout Smoking / Damage Charges**: Require a separate post-inspection `3DS2 / Passkey` signed settlement link (`Sertifi / Canary`) for any damage or penalty claim (`HTTP 451`).
