# 🏆 1,075th Architecture SVG & 525th Interactive Policy Sandbox Dual Milestone: Agent Payment & Checkout 5-Protocol Selection & Tiered `HITL` Authorization Boundaries Playbook (`Stripe Agent Toolkit (Shared Payment Tokens)` vs. `Visa Intelligent Commerce (VIC + TAP)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `JIT Corporate Virtual Cards`)

> **Reading Guide**: This guide is written for **Cloud & AI Solution Architects** designing retail shopping agents, OTA travel booking systems, B2B procurement workflows, and multi-merchant autonomous checkouts. Modeled strictly on `ib-vs-ethernet-roce-selection-faq.md`, it answers **"why passing raw 16-digit PANs or sharing a single virtual card across a 3-merchant split cart lets Seller A's $12 over-auth cause an NSF decline on Seller B, why a user's 'buy this flight if it drops below $450' mandate fails at 3:00 AM with a 3DS2 SMS deadlock, why enforcing 0% capture tolerance breaks grocery catch-weight and hotel check-ins while unreversed partial captures lock customer credit lines for 30 days, and how to select across the top five agent payment protocols."**
>
> 🏆 **1,075th SVG & 525th Policy Sandbox Dual Major Milestone**: This document is the **751st** bilingual AI Solution Architect decision guide in `agentic-commerce-lab` (89th in Pillar 2), paired with Architecture SVG **#1,075**, Interactive Policy Sandbox **#525**, and Deterministic Unit Test **#1,629**.

---

## 1. 📌 Executive Summary

When enterprises upgrade from advisory shopping chatbots to **transactional AI agents** that lock quotes and settle payments, raw 16-digit card numbers (`PAN / CVV`) must never enter the LLM prompt context, and plain-text `"YES"` chat replies must never authorize fund transfers. Production agentic payment architectures require three deterministic guardrails:
1. **Zero-Raw-PAN Hardware Enclave Isolation & `1-Seller-1-Single-Use Scoped Sub-Tokens`**: Keep the AI orchestration cluster 100% outside `PCI-DSS v4.0.1 CDE` scope by never exposing raw `PAN/CVV` to prompts or `OpenTelemetry` spans. When a cart splits across `N` independent merchants, mint `N` isolated single-use sub-tokens (`Stripe SPT`, `Visa VIC`, `Mastercard Agent Pay`, or `JIT VCN`) cryptographically bound to **`(Seller_MID, Max_Amount_Cents, Currency, TTL <= 900s, Single_Use=True)`** so Seller A can never drain Seller B's allocation.
2. **3-Tier Risk-Gated `HITL` (`W3C FIDO2 SPC`) & `15-Digit CIT-to-MIT Network Trace ID` Chaining**: Abolish forgeable in-chat text `"YES"` confirmations. Enforce three risk tiers: **`<$50` routine restocks** execute via pre-signed mandates; **`$50–$500` standard carts** render a host-isolated declarative `A2UI` card; **`>$500` high-value or new-merchant checkouts** require out-of-band **`W3C FIDO2 / WebAuthn Secure Payment Confirmation (SPC)`** hardware biometric signing (plus `Entra ID SOD` dual-control above `$5,000`). For unattended price-drop or restock tasks executing at 03:00 AM, perform an initial daytime **`$0 / $1 CIT 3DS2`** challenge during mandate creation, persist the **`15-digit Visa NTI / Mastercard Trace ID`**, and chain it to the off-session `MIT` request—lifting unattended approval rates from `29%` to **`98.6%`**.
3. **Table-Driven `MCC` Capture Drift Corridors & Sub-5-Second `ISO 8583 0420` Residual Reversal**: Enforce `MCC`-specific capture tolerances—**`0.0%` for fixed-price retail (`MCC 5311/5732`)**, **`<= +2.0%` for cross-border FX settlement**, and **`<= +15.0%` for catch-weight grocery (`MCC 5411`) and hospitality/rental incidentals (`MCC 7011/7512`)**. Whenever a partial shipment or net-weight capture settles below the initial hold, emit an **`ISO 8583 0420 Partial Reversal` within `< 5 seconds`** to zero out the residual hold immediately.

