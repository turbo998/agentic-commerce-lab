# 🏆 Agent Payment & Checkout 5-Protocol Selection Playbook: `Stripe Agent Toolkit (SPT)` vs. `Visa Intelligent Commerce (VIC)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `Enterprise Single-Use Virtual Cards (JIT VCN)` Architecture Guide (🏆 Round 490 Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing autonomous checkout, cryptographic mandate verification, and multi-rail payment orchestration for retail e-commerce, OTA travel, B2B procurement, and cross-border marketplaces
> - **Core Scenarios**: Exposing raw 16-digit card numbers (`PAN`) inside LLM prompts (dragging the entire AI cluster into `PCI-DSS v4.0.1 SAQ-D`), issuing a single shared payment token across a 3-merchant split cart so Seller A drains Seller B/C's budget, suffering a **`71%` 3 AM unattended checkout abandonment rate** when an automated price-drop agent triggers an interactive `3DS2 SMS OTP` challenge while the buyer is asleep, and triggering false declines on `+3.8%` grocery catch-weight orders or locking up 15% of corporate credit lines in unswept virtual-card buffers
> - **Milestone Badge**: **🏆 Historic Round 490 Nightly Research Major Milestone (#609 Bilingual SA Guide · SVG #933 · Sandbox #383 · Test #1,487)**
> - **Language / 双语版本**: [**English (Current)**](agent-payment-checkout-five-rails-spt-vic-mastercard-paypal-vcn-r490-faq.en.md) | [**中文 (`agent-payment-checkout-five-rails-spt-vic-mastercard-paypal-vcn-r490-faq.md`)**](agent-payment-checkout-five-rails-spt-vic-mastercard-paypal-vcn-r490-faq.md)

![Agent Payment & Checkout 5-Protocol Selection Architecture](../assets/svg/933-agent-payment-five-rails-spt-vic-mastercard-r490-2026-12-04.svg)

---

## 1. 📌 Executive Summary

When enterprise commercial agents graduate from "conversational product discovery" to "autonomous price-drop execution, multi-merchant split checkout, and unattended B2B spot buying," **the payment and mandate protocol layer determines conversion rate, fraud liability shift, and PCI compliance scope**. Relying on raw card credentials or a single static virtual-card pattern introduces three catastrophic failure modes:
1. **Raw `PAN` Exposure & Cross-Seller Token Draining (`PCI CDE Explosion & Budget Over-Capture`)**: Allowing 16-digit `PAN` or `CVV` values into model context windows, LangGraph state checkpoints, or OpenTelemetry logs drags the entire AI stack into `PCI-DSS v4.0.1 CDE (SAQ-D)`. Furthermore, issuing one shared `$500` payment token across a 3-merchant cart allows Merchant A to capture all `$500`, starving Merchants B and C;
2. **3 AM Unattended `MIT` Deadlock on Interactive `3DS2 SMS OTP` (`71% Cart Expiration`)**: When a buyer instructs an agent at 2 PM to *"buy this flight if it drops below `$450`"* and goes to sleep, an unlinked checkout attempt at 3 AM is treated by the issuer as an anonymous Customer-Initiated Transaction (`CIT`), triggering an interactive `3DS2 SMS OTP` challenge that times out;
3. **Grocery Catch-Weight False Declines & Unswept Zombie `VCN` Float (`MCC Drift & Credit Lockup`)**: Locking a virtual card to exact cents (`0%` buffer) causes immediate `ISO 8583 Code 51` declines when a grocery order (`MCC 5411`) weighs in `+$3.40` heavier; conversely, adding a blanket `+15%` buffer without firing an automated `<5s ISO 8583 0420` partial reversal upon capture traps 15% of corporate credit limits in zombie float.

**Architect's 5-Protocol Selection Verdict at a Glance**:
- **Merchants on Stripe / Stripe Connect Marketplaces (Native API-Level Split & Seller Scoping)**: Choose **`Stripe Agent Toolkit (`Shared Payment Tokens, SPT`)`**;
- **Cross-PSP Open Retail E-Commerce & Global OTA Travel**: Choose **`Visa Intelligent Commerce (`VIC`) + Visa Trusted Agent Protocol (`TAP`)`** (`VTS` network tokens + `RFC 9421` edge signatures + issuer fraud liability shift);
- **High-Ticket Consumer Retail & Enterprise B2B Commercial Card Flows**: Choose **`Mastercard Agent Pay`** (`MDES` agentic tokens + `DSRP` cryptographic cryptograms + biometric Passkeys);
- **Cross-Border D2C Stores & Shoppers Preferring Wallet / `Pay in 4`**: Choose **`PayPal Agentic Toolkit (`Fastlane / Vault v3`)`**;
- **Long-Tail Legacy Websites, Phone `IVR`, or Unmodified ERP Portals**: Choose **`Enterprise Single-Use Virtual Cards (`JIT VCN`: Stripe Issuing / Ramp / Brex / Adyen Issuing)`** with `<100ms ISO 8583` real-time `MID` locking and `1.2%–1.75%` interchange rebate recovery.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we guarantee the LLM never touches card numbers while preventing one seller in a multi-merchant cart from over-charging another seller's share?
- **Root Cause**: Passing payment credentials through LLM tool arguments or minting a single omnibus token for a multi-seller checkout session.
- **Deterministic Architectural Redline (`HTTP 403 RAW_PAN_EXPOSURE_OR_UNSCOPED_MULTI_SELLER_TOKEN_VETO`)**:
  1. **Out-of-Band Fiduciary Token Injection (`PCI SAQ-A` Isolation)**: The LLM planner only sees opaque references (`checkout_session_id`, `mandate_id`); scoped payment tokens (`spt_` / `VTS` / `MDES` / `VCN`) are injected exclusively inside the deterministic egress enclave;
  2. **`1-Seller-1-Scoped-Child-Token` Conservation Invariant**: For an $N$-merchant cart, mint $N$ disjoint child tokens each locked to `(Allowed_Seller_MID, Max_Capture_Cents, TTL <= 900s)` such that $\sum_{i=1}^{N}\text{Child\_Cap}_i \equiv \text{Cart\_Authorized\_Total}$ (`HTTP 403` on any raw PAN or shared multi-seller token).

### Q2: How can an agent execute a price-drop purchase at 3 AM without getting blocked by a `3DS2 SMS OTP` screen while the user is asleep?
- **Root Cause**: Submitting an unattended 3 AM execution as a standalone transaction without cryptographic linkage to the user's daytime hardware authentication.
- **Deterministic Architectural Redline (`HTTP 422 UNLINKED_UNATTENDED_MIT_3DS2_DEADLOCK_BREACH`)**:
  1. **Daytime `W3C FIDO2 SPC` Hardware Passkey `CIT` Registration**: When the buyer creates the standing rule (`SKU_GTIN`, `Max_Price`, `Expiry`), require an out-of-band `W3C Secure Payment Confirmation (SPC)` passkey signature and execute an initial `$0 / Account Verification CIT` to obtain the **`15-Digit Network Trace ID` (`Visa TID / Mastercard Banknet Reference`)**;
  2. **3 AM Chained `MIT` (`Standing Instruction`) Execution**: Attach the original `15-Digit Network Trace ID` and `FIDO2` cryptogram to the 3 AM `MIT` authorization request so issuers approve frictionlessly with full fraud liability shift (`HTTP 422` if any unattended `MIT` lacks a linked `15-digit CIT Trace ID`).

### Q3: How do we prevent `+3.8%` grocery catch-weight orders from declining on exact-dollar locks without leaving 15% of our virtual-card credit line frozen forever?
- **Root Cause**: Applying static tolerance rules across all merchant categories and failing to sweep unused pre-authorization holds upon settlement.
- **Deterministic Architectural Redline (`HTTP 451 MCC_OVER_CAPTURE_DRIFT_OR_UNSWEPT_VCN_FLOAT_BREACH`)**:
  1. **`MCC`-Tiered Over-Capture Drift Corridors**:
     - Digital Goods & Fixed-Price Electronics (`MCC 5732 / 5817`): **`0.0%` tolerance** (exact cent lock);
     - B2B Parcel Freight & Shipping Adjustments (`MCC 4215`): **`<= +2.0%` tolerance**;
     - Fresh Grocery Catch-Weight & Hospitality (`MCC 5411 / 5812`): **`<= +15.0%` tolerance**;
  2. **Sub-`5s` Post-Capture `ISO 8583 0420` Residual Float Sweep**: Within `<5 seconds` of final capture, automatically transmit an `ISO 8583 0420 Partial Reversal` and zero out the single-use `VCN` ceiling (`HTTP 451` on corridor breach or unswept residual float).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + 5-Rail Control Plane + `CIT-to-MIT` Sequence)

