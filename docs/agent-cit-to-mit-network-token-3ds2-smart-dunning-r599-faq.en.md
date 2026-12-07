# Autonomous Agent Subscription Renewal & Auto-Replenishment (`CIT-to-MIT`), `EMVCo Network Tokens`, `3DS2 MIT Exemption` Chaining & `Smart Dunning` Guide: `Stripe Billing + Adaptive Acceptance` vs. `Adyen RevenueAccelerate + Auto Rescue` vs. `Recurly / Chargebee + Butter` vs. `Visa VTS / Mastercard MDES Direct` Selection & Deterministic Control Plane Architecture

> **Language / 语言切换**: **[中文 (`agent-cit-to-mit-network-token-3ds2-smart-dunning-r599-faq.md`)](agent-cit-to-mit-network-token-3ds2-smart-dunning-r599-faq.md)** | **English (Current)**  
> **End-to-End Navigation**: **[📚 Full SA Decision Guide Catalog (718 Bilingual FAQs)](index.en.md)** · **[🚀 Interactive SA Workbench (492 Policy Sandboxes)](../live-demo.en.html)** · **[📊 7-Card Benchmark Deck](../benchmark-cards.en.html)**  
> **Milestone Badge**: **Round 599 Research · 718th Bilingual SA Decision Guide (84th Pillar-2 Guide) · 1,042nd Architecture SVG · 492nd Interactive Policy Sandbox · 1,596th Deterministic Unit Test**

![Agent CIT-to-MIT Auto-Replenishment, Network Tokens & Smart Dunning Control Plane](../assets/svg/1042-agent-cit-to-mit-network-token-3ds2-smart-dunning-r599-2026-12-08.svg)

---

## 📌 1. Executive Summary & Selection Verdict

Across CPG auto-replenishment (coffee pods, contact lenses, pet food reordered automatically when inventory runs low), overnight OTA fare-drop auto-booking, and SaaS subscription renewals, **over `70%` of agentic transactions execute off-session while the buyer is asleep or offline**. In card-network protocols, these off-session charges are **Merchant-Initiated Transactions (`MIT`)**, anchored to an initial on-session **Customer-Initiated Transaction (`CIT`)**. Treating an overnight `MIT` charge like a standard foreground checkout without a deterministic **`CIT-to-MIT` cryptographic trace chain, `EMVCo` network token vault, and hard/soft decline retry control plane** triggers three severe revenue and compliance failures:
1. **Unlinked `MIT` `3DS2` Soft-Decline Deadlock (`22%–35%` International Drop-Off)**: In `EU PSD2 SCA`, UK, India `RBI`, and Japan `3DS 2.2` jurisdictions, if a 03:00 AM background agent submits a charge without `initiator = MIT (UCOF / Recurring)` and without chaining the original **`15-digit Visa Network Transaction ID (`NTI`) / Mastercard Trace ID`** from the initial `3DS2`-authenticated `CIT`, the issuer treats the charge as an unauthenticated online purchase and returns `Soft Decline: 3DS2 Challenge Required`—failing immediately because no human or browser is present;
2. **Stale Static `16-Digit PAN` Churn & `Visa / Mastercard` Excessive Retry Fines (`$0.10–$0.15/try`)**: Nearly `30%` of physical credit cards are reissued annually due to expiration, loss, or bank rebranding. Storing static `PANs` instead of auto-updating **`EMVCo Network Tokens (VTS / MDES)`** sacrifices `3.8%` authorization approval; worse, when a naive cron job retries a **`Category 1 Hard Decline` (`04 Pick Up Card / 43 Stolen Card / R0 Stop Payment`)** or exceeds `15 retries / 30 days`, Visa and Mastercard levy direct **`$0.10–$0.15 per-attempt Excessive Retry Fines`** and penalize the merchant's MID reputation;
3. **Unscheduled `MIT` Ceiling Breaches & Missing Pre-Debit Notifications**: A user authorizes an auto-replenishment mandate capped at `$60`, but a price hike causes the agent to silently charge `$145` without triggering a decoupled mobile push re-authorization—resulting in automatic `Visa Code 10.4 / 13.5` chargeback losses.