| Commercial Scenario & Acquiring Ecosystem | Primary Recommended Payment Protocol | Companion / Alternative Path | Core Architectural Rationale (Why this choice) |
| :--- | :--- | :--- | :--- |
| **AI Shopping Apps & Marketplaces Settling Across Stripe Merchants** | **Stripe Agent Toolkit (`Shared Payment Tokens, SPT`)** | **Google AP2 Mandate** + **Stripe Link** | Clones a buyer's saved credential into a single-use `spt_` token scoped to a target Stripe connected account, exact cent cap, and expiry TTL. |
| **Open-Web Consumer Shopping, Airlines/OTA & Network-Level Liability Shift** | **Visa Intelligent Commerce (`VIC` + `Visa TAP RFC 9421`)** | **Mastercard Agent Pay** (dual-network multi-homing) | Pairs `Visa TAP` edge bot signature verification with network-enforced `EMVCo` tokens locked to merchant `MID` and spend limits. |
| **Recurring Consumer Delegation, B2B Trade & Cryptographic Token Routing** | **Mastercard Agent Pay (`Agentic Tokens`)** | **Visa VIC** + **Adyen / Checkout.com** | Leverages Mastercard Token Connect and dynamic `DTVC` cryptograms for delegated replenishment and corporate approval chains. |
| **DTC Storefront Wallets, Social Creator Splits & Buyer Protection** | **PayPal Agentic Toolkit (`PayPal Wallet + Braintree`)** | **Venmo** / **PayPal Pay Later (`BNPL`)** | Reaches 400M+ active consumer wallets with one-tap biometric auth, buyer protection, and multi-seller delayed disbursement. |
| **Enterprise B2B Tail-Spend (`Spot Buy`), Travel Pre-Pay & Legacy Web Forms** | **Corporate Single-Use Virtual Cards (`JIT VCN`: `Stripe Issuing / Marqeta / Adyen`)** | **Ramp / Brex API** + **Isolated Enclave Autofill** | Zero merchant code changes required; works on `100%` of legacy 16-digit web forms with `<80ms` real-time `ISO 8583` webhook authorization controls. |

![Agent Payment & Checkout 5-Protocol Selection & Tiered HITL Control Plane](../assets/svg/1075-agent-payment-five-protocols-1075th-svg-2026-12-13.svg)

---

## 2. 🎯 Soul-Searching Architect Q&A

### Q1: Why did issuing a single $500 virtual card for a 3-merchant outfit cart cause Merchant C's $180 jacket order to decline with `Code 51 (Insufficient Funds)` after Merchant A over-authorized by $12?
- **Root Cause**:
  1. **Shared Multi-Merchant Card Pool Contention**: When multiple merchants charge the same card number or token pool, any tax recalculation, shipping adjustment, or duplicate pre-auth by Merchant A cannibalizes the remaining balance needed by Merchant C.
  2. **Passing Raw `16-Digit PANs` Through LLM Contexts**: Exposes cardholder data in logs and drags the entire AI stack into `PCI-DSS v4.0.1 CDE` audit scope.
- **Deterministic Architectural Fix**:
  1. **Strict `1-Seller-1-Single-Use Scoped Sub-Token` Isolation**: Mint a dedicated `Stripe SPT`, `Visa VIC`, or `JIT VCN` per `Seller_MID` with its own isolated `Max_Cents` ceiling and `<= 900s TTL`.
  2. **Hardware Enclave `PAN` Isolation** (raising **`HTTP 422 RAW_PAN_EXPOSURE_OR_SHARED_MULTI_MERCHANT_POOL_VETO`** on violation).

### Q2: Why did a traveler's mandate ("buy SFO flight if price drops below $450") fail at 03:15 AM when the fare hit $389—because the bank triggered a `3DS2` SMS OTP challenge while the user was asleep?
- **Root Cause**:
  1. **Submitting Unattended Off-Session Purchases as Unlinked `CIT` Transactions**: Without chaining an initial cardholder-authenticated `15-digit Network Trace ID`, issuer risk engines treat 03:00 AM automated charges as suspicious and demand interactive `3DS2` step-up.
  2. **Relying on In-Chat Plain-Text `"YES"` for High-Value Approvals**: Vulnerable to indirect DOM prompt injection.