### 3.1 Agent Payment & Checkout 5-Protocol Selection Decision Tree
```mermaid
flowchart TD
    A[Agent Payment & Checkout Protocol Selection] --> B{Merchant PSP Ecosystem & Workload?}
    B -->|Merchant on Stripe / Stripe Connect<br/>Needs API-native split & seller-scoped tokens| C["Stripe Agent Toolkit (SPT)<br/>(spt_ token locked to Seller Account + Max Cents + TTL)"]
    B -->|Cross-PSP Open Retail & Global OTA Travel<br/>Needs anti-bot trust & issuer liability shift| D["Visa Intelligent Commerce (VIC + TAP)<br/>(VTS network token + RFC 9421 TAP + liability shift)"]
    B -->|High-Ticket Retail & Enterprise B2B Cards<br/>Needs Passkey & MDES DSRP cryptograms| E["Mastercard Agent Pay<br/>(MDES Agentic Token + DSRP dynamic cryptogram)"]
    B -->|Cross-Border D2C & Wallet-First Buyers<br/>Needs vaulted wallet & Pay-in-4 protection| F["PayPal Agentic Toolkit<br/>(Fastlane / Vault order-bound token + Seller Protection)"]
    B -->|Unmodified Legacy Web / Phone IVR / Tail Vendors<br/>Needs universal card acceptance + interchange rebate| G["Enterprise Single-Use Virtual Card (JIT VCN)<br/>(Stripe Issuing / Ramp / Brex <100ms ISO 8583 MID lock)"]
```

