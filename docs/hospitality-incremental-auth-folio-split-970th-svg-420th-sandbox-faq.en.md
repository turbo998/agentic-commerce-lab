# 🏆 Hospitality, Hotel & Car-Rental Incremental Authorization (`15-Digit TID Incremental Auth`), `<5s 0420` Deposit Release & Dual-Window Folio Split Agent Selection: `Adyen + Oracle OPERA Cloud` vs. `Mews PMS + Stripe` vs. `FreedomPay / Shift4` vs. `Sertifi / Canary` Architecture Guide (🏆 Historic 970th SVG & 420th Sandbox Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing Property Management System (`PMS`) payment authorization chains, `OTA` Virtual Credit Card (`VCC`) dual-window folio routing, and `Visa Condition 13.5` dispute-proof checkout architectures for global hotel chains, resorts, and car-rental fleets
> - **Core Scenarios**: A guest extending their stay by 2 nights where the PMS creates a second standalone `$900` pre-authorization hold instead of chaining onto the check-in **`15-Digit Network Transaction ID (TID)`**—double-locking `$1,800` of the guest's credit limit for 30 days; routing a `$65` room-service wine charge onto Expedia/Booking.com's exact-amount **`OTA Virtual Credit Card (VCC)`** (`$820` Room+Tax ceiling), causing the entire `$885` checkout capture to decline; and unilaterally charging a `$250` smoking or bumper-scratch fee 3 days after checkout without separate signed guest consent, resulting in a `100%` automatic chargeback loss under **`Visa Dispute Condition 13.5`**
> - **Milestone Badge**: **🏆 Historic 970th SVG & 420th Sandbox Dual Major Milestone (Round 527 · #646 · Test #1,524)**
> - **Language / 双语版本**: [**English (Current)**](hospitality-incremental-auth-folio-split-970th-svg-420th-sandbox-faq.en.md) | [**中文 (`hospitality-incremental-auth-folio-split-970th-svg-420th-sandbox-faq.md`)**](hospitality-incremental-auth-folio-split-970th-svg-420th-sandbox-faq.md)

![Hospitality & Car-Rental Incremental Auth, <5s 0420 & Dual-Window Folio Architecture](../assets/svg/970-hospitality-incremental-auth-folio-split-970th-svg-420th-sandbox-2026-12-05.svg)

---

## 1. 📌 Executive Summary

Hospitality (`MCC 3501–3999 / 7011`) and vehicle rental (`MCC 3351–3441 / 7512`) transactions span multi-day stays with dynamic F&B room charges, stay extensions, and split `OTA` vs. guest liability. Applying single-shot e-commerce payment logic causes **double-locked customer credit limits, declined `OTA VCC` settlements, and `100%` chargeback losses on post-checkout damage fees**. Solution Architects must enforce three deterministic hospitality payment gates:
1. **`15-Digit TID` Chained `ISO 8583 0100` Incremental Authorization & Check-Out `<5s ISO 8583 0420` Partial Reversal**: Never initiate a second standalone pre-authorization when a guest extends their stay or accrues F&B charges. Reference the original check-in **`15-Digit Network Transaction ID (TID)`** to execute an in-place `Incremental Authorization`, and transmit an **`ISO 8583 0420 Partial Reversal`** within `<5 seconds` of final checkout capture to immediately release unused incidental deposit holds (`HTTP 422`);
2. **Automated Dual-Window Folio Split (`Folio Window A: OTA VCC [Room + Tax Only]` vs. `Folio Window B: Guest Personal Card [Incidentals]`)**: Detect `OTA` single-use virtual cards (`Expedia / Booking.com / Agoda VCC`) via `BIN` attributes at check-in; hard-lock **`Folio Window A`** to accept only `Room Rate + Statutory Occupancy Tax` transaction codes while routing all `F&B / Minibar / Spa / Parking` charges to **`Folio Window B`** backed by the guest's personal card (`HTTP 403`);
3. **Mandatory `Visa Condition 13.5 / MC 4853` Post-Checkout Signed Damage Consent Gate**: Card-network rules strictly forbid charging unagreed smoking, cleaning, or vehicle-damage penalties to a card on file after checkout without a **separate, itemized guest signature** acknowledging the specific post-checkout charge (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Global Luxury Hotel Chains & Resorts on `Oracle OPERA Cloud (OPI)`**: Choose **`Adyen Hospitality + Oracle OPERA Cloud`**;
- **Cloud-Native Automated Check-In, `OTA VCC` Auto-Split & Instant Deposit Release**: Choose **`Mews PMS + Stripe Terminal / Incremental Auth`**;
- **Multi-Venue Resorts (Hotel + Restaurants + Golf + Spa) Cross-POS Token Sharing**: Choose **`FreedomPay` or `Shift4`**;
- **PCI-Compliant Digital Credit-Card Authorizations & Post-Stay Signed Consent**: Choose **`Sertifi` or `Canary Technologies`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: Why do guests complain that `$1,700` of their credit limit is frozen for 30 days after a `$700` hotel stay?
- **Root Cause**: Issuing unchained standalone authorizations on stay extensions or capturing checkout totals as a new sale without sending an `ISO 8583 0420` partial reversal on the initial hold.
- **Deterministic Architectural Redline (`HTTP 422 UNCHAINED_STANDALONE_PREAUTH_OR_MISSING_SUB5S_0420_RELEASE_BREACH`)**:
  1. **Mandatory `15-Digit TID` Chaining & `<5s 0420` Release**: Bind all mid-stay top-ups and final captures to the check-in `TID`, and automatically emit an `0420` reversal for `Total_Authorized_Cents - Captured_Cents` within `<5s` of checkout (`HTTP 422`).

### Q2: Why do hundreds of `Expedia` and `Booking.com` Virtual Credit Cards (`VCCs`) decline at checkout every month?
- **Root Cause**: Posting a `$20` minibar or parking charge onto the `OTA VCC` folio window, breaching the `VCC`'s exact `Room + Tax` penny ceiling.
- **Deterministic Architectural Redline (`HTTP 403 INCIDENTAL_CHARGE_ROUTED_TO_OTA_VCC_ROOM_FOLIO_VETO`)**:
  1. **Transaction-Code Dual-Folio Firewall**: Restrict `Folio Window A (OTA VCC)` strictly to `Room + Tax` codes; reject any attempt to post incidental codes to `Window A` (`HTTP 403`).

### Q3: Why do we lose `100%` of chargebacks when we bill a guest's card `$250` for smoking in a non-smoking room or scratching a rental bumper after they leave?
- **Root Cause**: Violating `Visa Dispute Condition 13.5` / `Mastercard 4853`, which invalidates delayed penalty charges lacking a separate post-discovery guest signature.
- **Deterministic Architectural Redline (`HTTP 451 UNSIGNED_POST_CHECKOUT_SMOKING_OR_DAMAGE_PENALTY_CHARGE_BREACH`)**:
  1. **Separate Signed Post-Checkout Consent Gate**: Block charging penalty/damage codes post-checkout unless paired with a verified `Signed_Damage_Consent_Token` or routed to insurance/collections (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + Hospitality Control Plane + Sequence)

### 3.1 Hospitality & Car-Rental Payment Orchestration Selection Decision Tree
```mermaid
flowchart TD
    A[Hospitality & Car-Rental Payment Agent Selection] --> B{Property Footprint, PMS Stack & Core Pain Point?}
    B -->|Global Luxury Hotel Chains & Enterprise Car Rental<br/>Running Oracle OPERA Cloud; needs native OPI incremental auth & 0420| C["Adyen Hospitality + Oracle OPERA Cloud<br/>(Native 15-digit TID incremental auth chains + <5s 0420 release)"]
    B -->|Modern Cloud-Native Hotels & Serviced Apartments<br/>Needs automated kiosk check-in & automatic OTA VCC folio splitting| D["Mews PMS + Stripe Terminal<br/>(Automated Window A/B OTA VCC split + instant checkout release)"]
    B -->|Integrated Resorts, Casinos & Multi-Restaurant Properties<br/>Needs cross-venue P2PE token sharing for F&B room charges| E["FreedomPay / Shift4<br/>(Cross-POS P2PE token vault + real-time PMS room-charge lookup)"]
    B -->|Group/MICE Bookings, Corporate Third-Party Cards & Damage Claims<br/>Needs digital 3DS credit-card auths replacing paper/PDF forms| F["Sertifi / Canary Technologies<br/>(PCI-compliant digital card auths + signed Visa 13.5 damage consent)"]
```

### 3.2 End-to-End `15-Digit TID` Incremental Auth, Dual-Window Folio & `Visa 13.5` Control Plane
```mermaid
flowchart LR
    subgraph Stay["Check-In, Mid-Stay & Check-Out Events"]
        S1["Stay Extension: +$400 Auth + Check-Out Release"]
        S2["Folio Charges: $820 OTA Room + $65 Minibar + Fine"]
    end

    subgraph ControlPlane["Deterministic Hospitality & Folio Control Plane"]
        G1["Gate 1: 15-Digit TID Incremental & <5s 0420 Gate<br/>Chain original TID + release unused hold <5s (HTTP 422)"]
        G2["Gate 2: Dual-Window Folio A (OTA) vs B (Guest)<br/>Lock OTA VCC to Room+Tax; route F&B to Guest (HTTP 403)"]
        G3["Gate 3: Visa 13.5 Post-Checkout Damage Gate<br/>Require separate signed consent on penalties (HTTP 451)"]
    end

    subgraph Ledger["100% Settled Folios & Zero Double Holds"]
        L1[Zero Frozen-Limit Complaints + 100% OTA VCC Capture]
    end

    S1 --> G1
    S2 --> G2 --> G3
    G1 & G3 -->|HTTP 409/200 Clean Folio Settlement| L1
```

### 3.3 Dual-Window `OTA VCC` Split, `15-Digit TID` Incremental Top-Up & `<5s 0420` Release Sequence
```mermaid
sequenceDiagram
    autonumber
    participant GUE as Guest / Restaurant POS
    participant G as Hospitality Folio Control Plane
    participant PMS as Hotel PMS (OPERA Cloud / Mews)
    participant PSP as Acquirer Gateway (Adyen / Stripe MCC 7011)

    GUE->>PMS: 1. Check-in on Expedia Prepaid booking: Lock $820 OTA VCC to Folio Window A (Room+Tax only)
    PMS->>PSP: 2. Swipe guest personal card for $500 incidental hold -> Lock to Folio Window B & record 15-digit TID_9901
    GUE->>G: 3. Post $120 steakhouse charge -> Block routing to Window A (prevent HTTP 403 OTA VCC decline); post to Window B
    GUE->>G: 4. Extend stay (+$300 hold needed) -> Chain onto TID_9901 via ISO 8583 0100 Incremental Auth (prevent HTTP 422 double hold)
    GUE->>G: 5. Check-out: Capture $820 on Window A; capture $420 on Window B & send ISO 8583 0420 in <5s to release $380 residual hold (HTTP 409)
```

---

## 4. 📊 4-Platform Hospitality & Car-Rental Payment Comparison Matrix

| Evaluation Dimension | `Adyen + Oracle OPERA Cloud` | `Mews PMS + Stripe` | `FreedomPay / Shift4` | `Sertifi / Canary` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Global luxury hotel chains, resorts & car rental | Cloud-native hospitality & automated dual-window folios | Multi-outlet resorts, F&B POS & casino properties | Digital 3DS credit-card auths & group/damage consent |
| **`15d TID` Incremental Auth & `<5s 0420`** | **Best-in-Class** (native OPI incremental auth & instant release) | **Best-in-Class** (Stripe Incremental Auth + automated void) | **Best-in-Class** (enterprise P2PE terminal incremental support) | Pre-arrival digital authorization layer |
| **`OTA VCC` Detection & Dual-Window Split** | **Best-in-Class** (OPERA routing codes isolate `OTA VCCs`) | **Best-in-Class** (auto-detects `OTA VCC` & creates Window B) | Relies on PMS folio window routing | Collects verified backup card for Window B |
| **`Visa 13.5` Signed Damage Defense** | **Best-in-Class** (links terminal/digital receipts to dispute API) | Strong (digital checkout & receipt trails) | Hardware P2PE audit logs | **Best-in-Class** (dedicated signed itemized authorization forms) |
| **Reference Pricing (`official_list_price`)** | `Interchange++` + OPERA per-room SaaS fee | Per-room/bed PMS fee + payment processing | Gateway transaction fee + acquiring MDR | Flat monthly per-property SaaS fee |

---

## 5. 🧪 `15d TID` Chaining, Dual Folio & `Visa 13.5` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_hospitality_folio_970th_svg_policy` in `lab/webiq_commerce_demo.py` modeling a `$490,000/quarter` unchained double-hold guest compensation, `OTA VCC` incidental-contamination decline, and `Visa Condition 13.5` post-checkout damage chargeback loss pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$490,000/quarter` double-hold complaint, `OTA VCC` decline, and `Visa 13.5` post-checkout chargeback pool, enforcing `15d TID` Incremental Chains + `<5s 0420` Releases + Dual-Window Folio Splits cuts net loss to `$279,300`, **saving `$210,700/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks unchained duplicate holds or missing `<5s 0420` releases (`HTTP 422`), vetoes posting minibar/F&B incidentals onto `OTA VCC` Window A (`HTTP 403`), and halts unsigned post-checkout smoking/damage penalties (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (unchained standalone pre-auth or missing `<5s 0420` release), `HTTP 403` (incidental charge routed to `OTA VCC` room folio), `HTTP 451` (unsigned post-checkout smoking/damage penalty violating `Visa 13.5`), and `HTTP 409` (Historic 970th SVG & 420th Sandbox Dual Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `HospitalityFolio970thSvgPolicyInput` and the dual-window folio router. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0.0%` `OTA VCC` over-limit declines and `0` orphaned deposit holds across 100 multi-night stay traces. |
| **Card 6** | `6/7 · LATENCY` | `TID` chain lookup, transaction-code window routing, and `0420` delta math execute in `< 0.6ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All hotels, resorts, cruise lines, and vehicle/equipment rental fleets; **Not for**: Instant-settlement counter retail. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Chain All Mid-Stay Top-Ups to the Original `15-Digit TID` (`ISO 8583 0100`) & Emit `<5s ISO 8583 0420` Partial Reversals at Checkout**: Eliminate 30-day double credit-limit holds (`HTTP 422`).
- [ ] **Auto-Isolate `OTA VCCs` into `Folio Window A (Room + Tax Only)` & Route All Incidentals to `Folio Window B (Guest Card)`**: Prevent `OTA` virtual card declines (`HTTP 403`).
- [ ] **Require Separate Post-Checkout Signed Itemized Consent Before Charging Smoking or Damage Penalties (`Visa 13.5`)**: Eliminate `100%`-loss post-stay chargebacks (`HTTP 451`).