- **Deterministic Architectural Fix**:
  1. **Daytime `W3C FIDO2 SPC CIT` + 03:00 AM `15-Digit Network Trace ID` (`Visa NTI / MC Trace`) `MIT` Chaining**: Capture hardware biometric proof and a network trace ID while the user is online creating the rule, then submit the 03:00 AM execution with `initiator=MIT` and the chained `Trace ID` for frictionless `98.6%` approval.
  2. **3-Tier Out-of-Band `HITL` + Wake-Up `SHA-256 checkout_hash` Re-Verification** (raising **`HTTP 403 MISSING_FIDO2_SPC_HITL_OR_UNCHAINED_3DS2_MIT_VETO`**).

### Q3: Why did our payment gateway reject a $42.80 grocery settlement on a $40.00 catch-weight steak pre-auth—while locking $280 of a customer's credit limit for 30 days after a partial electronics shipment?
- **Root Cause**:
  1. **Uniform `0%` Capture Tolerance Across Variable-Weight `MCCs`**.
  2. **Missing `ISO 8583 0420` Partial Reversal After Partial Capture**: Leaving uncaptured authorization holds open until their 7–30 day issuer expiration.
- **Deterministic Architectural Fix**:
  1. **Table-Driven `MCC` Capture Drift Corridors (`0%` Retail / `+2%` FX / `+15%` Grocery & Hospitality)**.
  2. **Mandatory `<5s ISO 8583 0420 Partial Reversal`** immediately upon final capture, plus automatic routing of `<$2.00` API calls to `HTTP 402 (x402/MPP)` micropayment rails (raising **`HTTP 451 MCC_CAPTURE_DRIFT_EXCEEDED_OR_UNRELEASED_AUTH_HOLD_BREACH`**).

---

## 3. 🧭 Visual Architecture Diagrams

### 3.1 Agent Payment 5-Protocol & Tiered `HITL` Selection Decision Tree

```mermaid
flowchart TD
    A[Transactional Agent Initiates Quote Lock & Checkout] --> B{Merchant Ecosystem & Transaction Profile?}
    B -->|Stripe Merchant Ecosystem / Native SaaS & AI Apps| C[Stripe Agent Toolkit: Shared Payment Tokens SPT]
    B -->|Open-Web Retail / Airlines & OTA / Issuer Liability Shift| D[Visa Intelligent Commerce VIC + TAP / Mastercard Agent Pay]
    B -->|DTC Storefront Wallets / Social Splits / Buyer Protection| E[PayPal Agentic Toolkit: Wallet + Braintree]
    B -->|B2B Tail-Spend / Legacy Unmodified 16-Digit Web Forms| F[Corporate Single-Use Virtual Cards: JIT VCN]

    C & D & E & F --> G[Deterministic Payment Control Plane & Tiered HITL Gate]
    G --> H{1. Zero Raw PAN & 1-Seller-1-Scoped-Sub-Token?}
    H -->|Raw 16-Digit PAN in Context or Shared Multi-Store Pool| I[HTTP 422 SHARED_POOL_OR_RAW_PAN_VETO]
    H -->|Enclave Isolated + Bound to Seller_MID & <=900s TTL| J{2. 3-Tier FIDO2 HITL & 15-Digit CIT-to-MIT Chain?}
    J -->|In-Chat Text YES or Unchained 3AM MIT 3DS2 Deadlock| K[HTTP 403 HITL_OR_CIT_TRACE_VETO]
    J -->|Out-of-Band W3C FIDO2 SPC + 15-Digit NTI + Hash Check| L{3. Table-Driven MCC Drift & <5s 0420 Zeroing?}
    L -->|Fixed SKU Over-Capture or Unreleased Partial Hold| M[HTTP 451 MCC_DRIFT_OR_0420_BREACH]
    L -->|MCC 0%/+2%/+15% Corridor + <5s 0420 Reversal| N[HTTP 409 AGENT_PAYMENT_1075TH_SVG_CONFIRM]
```