### 3.2 End-to-End 5-Rail Payment Routing, `1-Seller-1-Token` & `MCC` Drift Control Plane
```mermaid
flowchart LR
    subgraph LLMZone["LLM Orchestration Zone (Zero-PAN Scope)"]
        P1["Structured Cart Proposal<br/>(checkout_hash + SKU quantities only)"]
    end

    subgraph Enclave["Deterministic Fiduciary Payment Control Plane"]
        G1["Gate 1: Zero-PAN & 1-Seller-1-Token Gate<br/>Mint per-(Seller_MID, Max_Cents, 900s) token (HTTP 403)"]
        G2["Gate 2: FIDO2 CIT -> 15-Digit Trace ID MIT Gate<br/>Unattended 3 AM execution with 0% 3DS deadlock (HTTP 422)"]
        G3["Gate 3: MCC Drift Corridor & <5s 0420 Sweep Gate<br/>0% retail / +2% freight / +15% grocery + float sweep (HTTP 451)"]
    end

    subgraph Rails["5-Protocol Smart Waterfall Execution"]
        R1["Rail 1: Stripe SPT (Native Connect)"]
        R2["Rail 2/3: Visa VIC / Mastercard Agent Pay"]
        R3["Rail 4: PayPal Agentic Toolkit"]
        R4["Rail 5: Single-Use JIT VCN (+1.5% Rebate)"]
    end

    P1 --> G1 --> G2 --> G3
    G3 -->|HTTP 409/200 Scoped Cryptogram| R1 & R2 & R3 & R4
```

### 3.3 Daytime `W3C FIDO2 SPC CIT` Binding & 3 AM Chained `MIT` Settlement Sequence
```mermaid
sequenceDiagram
    autonumber
    participant U as Buyer (W3C FIDO2 Passkey)
    participant CP as Fiduciary Payment Control Plane
    participant NET as Card Network (Visa VIC / MC MDES / Stripe)
    participant M as Merchant Checkout PSP

    U->>CP: 1. 14:00 Daytime: Sign standing mandate ("Sony Headphones <= $275") via FIDO2 SPC Passkey
    CP->>NET: 2. Execute CIT verification -> Receive 15-digit Network Trace ID (TID_998123456789012)
    Note over CP,M: 03:15 AM: Microsoft Web IQ verifies live price drop to $269.00 in stock
    CP->>CP: 3. Verify checkout_hash + Mint child token locked to Seller_MID & $269.00 (MCC 5732 0% drift)
    CP->>M: 4. Submit scoped token + MIT Standing-Instruction flag + 15-digit TID_998123456789012
    M->>NET: 5. Acquirer forwards MIT authorization with chained 15-digit CIT Trace ID & cryptogram
    NET-->>M: 6. Issuer validates CIT-to-MIT chain -> Frictionless approval (0% 3DS2 OTP deadlock + liability shift)
    M-->>CP: 7. Capture confirmed; control plane fires <5s ISO 8583 0420 reversal on any residual hold (HTTP 409)
```

---

## 4. 📊 5-Protocol Agent Payment & Checkout Comparison Matrix

