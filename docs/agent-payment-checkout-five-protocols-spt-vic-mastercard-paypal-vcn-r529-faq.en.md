# 💳 Agent Payment & Checkout 5-Protocol Selection & Split/Auth Guide: `Stripe Agent Toolkit (SPT)` vs. `Visa Intelligent Commerce (VIC)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `Corporate JIT VCN` (Round 529 · Bilingual Guide #648)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing fiduciary payment control planes across multi-merchant retail marketplaces, OTA automated rebooking, enterprise B2B procurement, and cross-ecosystem shopping agents
> - **Core Scenario**: A buyer approves a `$500` cross-merchant outfit/procurement bundle spanning 3 sellers; if a single shared card or unscoped token is passed to all 3 merchants, Seller A over-capturing by `$80` causes Seller B/C's transactions to fail with `Insufficient Funds`; a buyer sets an automated rule to "buy this flight/GPU if price drops below `$650`," and when the price drops at 03:00 AM, the agent's checkout triggers an interactive bank `3DS2 SMS OTP` challenge while the buyer is asleep—causing `71%` unattended cart abandonment; and corporate single-use virtual cards (`JIT VCNs`) authorized for `$1,000` but captured at `$700` leave `$300` ghost holds open for 30 days, exhausting the company's credit facility
> - **Milestone Badge**: **Nightly Research Round 529 (#648 · SVG #972 · Sandbox #422 · Test #1,526 · Pillar 2 #76)**
> - **Bilingual Edition**: [**English (Current)**](agent-payment-checkout-five-protocols-spt-vic-mastercard-paypal-vcn-r529-faq.en.md) | [**中文版 (`agent-payment-checkout-five-protocols-spt-vic-mastercard-paypal-vcn-r529-faq.md`)**](agent-payment-checkout-five-protocols-spt-vic-mastercard-paypal-vcn-r529-faq.md)

![Agent Payment & Checkout 5-Protocol Selection Architecture](../assets/svg/972-agent-payment-checkout-five-protocols-spt-vic-mc-paypal-vcn-r529-2026-12-06.svg)

---

## 1. 📌 Executive Summary

When commercial AI agents evolve from displaying product links to executing multi-seller checkouts and 03:00 AM unattended price-drop purchases, legacy human checkout assumptions collapse. Across `Stripe SPT`, `Visa VIC`, `Mastercard Agent Pay`, `PayPal Agentic Toolkit`, and `Corporate Single-Use Virtual Cards (JIT VCNs)`, Solution Architects must enforce three deterministic fiduciary payment guardrails:
1. **Zero-PAN Enclave & Per-Merchant `1-Seller-1-Scoped-Sub-Token` Isolation**: Never allow raw 16-digit card numbers (`PAN`) or `CVV` into LLM prompts, memory, or tool arguments (keeping the AI runtime completely outside `PCI-DSS v4.0.1 CDE` scope); for multi-seller carts, mint an isolated child token per seller bound to **`(Seller_MID, Max_Amount_Cents, Currency, TTL <= 900s, Cart_SHA256)`** and verify `sum(Child_Max_Cents) == Approved_Cart_Total_Cents` (preventing Seller A from draining Seller B's allocation, blocking violations with `HTTP 403`);
2. **Daytime `W3C FIDO2 SPC` Hardware-Signed `CIT` + 03:00 AM `15-Digit Network Trace ID` Chained `MIT`**: To eliminate the `71%` unattended `3DS2 SMS OTP` failure rate during overnight auto-purchases, require the buyer to sign the initial Cardholder-Initiated Transaction (`CIT`) mandate via **`W3C Secure Payment Confirmation (FIDO2 Passkey)`** during setup and store the resulting **`15-Digit Network Trace ID`**; when the agent executes the Merchant-Initiated Transaction (`MIT`) at 03:00 AM, attach the original `15-Digit Trace ID` and `FIDO2` cryptogram so issuers approve frictionlessly with full fraud liability shift (blocking unchained `MIT` attempts with `HTTP 422`);
3. **`MCC`-Tiered Capture Drift Corridors (`0%` vs. `+15%`) + `<5s ISO 8583 0420` Auto-Reversal & VCN Zeroing**: Enforce **`0%` upward capture tolerance** for fixed-price retail and SaaS (`MCC 5311/5734`) and a bounded **`+15%` corridor** for catch-weight grocery and hospitality (`MCC 5411/7011`); immediately upon capture (`<5s`), transmit an **`ISO 8583 0420 Partial Reversal`** and close the single-use `JIT VCN` so unused credit returns to the treasury pool instantaneously (blocking violations with `HTTP 451`).

**Architect's 5-Protocol Agent Payment Selection Summary**:
- **Stripe merchants, multi-seller AI marketplaces (`Stripe Connect`) & machine micropayments (`MPP Tempo`)**: Choose **`Stripe Agent Toolkit (Shared Payment Tokens, SPT)`**;
- **Cross-PSP global enterprise retailers, airlines/OTAs & network-level `EMVCo` FIDO2 liability shift**: Choose **`Visa Intelligent Commerce (VIC)`** and **`Mastercard Agent Pay`**;
- **Cross-border D2C storefronts, 400M+ consumer wallet preference & built-in buyer/seller dispute protection**: Choose **`PayPal Agentic Toolkit`**;
- **Legacy B2B suppliers, tail-spend Spot-Buy vendors & any checkout terminal with zero AI API integration**: Choose **`Corporate Single-Use JIT VCNs (`Ramp / Brex / Stripe Issuing / Adyen Issuing`)`** (100% immediate merchant compatibility plus `1.2%–1.75%` interchange rebate).

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: A shopper asks our AI stylist to buy a `$500` 3-item ski outfit across Seller A (`$220`), Seller B (`$130`), and Seller C (`$150`); why does issuing a single `$500` payment token fail in production?
- **Root Cause**: Without per-merchant cryptographic scoping, if Seller A adds `$25` unquoted shipping and captures `$245`, Seller C's `$150` capture fails with `ISO 8583 Code 51 (Insufficient Funds)` because only `$125` remains.
- **Deterministic Architectural Redline (`HTTP 403 PLAINTEXT_PAN_EXPOSURE_OR_UNSCOPED_MULTI_SELLER_TOKEN_VETO`)**:
  1. **Per-Seller Scoped Sub-Tokens**: Mint a separate child token per seller locked to `(Seller_MID, Line_Max_Cents, TTL <= 900s)` and reject any plaintext `PAN` or shared multi-seller token (`HTTP 403`).

### Q2: Why do 71% of our "Auto-Buy on Price Drop" orders fail at 03:00 AM even though the user already clicked "Authorize" the day before?
- **Root Cause**: The agent submitted the 03:00 AM checkout as an unlinked transaction without chaining the daytime `FIDO2 CIT` `15-Digit Network Trace ID`, prompting the issuer ACS to send an SMS OTP to a sleeping user.
- **Deterministic Architectural Redline (`HTTP 422 UNCHAINED_UNATTENDED_MIT_WITHOUT_FIDO2_CIT_TRACE_ID_BREACH`)**:
  1. **Mandatory `CIT-to-MIT` Trace Chaining**: Every unattended `MIT` request must carry `original_cit_network_trace_id (15-Digit)` + `FIDO2` cryptogram (`HTTP 422`).

### Q3: Our B2B procurement agent issued 200 virtual cards (`JIT VCNs`) with `$1,000` caps (`$200k` total), settled `$140k` in actual invoices, yet our bank froze the remaining `$60k` credit line for 30 days—how do we reclaim it immediately?
- **Root Cause**: After final invoice capture, the remaining `$300` per-card pre-auth hold was left to expire naturally instead of firing an immediate `ISO 8583 0420` reversal.
- **Deterministic Architectural Redline (`HTTP 451 MCC_CAPTURE_DRIFT_BREACH_OR_MISSING_SUB5S_0420_VCN_ZEROING`)**:
  1. **`MCC` Drift Cap & `<5s 0420` VCN Zeroing**: Block captures exceeding `MCC` drift caps (`0%` standard / `+15%` catch-weight) and enforce `<5s ISO 8583 0420` release of unused VCN limits upon capture (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + 5-Rail Control Plane + `CIT-to-MIT` Sequence)

### 3.1 5-Protocol Agent Payment & Checkout Selection Decision Tree
```mermaid
flowchart TD
    A[Commercial Agent Payment & Checkout Protocol Selection] --> B{Merchant Ecosystem, Cart Topology & Rebate Goal?}
    B -->|Stripe Ecosystem Merchants, Multi-Seller Connect Splits & AI SaaS<br/>Requires sub-second scoped tokens & MPP micropayments| C["Stripe Agent Toolkit (SPT)<br/>(Seller_MID + Max_Cents Sub-Token + Connect Split)"]
    B -->|Cross-PSP Global Retail, Airlines & Hospitality OTAs<br/>Requires network EMVCo cryptograms & issuer liability shift| D["Visa Intelligent Commerce (VIC) / Mastercard Agent Pay<br/>(FIDO2 Passkey Cryptogram + 15d CIT-to-MIT Trace Chain)"]
    B -->|Cross-Border D2C Storefronts & Consumer Wallet Trust<br/>Requires 1-click wallet checkout & buyer dispute resolution| E["PayPal Agentic Toolkit<br/>(400M+ Wallet Graph + Official Order/Invoice MCP)"]
    B -->|Legacy B2B Suppliers, Spot-Buy Portals & Non-Integrated Web Checkouts<br/>Requires zero merchant code changes + interchange rebate| F["Corporate Single-Use JIT VCN (Ramp / Brex / Stripe Issuing)<br/>(ISO 8583 MID/Cents Lock + <5s 0420 Auto-Zero)"]
```

### 3.2 End-to-End 5-Rail Payment Control Plane, `1-Seller-1-Token` & `CIT-to-MIT` Architecture
```mermaid
flowchart LR
    subgraph CartIntent["Multi-Seller Cart & 03:00 AM Auto-Purchase Stream"]
        C1["3-Seller Split Checkout ($500 Total)"]
        C2["03:00 AM Price-Drop Unattended MIT"]
    end

    subgraph ControlPlane["Deterministic 5-Rail Fiduciary Payment Plane (Zero-PAN)"]
        G1["Gate 1: Zero-PAN & 1-Seller-1-Scoped-Token Gate<br/>Pin (Seller_MID, Max_Cents, 900s TTL) (HTTP 403)"]
        G2["Gate 2: FIDO2 CIT -> 15d Trace ID MIT Gate<br/>Daytime Passkey CIT + 3AM Trace ID chain (HTTP 422)"]
        G3["Gate 3: MCC Drift Corridor & <5s 0420 Zeroing Gate<br/>0% / +15% MCC cap + instant VCN release (HTTP 451)"]
    end

    subgraph Rails["5-Protocol Waterfall Execution"]
        R1[Stripe SPT / Visa VIC / MC Agent Pay / PayPal / JIT VCN]
    end

    C1 --> G1
    C2 --> G2 --> G3
    G1 & G3 -->|HTTP 409/200 Scoped Payment Credential| R1
```

### 3.3 Daytime `W3C FIDO2 SPC` `CIT` Enrollment & 03:00 AM `15-Digit Trace` Unattended `MIT` Sequence
```mermaid
sequenceDiagram
    autonumber
    participant BUY as Buyer / Corporate Approver (Passkey)
    participant G as 5-Rail Payment Control Plane
    participant NET as Visa VIC / MC Agent Pay / Stripe SPT
    participant M as Target Merchant Checkout

    BUY->>G: 1. Daytime setup: Approve auto-purchase if SKU <= $600 via W3C FIDO2 SPC Passkey
    G->>NET: 2. Register initial CIT mandate & persist 15-Digit Network Trace ID_8821
    Note over G,M: 03:15 AM live grounding confirms price dropped to $580
    G->>G: 3. Mint per-seller sub-token (Seller_MID, $580, TTL=900s) (anti-HTTP 403)
    G->>NET: 4. Submit MIT with original CIT Trace ID_8821 + FIDO2 cryptogram (anti-HTTP 422 3DS2 deadlock)
    NET->>M: 5. Settle $580 and fire <5s ISO 8583 0420 to release $20 unused cap (anti-HTTP 451 -> HTTP 409)
```

---

## 4. 📊 5-Protocol Agent Payment & Checkout Comparison Matrix

| Evaluation Dimension | `Stripe Agent Toolkit (SPT)` | `Visa Intelligent Commerce (VIC)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `Corporate Single-Use JIT VCN` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Primary Commercial Use Case** | SaaS billing, AI marketplaces & `Stripe Connect` splits | Cross-PSP global retail, airlines, OTAs & high-ticket | Global retail, digital goods & B2B supplier enablement | Cross-border D2C, wallet buyers & creator payouts | Legacy B2B suppliers, tail-spend POs & universal web forms |
| **Token Scoping Granularity** | **Very Strong** (pins target `Stripe Account`, `Max_Cents` & `TTL`) | **Best-in-Class** (network `VTS` token locked to merchant & cap) | **Best-in-Class** (`MDES` dynamic token bound to context & cap) | Strong (OAuth order-scoped amount lock) | **Very Strong** (`ISO 8583` `<100ms` `MID`, `MCC` & exact cent lock) |
| **Unattended `MIT` Approval Rate** | **High** (Stripe network token optimization) | **Highest** (native `FIDO2` cryptogram + `15d CIT Trace` chain) | **Highest** (network-level agentic cryptogram bypasses SMS OTP) | High (pre-authorized billing agreements) | High (funded corporate balance; zero consumer `3DS` friction) |
| **Fraud Liability Shift** | Relies on `3DS2` or `Stripe Radar` chargeback protection | **Native** (`FIDO2 SPC / Passkey` shifts fraud liability to issuer) | **Native** (biometric cryptographic proof shifts liability) | Covered by PayPal Buyer & Seller Protection | Governed by pre-spend ERP approval + card network dispute rights |
| **Official Reference Pricing (`official_list_price`)** | `2.9% + $0.30` + `Connect` split fees | Acquirer `Interchange++` + network token fee | Acquirer `Interchange++` + network token fee | `3.49% + $0.49` standard commercial rate | **$0 buyer fee** + earns **`1.2%–1.75%` interchange rebate** |

---

## 5. 🧪 `1-Seller-1-Token`, `CIT-to-MIT` Trace & `<5s 0420` Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_agent_payment_r529_policy` in `lab/webiq_commerce_demo.py` (modeling a `$480,000/quarter` exposure pool across multi-seller token over-capture, 03:00 AM `3DS2` SMS abandonment, and unbounded capture drift / unzeroed VCN credit holds; `provenance: "synthetic"`, `independently_reproduced: false`; rail pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$480,000` quarterly cross-seller over-capture, 03:00 AM `3DS2` abandonment, and ghost VCN hold pool, enabling `1-Seller-1-Token` + `CIT-to-MIT` + `<5s 0420` reduces net cost to `$273,600`, **saving `$206,400/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Vetoes plaintext `PAN` exposure or shared multi-seller tokens (`HTTP 403`), blocks unchained 03:00 AM `MIT` checkouts missing `15-Digit CIT Trace ID` (`HTTP 422`), and halts `MCC` capture drift or unzeroed VCN balances (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 403` (plaintext `PAN` or unscoped multi-seller token), `HTTP 422` (unattended `MIT` missing `FIDO2 CIT 15-digit Trace ID`), `HTTP 451` (`MCC` capture drift breach or missing `<5s 0420` VCN zeroing), and `HTTP 409` (Round 529 5-rail payment confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `AgentPaymentR529PolicyInput` contract and 5-rail waterfall router. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 multi-seller cart splits, 03:00 AM OTA rebookings, and `+12%` grocery catch-weight captures, cross-seller over-capture and `3DS2` SMS deadlocks remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | Sub-token cent-conservation check, `15-digit Trace ID` verification, and `MCC` drift gate execute in P95 `< 0.6ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Multi-merchant shopping carts, 03:00 AM price-drop auto-buying, OTA rebooking, and B2B procurement; **Not for**: In-person cash registers. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Isolate `16-Digit PAN/CVV` in a Zero-PAN enclave and mint per-merchant `(Seller_MID, Max_Cents, <=900s TTL)` sub-tokens**: Prevent Seller A from over-charging and starving Seller B/C (preventing `HTTP 403`).
- [ ] **Chain every unattended `MIT` checkout to a daytime `W3C FIDO2 SPC` `CIT` `15-Digit Network Trace ID`**: Eliminate `71%` 03:00 AM `3DS2 SMS OTP` cart abandonment and secure issuer liability shift (preventing `HTTP 422`).
- [ ] **Enforce `MCC` capture drift corridors (`0%` retail / `+15%` grocery & hotel) and fire `<5s ISO 8583 0420` reversals to zero unused `JIT VCN` balances**: Reclaim corporate credit lines immediately upon capture (preventing `HTTP 451`).