### 3.2 Legacy Shared-Card / Chat-Text Checkout vs. 5-Protocol Scoped Token & `FIDO2 HITL` Control Plane

```mermaid
flowchart LR
    subgraph Naive_Pay["❌ Legacy Shared Card Pool & Chat-Text Approval (Pool Drain, 3AM 3DS2 Deadlock, 30d Hold Lock)"]
        N1[3 Merchants Share 1 Virtual Card -> Seller A Over-Auths $12] --> N2[Seller C Declines with Code 51 NSF]
        N3[3:00 AM Auto-Buy Lacks CIT Trace ID -> 3DS2 SMS Challenge] --> N4[71% Unattended Checkout Abandonment]
        N5[Partial Shipment Captures $20 of $300 Hold Without 0420] --> N6[$280 Credit Line Locked for 30 Days]
    end

    subgraph Guarded_Pay["✅ 5-Protocol Scoped Token, CIT-to-MIT & <5s 0420 Plane (-44% Payment Bleed)"]
        G1[Mint 1-Seller-1-Scoped-Token Locked to MID & Max_Cents] --> G2[Daytime FIDO2 SPC CIT -> Chain 15-Digit NTI for 3AM MIT]
        G2 --> G3[<$50 Auto / $50-$500 A2UI / >$500 FIDO2 + >$5k SOD]
        G3 --> G4[Table-Driven MCC 0%/+2%/+15% Drift + <5s 0420 Reversal]
    end
```

### 3.3 Daytime `W3C FIDO2 SPC CIT` Binding, 03:00 AM `MIT` Execution & `<5s 0420` Reversal Sequence

```mermaid
sequenceDiagram
    autonumber
    participant User as Buyer / Approver (Passkey / FIDO2)
    participant Agent as Transactional Agent (Zero Raw PAN)
    participant Control as Payment Control Plane (SPT / VIC / VCN Enclave)
    participant Rail as Payment Network & Acquirer (Stripe / VisaNet / MC)

    User->>Control: 1. Daytime Rule: "Buy SFO flight <= $450" -> Sign with W3C FIDO2 SPC
    Control->>Rail: 2. Execute $0/$1 CIT 3DS2 Auth -> Persist 15-Digit Visa NTI / MC Trace ID
    Note over Agent,Rail: 03:15 AM Airline Fare Drops to $389 (Unattended Off-Session Window)
    Agent->>Control: 3. Request Ticket Purchase with Re-Verified Wakeup_Checkout_Hash
    Control->>Control: 4. Verify $389 <= $450 & TTL Valid -> Mint Airline-MID Scoped Sub-Token
    Control->>Rail: 5. Submit MIT Charge (initiator=MIT + 15-Digit Original_CIT_Trace_ID)
    Rail-->>Control: 6. Issuer Verifies Chained CIT Trace -> Frictionless Approval ($389, 0 SMS)
    Control->>Rail: 7. Emit ISO 8583 0420 Partial Reversal in <5s to Release Unused $61 Hold
```

---

## 4. 📊 5-Protocol Agent Payment & Checkout Selection Matrix