| Commercial Scenario & Tier | Primary CIT-to-MIT & Dunning Stack | Alternative / Complement | Core Architectural Rationale (SA Verdict) |
|---|---|---|---|
| **Global SaaS & D2C Auto-Replenishment (Turnkey Network Tokens + ML Smart Retries)** | **`Stripe Billing` + `Adaptive Acceptance & Network Tokens`** | `Paddle Retain` | Automatically upgrades saved cards to `Visa VTS / Mastercard MDES` Network Tokens (**`+3.8%` auth rate lift** + `~10 bps` US interchange reduction), preserves `CIT -> MIT` `15-digit NTI` links, and runs ML `Smart Retries`. |
| **Global Enterprise Retail, OTA & Heavy `EU PSD2 SCA` Markets (`ISO 8583` Tuning)** | **`Adyen RevenueAccelerate` + `Auto Rescue`** | `Checkout.com Intelligent Acceptance` | Direct control over `ISO 8583` `MIT` sub-types (`UCOF / Recurring / Installment`) and `Scheme Trace IDs`, with `Real-Time Account Updater` swapping expired cards inside the same millisecond authorization loop. |
| **Multi-PSP Subscription Platforms Maximizing `Soft Decline` Recovery** | **`Recurly / Chargebee` + `Butter Payments / FlexPay`** | `Vindicia Retain` | Specialized ML recovery for `Code 51 (Insufficient Funds)`: schedules retries aligned to issuer `8-digit BIN` payday calendars and timezones, recovering **`25%–40%`** of failed renewals. |
| **Hyperscale Marketplaces Requiring Processor-Independent Token Portability** | **`Visa Token Service (VTS)` + `Mastercard MDES` Direct Vault** | `Basis Theory / Skyflow Token Vault` | Merchant holds its own card-scheme `Token Requestor ID (TRID)` and generates per-transaction `TAVV / DSRP` cryptograms across multiple acquirers with zero PSP lock-in. |

---

## 🎯 2. The Tough Questions (Business & Architect Q&A)

### Q1: Why do European, UK, and Japanese cards succeed on the initial on-session signup (`CIT`), yet fail at 03:00 AM on Month #2 auto-replenishment with `"3DS2 Authentication Required"`?
* **Commercial Pain Point & Broken `CIT-to-MIT` Lineage**:
  Under `EU PSD2 RTS Art. 14` and `EMV 3DS 2.2`, off-session merchant-initiated charges are exempt from interactive `3DS2` challenges **only if the merchant proves cryptographic continuity back to the original customer-authenticated `CIT`**. Dropping the original `15-digit Scheme Transaction ID (NTI)` or submitting the charge with default `CIT / E-Commerce` indicators forces the issuer to demand a live OTP challenge.
* **Deterministic Architectural Fix (`Cryptographic CIT-to-MIT Trace ID Chaining & Exemption State Machine` · `HTTP 422`)**:
  1. **Mandatory `3DS2 / FIDO2` on Initial `CIT` + Immutable `15-Digit NTI` Persistence**: During initial mandate setup, enforce strong authentication (`3DS2 / W3C WebAuthn SPC`) and store the card network's returned **`15-digit Network Transaction ID (NTI)`** alongside the `AP2 Mandate Hash`;
  2. **Deterministic `MIT` Triplet Injection on All Off-Session Charges**: Every background agent charge must inject:
     $$\text{MIT\_Payload} = \langle \text{initiator}=\texttt{"MIT\_UCOF\_OR\_RECURRING"},\; \text{prior\_cit\_trace\_id}=\text{NTI}_{15},\; \text{network\_token\_cryptogram}=\text{TAVV} \rangle$$
     Any off-session charge missing `prior_cit_trace_id` or mislabeled as `CIT` is blocked locally via `HTTP 422 UNLINKED_MIT_MISSING_CIT_TRACE_ID_3DS2_DEADLOCK_VETO` before hitting the card network.