| Evaluation Dimension | `Stripe Agent Toolkit (SPT)` | `Visa Intelligent Commerce (VIC)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `Enterprise Single-Use VCN` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Cryptographic Credential** | `spt_` Shared Payment Token bound to Stripe Seller Account | `VTS` 16-digit network token + `RFC 9421 Visa TAP` signature | `MDES` agentic token + `DSRP` cryptogram + Passkey | Vaulted PayPal order-scoped billing token | 16-digit JIT virtual card + `<100ms ISO 8583` webhook |
| **Merchant Integration Effort** | Low (native for Stripe / Connect merchants) | Low–Medium (standard EMVCo token + edge `TAP` verification) | Low–Medium (standard Mastercard MDES + DSRP) | Low (native for PayPal Checkout merchants) | **Zero** (works on 100% of legacy Visa/MC checkouts) |
| **Multi-Seller `1-Seller-1-Token` Lock** | **Best-in-Class** (`seller_account`, `max_amount`, `expires_at`) | **Best-in-Class** (network-enforced merchant & amount lock) | **Best-in-Class** (network-enforced `MID` & `MCC` controls) | Strong (order-level agreement cap) | **Best-in-Class** (first-swipe `<100ms` `Acquirer_MID` pin) |
| **Fraud Liability Shift** | Via underlying `3DS2 / FIDO2 SPC` or Radar | **Native** (Visa Passkey + `CIT-to-MIT` network token shift) | **Native** (Mastercard Biometric Passkey shift) | Covered by PayPal Seller Protection | Mitigated via exact-cent single-use cap & auto-revoke |
| **Reference Pricing (`official_list_price`)** | `2.9% + $0.30` standard acquiring (`$0` extra SPT fee) | Network token & acquiring rates | Network token & MDES rates | `3.49% + $0.49` standard PayPal rate | `$0` buyer fee; **earns `1.20%–1.75%` interchange rebate** |

---

## 5. 🧪 5-Rail Payment Routing & `CIT-to-MIT` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_agent_payment_five_rails_r490_policy` in `lab/webiq_commerce_demo.py` modeling a `$520,000/quarter` multi-seller token drain, 3 AM `3DS2` unattended abandonment, catch-weight false decline, and zombie VCN float risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; rail fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$520,000/quarter` payment decline, multi-seller over-capture, and VCN float risk pool, enforcing `1-Seller-1-Token` + `FIDO2 CIT-to-MIT` + `MCC` Drift Corridors + `<5s 0420` Sweeps cuts net loss to `$296,400`, **saving `$223,600/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Vetoes raw `PAN` in prompts or shared multi-seller tokens (`HTTP 403`), blocks unlinked 3 AM `MIT` checkouts (`HTTP 422`), and rejects over-corridor captures or unswept VCN float (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 403` (raw `PAN` exposure or shared multi-seller token), `HTTP 422` (unattended `MIT` missing `FIDO2 CIT` `15-digit Trace ID`), `HTTP 451` (`MCC` over-capture drift breach or unswept `VCN` residual float past `5s`), and `HTTP 409` (5-rail smart cascade & `<5s 0420` confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `AgentPaymentFiveRailsR490PolicyInput` and the 5-rail waterfall selector. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `100.0%` cent conservation and `0%` 3 AM `3DS2` deadlock across 100 multi-seller cart permutations. |
| **Card 6** | `6/7 · LATENCY` | Egress child-token derivation, `15-digit Trace ID` binding, and `<100ms ISO 8583` check complete in `< 1.1ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All transactional retail, OTA travel, and B2B procurement agents; **Not for**: Read-only affiliate link directories with zero checkout execution. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Zero-`PAN` Enclave Isolation & `1-Seller-1-Scoped-Child-Token` Partitioning**: Never expose raw 16-digit `PAN/CVV` to LLM context; mint a distinct child token per `(Seller_MID, Max_Cents, <=900s TTL)` (`HTTP 403`).
- [ ] **Daytime `W3C FIDO2 SPC CIT` to Unattended 3 AM `15-Digit Trace ID MIT` Chaining**: Bind every unattended execution to the initial hardware-signed `15-digit Network Trace ID` to eliminate `3DS2 SMS OTP` deadlocks (`HTTP 422`).
- [ ] **`MCC`-Tiered Drift Corridors (`0% / +2% / +15%`) & `<5s ISO 8583 0420` Float Sweep**: Enforce category-specific capture tolerances and sweep unused `VCN` buffers within 5 seconds of settlement (`HTTP 451`).