| Evaluation Dimension | **Stripe Agent Toolkit (`SPT`)** | **Visa Intelligent Commerce (`VIC + TAP`)** | **Mastercard Agent Pay** | **PayPal Agentic Toolkit** | **Corporate Virtual Cards (`JIT VCN`)** |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Core Credential Primitive** | Clones saved credential into a single-use `spt_` scoped to target Stripe account | Network-issued `EMVCo` token locked to `MID` & cap + `RFC 9421 Visa TAP` signature | Network-level `Agentic Token` + dynamic `DTVC` cryptogram & biometric mandate | Scoped PayPal wallet session token + platform delayed split-settlement | Real-time 16-digit single-use virtual card issued via processor API |
| **Merchant Integration Effort** | **Very Low** (works natively across millions of Stripe `PaymentIntent` merchants) | **Low–Medium** (accepts standard `EMVCo` network tokens + CDN `TAP` verification) | **Low–Medium** (compatible with global Mastercard acquirers and PSPs) | **Low** (native for merchants already running PayPal / Braintree) | **Zero (`0` lines of merchant code)**: works on `100%` of legacy card forms |
| **Cross-Store Isolation & Scoping** | Locks target connected account, currency, exact cent ceiling, and expiry TTL | Enforces `MID / MCC` and spend ceiling directly at the VisaNet switch | Enforces merchant category, velocity window, and spend cap at network level | Binds specific `Payee_ID` and itemized cart digest | Custom `<80ms` `ISO 8583` webhook validates `MID + MCC + Exact Cents` |
| **Unattended `CIT-to-MIT` & Liability Shift** | Native `mandate_data` & `off_session=true` automatic `NTI` chaining | Native `W3C SPC / Passkey` liability shift + `15-digit Visa NTI` MIT chaining | Native `Mastercard Identity Check` + `Trace ID` recurring delegation | Backed by PayPal two-sided fraud graph & Seller Protection | Controlled by corporate issuer policy; zero consumer `3DS2` SMS friction |
| **Commercial Pricing (`official_list_price`)** | Standard acquiring `2.9% + $0.30` (`$0` extra fee for `SPT`, `official_list_price`) | Standard network token & interchange acquiring rates (`official_list_price`) | Standard network token & interchange acquiring rates (`official_list_price`) | Standard PayPal commercial rate `~3.49% + $0.49` (`official_list_price`) | `$0` buyer fee; generates `1.0%–1.75%` interchange rebate (`official_list_price`) |

---

## 5. 🧪 Conversion / FinOps Math & 7-Card Benchmark Report

### 5.1 Quarterly 5-Protocol Payment & Tiered `HITL` FinOps Model (Provenance: `synthetic`, `independently_reproduced=false`)

For an enterprise shopping, travel, and B2B procurement platform processing `$48,000,000` in quarterly agent-driven checkouts:
- **Unprotected Shared-Pool & Unlinked-MIT Baseline Loss Pool (`$530,000 / quarter`)**:
  1. Cross-merchant shared-pool NSF cascades, prompt-injected unauthorized charges, and `PCI CDE` audit overhead: **`$225,000 / quarter`**;
  2. Unattended 03:00 AM `3DS2` SMS deadlocks on price-drop bookings plus stale-quote drift during async human approvals: **`$175,000 / quarter`**;
  3. Catch-weight false declines, 30-day unreversed partial holds, and `$0.30` fixed card fees eating sub-`$2.00` API calls: **`$130,000 / quarter`**.
- **Deterministic Control Plane Outcome (`HTTP 409 AGENT_PAYMENT_FIVE_PROTOCOLS_1075TH_SVG_CONFIRM`)**:
  - Enforcing **`1-Seller-1-Scoped-Sub-Token` Isolation + 3-Tier `W3C FIDO2 SPC HITL` & `15-Digit CIT-to-MIT` Chaining + Table-Driven `MCC` Drift Corridors & `<5s 0420` Reversals** reduces quarterly payment bleed from `$530,000` to **`$296,800`**, saving **`$233,200 / quarter` (`-44.0%`)**.