### Q2: Why does retrying a declined subscription card every 6 hours for a week trigger thousands of dollars in `Visa / Mastercard` network fines and tank our overall authorization rate?
* **Commercial Pain Point & Hard-Decline Retry Storms**:
  Card network response codes split into two strict operational classes:
  - **Category 1 Permanent Hard Declines (`04 Pick Up Card`, `14 Invalid Card`, `41 Lost`, `43 Stolen`, `R0/R1 Stop Payment`)**: Retrying a Category 1 decline even once is a card-network rule violation; and exceeding `15 retries / 30 days` on any card triggers **`$0.10–$0.15 per-attempt Excessive Retry Fines`**;
  - **Category 2/3 Temporary Soft Declines (`51 Insufficient Funds`, `61 Withdrawal Limit`, `91 Issuer Down`)**: Retrying 4 times on the same Tuesday afternoon when the buyer's checking account is empty until Friday payday wastes retry quota.
* **Deterministic Architectural Fix (`EMVCo Network Token Auto-Updater + Hard/Soft Decline Classifier & Payday-Aware Dunning` · `HTTP 403`)**:
  1. **Replace Static Vaulted `PANs` with Auto-Updating `EMVCo Network Tokens (VTS / MDES)`**: Card networks automatically bind reissued/replaced physical cards to the existing `Network Token` in real time—eliminating `54 Expired Card` churn while lifting approval rates by **`+3.8%`**;
  2. **Deterministic Hard-Decline Zero-Retry Circuit Breaker & Payday-Aligned Soft Retry (`<= 4 Attempts`)**:
     - On `Category 1 Hard Decline` or `R0/R1 Revocation`: **Execute `0 retries`** (immediately halt the dunning loop and notify the user);
     - On `51 Insufficient Funds`: Schedule at most **`4 retries`** aligned to the card `BIN`'s local payday calendar (e.g., Friday 09:00 local time and 1st/15th of the month), blocking blind retry storms via `HTTP 403 STALE_PAN_OR_HARD_DECLINE_RETRY_PENALTY_STORM_VETO`.

### Q3: What if a buyer's auto-replenishment mandate is capped at `$60`, but a bundle price increase pushes the cart to `$75`—or an issuer returns `202 Soft Decline (Step-Up Required)` on a valid `MIT`?
* **Commercial Pain Point & Silent Over-Cap Charging**:
  Charging `$75` against a `$60` `UCOF` mandate without fresh cardholder consent violates Visa/Mastercard mandate rules and `PSD2 Art. 75`, guaranteeing an automatic dispute loss.
* **Deterministic Architectural Fix (`MIT Ceiling Guard + Decoupled 3DS2 / A2UI Push Re-Authentication` · `HTTP 451`)**:
  1. **Pre-Charge `MIT_Amount_Cents <= CIT_Mandate_Ceiling_Cents` Gate**: Verify that every background order total sits within the signed `CIT` cap (and send a mandatory `7-day` pre-debit notification for annual renewals);
  2. **Asynchronous `24-Hour` Inventory Hold + Decoupled Mobile Push Step-Up**: If the cart exceeds `CIT_Mandate_Ceiling_Cents` or the issuer requests step-up authentication, raise `HTTP 451 MIT_AMOUNT_EXCEEDS_CIT_CEILING_OR_MISSING_PRE_DEBIT_NOTICE_BREACH`, place a `24-hour` inventory hold, and dispatch a **Decoupled `3DS2` / Host `A2UI` Push Notification** to the buyer's phone so they can approve the new `$75` amount with a 1-tap biometric check when they wake up.

---

## 🧭 3. Visual Architecture & Deterministic Flows

### 3.1 Autonomous `CIT-to-MIT`, Network Token & Smart Dunning Selection Tree