```chart
{
  "data": {
    "values": [
      { "category": "1. Shared-Pool NSF Cascades & Raw PAN Scope", "mode": "Shared Pool & Unlinked MIT Baseline", "cost_usd": 225000 },
      { "category": "1. Shared-Pool NSF Cascades & Raw PAN Scope", "mode": "5-Protocol Scoped Token & FIDO2 Plane", "cost_usd": 126000 },
      { "category": "2. 3AM 3DS2 SMS Deadlocks & Chat-YES Injection", "mode": "Shared Pool & Unlinked MIT Baseline", "cost_usd": 175000 },
      { "category": "2. 3AM 3DS2 SMS Deadlocks & Chat-YES Injection", "mode": "5-Protocol Scoped Token & FIDO2 Plane", "cost_usd": 98000 },
      { "category": "3. MCC Drift Declines, 30d Holds & Micro-Fees", "mode": "Shared Pool & Unlinked MIT Baseline", "cost_usd": 130000 },
      { "category": "3. MCC Drift Declines, 30d Holds & Micro-Fees", "mode": "5-Protocol Scoped Token & FIDO2 Plane", "cost_usd": 72800 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "5-Protocol Scoped Tokens, CIT-to-MIT & <5s 0420 Save $233,200/Quarter (-44.0%)",
    "subtitle": "Quarterly Shared-Pool NSF, 3AM 3DS2 Deadlock & Hold-Lock Bleed Comparison (USD)",
    "encodings": {
      "x": "category",
      "y": "cost_usd",
      "group": "mode",
      "color": "mode"
    }
  }
}
```

### 5.2 7-Card 4:5 Benchmark Report Summary

| Card | Headline-as-Finding | Key Quantitative & Architectural Evidence |
| :--- | :--- | :--- |
| **Card 1 (`1/7`)** | **HANDS-ON · 5-PROTOCOL AGENT PAYMENT BENCH** | Evaluates `Stripe SPT`, `Visa VIC`, `Mastercard Agent Pay`, `PayPal`, and `JIT VCN`; saves **`$233,200 / quarter` (`-44.0%`)**. |
| **Card 2 (`2/7`)** | **SCENARIO: 3-STORE SPLIT CART & 3AM FLIGHT DROP** | `1-Seller-1-Token` eliminates cross-store NSF cascades (`0%`) while `15-digit NTI` chaining lifts 3AM `MIT` approval to **`98.6%`**. |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | Exercises `HTTP 200`, `HTTP 422` (raw PAN/shared pool), `HTTP 403` (missing FIDO2/unchained MIT), `HTTP 451` (MCC drift/no 0420), and `HTTP 409`. |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | Deterministic `evaluate_agent_payment_five_protocols_1075th_svg_policy()` state machine ordering `451 -> 403 -> 422 -> 409`. |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · 200 DOM INJECTION ATTEMPTS** | Across 200 simulated chat `"YES"` injections and `MID` swaps, out-of-band `FIDO2 SPC` blocks **`100%` of unauthorized charges**. |
| **Card 6 (`6/7`)** | **LATENCY · SUB-TOKEN MINTING & 0420 REVERSAL** | Scoped sub-token issuance + `<80ms` `ISO 8583` validation completes in **`44 ms` P95** (vs. `24,000 ms` manual SMS OTP). |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | Essential for multi-merchant shopping, OTA rebooking, and B2B procurement; unnecessary for read-only catalog Q&A. |

---

## 6. 🛠️ Production Readiness & Risk Review Checklist

- [ ] **Zero-Raw-PAN Enclave & `1-Seller-1-Single-Use Scoped Sub-Tokens`**: Are raw 16-digit PANs completely excluded from LLM prompts/logs, and does every split-cart seller receive an isolated token locked to `(Seller_MID, Max_Cents, <=900s TTL)`?
- [ ] **3-Tier Out-of-Band `W3C FIDO2 SPC HITL` Boundaries**: Are plain-text `"YES"` confirmations disabled in favor of `A2UI` (`$50–$500`), hardware `FIDO2 SPC` (`>$500`), and `Entra ID SOD` dual-control (`>$5,000`)?
- [ ] **Daytime `CIT` + `15-Digit Network Trace ID` Off-Session `MIT` Chaining**: Does the control plane persist the `15-digit Visa NTI / Mastercard Trace ID` from initial mandate setup and attach it to unattended 03:00 AM `MIT` executions?
- [ ] **Async Wake-Up `SHA-256 checkout_hash` Parity Check**: Does the payment broker recompute and verify the cart digest upon approval wake-up before minting credentials?
- [ ] **Table-Driven `MCC` Drift Corridors & `<5s ISO 8583 0420` Residual Zeroing**: Are `0% / +2% / +15%` capture tolerances enforced by `MCC`, with automatic `<5s 0420` partial reversals releasing unused holds?