```mermaid
flowchart TD
    A["🔄 Enterprise Selecting Agentic CIT-to-MIT & Smart Dunning Stack"] --> B{"Subscription / Replenishment Scale &<br/>Primary Recovery Bottleneck?"}
    B -- "Global SaaS & D2C Auto-Replenishment<br/>Needs Turnkey VTS/MDES Network Tokens & Smart Retries" --> C["✅ Option 1: Stripe Billing + Adaptive Acceptance<br/>Auto Network Tokens (+3.8% Auth) + CIT-to-MIT NTI Chaining"]
    B -- "Global Enterprise Retail / OTA / Heavy EU PSD2<br/>Needs Raw ISO 8583 MIT Flags & Instant Card Rescue" --> D["✅ Option 2: Adyen RevenueAccelerate + Auto Rescue<br/>15-Digit Scheme Trace ID Tuning + Same-Second Card Updater"]
    B -- "Multi-PSP Subscription Business<br/>Needs Higher Recovery on Code 51 Insufficient Funds" --> E["✅ Option 3: Recurly / Chargebee + Butter Payments<br/>BIN-Level Payday Retry Scheduling Across Multiple Gateways"]
    B -- "Hyperscale Marketplace / Multi-Acquirer Platform<br/>Needs Processor-Independent Token Ownership" --> F["✅ Option 4: Visa VTS / Mastercard MDES Direct Vault<br/>Merchant-Owned TRID + Dynamic Per-MIT TAVV Cryptograms"]

    style C fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style D fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style E fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style F fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 `CIT-to-MIT` `15-Digit NTI` Chaining, `EMVCo` Token & Smart Dunning Architecture

```mermaid
flowchart LR
    subgraph CIT ["1. Initial On-Session Setup (CIT)"]
        C1["3DS2 / FIDO2 Passkey Auth<br/>Signs CIT_Max_Cents Ceiling"]
        C2["Provisions EMVCo Network Token<br/>Stores 15-Digit Scheme NTI"]
    end

    subgraph Control ["2. Deterministic Off-Session MIT & Dunning Plane"]
        M1["MIT Ceiling Gate (HTTP 451)<br/>MIT_Cents <= CIT_Max_Cents"]
        M2["CIT-to-MIT Chain Injector (HTTP 422)<br/>initiator=MIT + 15-Digit NTI + TAVV"]
        M3["Decline Classifier & Breaker (HTTP 403)<br/>Hard Decline = 0 Try / Soft <= 4 Payday"]
    end

    subgraph Rescue ["3. Exemption Approval & Decoupled Rescue"]
        R1["Frictionless Off-Session Approval (HTTP 409)<br/>+3.8% Auth Lift & -10 bps Interchange"]
        R2["24h Hold + Decoupled Mobile Push<br/>Wakes Buyer for Over-Cap Re-Sign"]
    end

    C1 --> C2 --> M1 --> M2 --> M3
    M2 --> R1
    M1 -- "Over-Cap / Step-Up" --> R2

    style Control fill:#0f172a,stroke:#38bdf8,color:#f8fafc
```

### 3.3 03:00 AM Auto-Replenishment `MIT`, Hard/Soft Decline Routing & Decoupled Push Sequence

```mermaid
sequenceDiagram
    autonumber
    participant User as Subscriber / Auto-Replenish Buyer
    participant Agent as Off-Session MIT & Dunning Control Plane
    participant Vault as EMVCo Network Token Vault (VTS / MDES)
    participant Issuer as Issuing Bank ACS & Auth Engine

    Note over User,Issuer: Day 1 (On-Session CIT): Buyer Signs "Auto-Replenish Up to $60/Order" via Passkey
    User->>Issuer: 1. Complete Initial 3DS2/SPC Auth; Receive 15-Digit Scheme Trace ID NTI_992018475610293
    Issuer-->>Vault: 2. Issue Evergreen EMVCo Network Token (Auto-Updates on Card Reissuance)
    Note over User,Issuer: Day 30 03:00 AM (Buyer Asleep): Inventory Threshold Triggers Background MIT Order
    Agent->>Agent: 3. Verify MIT_Amount ($48.00) <= CIT_Max_Cents ($60.00; Over-Cap Routes to Push HTTP 451)
    Agent->>Vault: 4. Generate Single-Use TAVV Cryptogram & Attach NTI_992018475610293 (HTTP 422)
    Agent->>Issuer: 5. Dispatch ISO 8583 Auth (initiator=MIT_UCOF, prior_nti=NTI_992018475610293)
    alt Issuer Verifies 15-Digit NTI Lineage & Funds Available
        Issuer-->>Agent: 6a. Grant MIT Exemption & Return 00 Approved (HTTP 409)
    else Issuer Returns Decline Code -> Deterministic Decline Classifier (HTTP 403)
        Issuer-->>Agent: 6b. Return ISO 8583 Decline Code
        Agent->>Agent: 7b. Hard Decline (04/43/R0) -> 0 Retries & Alert User; Soft Decline (51) -> Queue Friday 09:00 Payday Retry (<=4)
    end
```

---

## 📊 4. 4-Platform `CIT-to-MIT` Network Token & Smart Dunning Matrix

| Evaluation Dimension | `Stripe Billing + Adaptive Acceptance` | `Adyen RevenueAccelerate + Auto Rescue` | `Recurly / Chargebee + Butter` | `Visa VTS / Mastercard MDES` Direct Vault |
|---|---|---|---|---|
| **Primary Enterprise Fit** | Global SaaS, AI Subscriptions & D2C Replenishment | Enterprise Omnichannel, OTA & EU `PSD2` | Multi-PSP Subscription Recovery | Hyperscale Marketplaces & Payment Platforms |
| **`EMVCo` Network Tokens & Updater** | **Automatic VTS/MDES token upgrade & updater** | **Native Network Tokens + same-ms card rescue** | Uses PSP tokens + external `Account Updater` | **Merchant-owned `TRID` & portable tokens** |
| **`CIT-to-MIT` `15-Digit NTI` Chaining** | Automatic `setup_future_usage` `NTI` binding | Granular `recurringProcessingModel` + `NTI` control | Syncs initial `Network Transaction ID` across PSPs | Full custom ledger control over `NTI` trees |
| **Hard/Soft Decline Classifier & Dunning** | ML `Smart Retries` (auto-blocks hard declines) | `Auto Rescue` dynamic soft-decline recovery | **`Butter` `BIN`-level payday retry specialist** | Requires custom `ISO 8583` retry state machine |
| **Official Pricing (`official_list_price`)** | **`~0.7%` Stripe Billing** (tokens included) | `Interchange++` (~**`€0.11 + scheme fee`**) | Performance fee (~**`5%–10%` of recovered ARR**) | Direct scheme `TRID` certification & token fee |

---

## 🧪 5. Approval Lift/Anti-Penalty Modeling & 7-Card Benchmark Report (4:5 Portrait Standard)

> **Provenance & Honesty Disclosure**:
> - Processor fees and card-network retry penalties reflect publicly documented schedules (`official_list_price`);
> - Control-plane interception and quarterly savings metrics are produced by the deterministic evaluator `evaluate_agent_cit_to_mit_dunning_round599_policy` in `lab/webiq_commerce_demo.py` (modeling a `$470,000` quarterly exposure pool across unlinked `MIT` `3DS2` soft-decline drop-offs, expired static `PAN` churn + excessive hard-decline retry fines, and over-ceiling silent `MIT` chargebacks), explicitly labeled `provenance = "synthetic"` and `independently_reproduced = False`.

```chart
{
  "data": {
    "values": [
      { "scenario": "1. Static Vaulted PANs + Unlinked MIT + Blind Daily Retries", "category": "Quarterly 3DS2 Drop-Off, Expired-Card Churn & Retry Fines ($K)", "value": 470.0 },
      { "scenario": "2. Basic Cron Retry Only (No EMVCo Token or 15-Digit NTI Chain)", "category": "Quarterly 3DS2 Drop-Off, Expired-Card Churn & Retry Fines ($K)", "value": 362.0 },
      { "scenario": "3. 15-Digit NTI Chain + EMVCo Token + Payday Dunning (HTTP 409)", "category": "Quarterly 3DS2 Drop-Off, Expired-Card Churn & Retry Fines ($K)", "value": 267.9 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "15-Digit CIT-to-MIT Chain + EMVCo Network Tokens Save $202.1K/Quarter (-43%)",
    "subtitle": "Quarterly MIT 3DS2 Drop-Off, Expired-Card Churn & Retry Penalty Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 Visual Report Mapping (`EvaluateAgentCitToMitDunningRound599`)

| Card # | Headline-as-Finding | Core Quantitative / Architectural Takeaway |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · AGENT CIT-TO-MIT & DUNNING`)** | **15-Digit CIT Trace Chaining + EMVCo Network Tokens + Smart Dunning Cut Quarterly Churn by 43% (`$202,100` Saved)** | On a `$470,000` quarterly loss pool, deterministic `HTTP 422 / 403 / 451` gates reduce net execution cost to `$267,900` (`mandate_token = "agent_mit_round599_optim_409"`). |
| **Card 2 (`2 / 7` · `SCENARIO: 03:00 AM REPLENISH & HARD DECLINE`)** | **Chains `15-Digit NTI` for Frictionless 03:00 AM Approval and Enforces `0 Retries` on `Stolen Card` Hard Declines** | Action pill: `Confirm` (`HTTP 409`); routes over-cap `$145 > $60` orders to 24-hour decoupled push re-authentication. |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 Deterministic States Verified: Baseline `200`, Unlinked MIT `422`, Stale PAN/Retry Storm `403`, Over-Cap MIT `451`, Optimized `409`** | Verified by `test_agent_cit_to_mit_dunning_round599_selection` in `tests/test_webiq_commerce_demo.py`. |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **Contract `AgentCitToMitDunningRound599PolicyInput` & Evaluator `evaluate_agent_cit_to_mit_dunning_round599_policy`** | Strict deterministic precedence (`451 -> 403 -> 422 -> 409 -> 200`) with zero external network calls. |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **Zero-Floor Clamping on Negative Exposure & Regulatory Precedence (`451 > 403 > 422`) Under Concurrent Faults** | Any silent `MIT` charge exceeding the signed `CIT` ceiling deterministically triggers `HTTP 451` even when `NTI` chaining is present. |
| **Card 6 (`6 / 7` · `LATENCY`)** | **Sub-Millisecond (`< 0.14ms`) In-Memory `ISO 8583` Decline Classification & `CIT` Ceiling Verification** | Halts illegal hard-decline retries locally before dispatching acquirer API requests. |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: Auto-replenishment, SaaS renewals & fare-drop holds; `⛔ Not for`: One-off guest checkouts** | Explicitly labeled `provenance: "synthetic"` and `independently_reproduced: False`. |

---

## 🛠️ 6. Production Risk & Architecture Review Checklist

- [ ] **[`CIT-to-MIT` `15-Digit Scheme Trace ID` Chaining (`HTTP 422`)]** Do all off-session auto-replenishment and renewal requests explicitly set `initiator = MIT` and attach the original `15-digit Visa NTI / Mastercard Trace ID` from the customer-authenticated `CIT`?
- [ ] **[`EMVCo` Network Tokens & Hard-Decline Zero-Retry Breaker (`HTTP 403`)]** Are vaulted cards stored as auto-updating `VTS / MDES Network Tokens`, with `0 retries` on `Category 1 Hard Declines` (`04 / 14 / 41 / 43 / R0 / R1`) and `<= 4` payday-aligned retries on `Code 51` soft declines?
- [ ] **[`MIT` Ceiling Guard & Decoupled Push Fallback (`HTTP 451`)]** Does the control plane verify `MIT_Amount_Cents <= Signed_CIT_Ceiling_Cents` before charging, automatically falling back to a `24-hour` inventory hold + mobile `Decoupled 3DS2 / A2UI` push when exceeded?
- [ ] **[`7-Day` Pre-Debit Notification on Annual / Variable Renewals]** Does the billing scheduler send a statutory `7-day` pre-debit notification containing the exact charge amount and 1-click pause/cancel link (complying with California `ARL`, German, and India `RBI` e-mandate rules)?
- [ ] **[`8-Digit BIN` Timezone & Payday Retry Alignment]** Are soft-decline retries scheduled according to the card's `8-digit BIN` issuer timezone and local payday calendar rather than fixed UTC intervals?
