# 🏆 Round 595 Major Milestone: Agent Account-to-Account (`A2A / Pay-by-Bank`: US `FedNow / RTP / Plaid Signal`, EU `SEPA Instant / Open Banking PIS`, India `UPI AutoPay`, Brazil `Pix Automático`) vs. Card Rails (`2.9% MDR`) Selection, `ACH R01/R10` Return Defense & `ISO 20022` Auto-Reconciliation Guide

> **Language / 语言切换**: **[中文 (`agent-a2a-pay-by-bank-fednow-sepa-pix-open-banking-round595-faq.md`)](agent-a2a-pay-by-bank-fednow-sepa-pix-open-banking-round595-faq.md)** | **English (Current)**  
> **End-to-End Navigation**: **[📚 Full SA Decision Guide Catalog (714 Bilingual FAQs)](index.en.md)** · **[🚀 Interactive SA Workbench (488 Policy Sandboxes)](../live-demo.en.html)** · **[📊 7-Card Benchmark Deck](../benchmark-cards.en.html)**  
> **Milestone Badge**: **🏆 Round 595 Major Milestone · 714th Bilingual SA Decision Guide (83rd Pillar-2 Guide) · 1,038th Architecture SVG · 488th Interactive Policy Sandbox · 1,592nd Deterministic Unit Test**

![Agent A2A Pay-by-Bank vs. Card Rails Control Plane](../assets/svg/1038-agent-a2a-pay-by-bank-fednow-sepa-pix-open-banking-round595-2026-12-08.svg)

---

## 📌 1. Executive Summary & Selection Verdict

In high-ticket retail e-commerce (luxury goods, furniture, automotive deposits, OTA packages) and enterprise B2B SaaS/wholesale invoicing, uncapped credit-card network interchange fees (**`2.4%–3.5% + $0.30`**) silently erode net operating margins—processing a single `$25,000` SaaS renewal or jewelry order on a corporate card burns **`$725.30`** in Merchant Discount Rate (`MDR`) fees. Modern **Account-to-Account (`A2A / Pay-by-Bank`) rails**—spanning North American `FedNow / TCH RTP / Capped ACH`, European `SEPA Instant / UK Faster Payments VRP`, Brazilian `Pix Automático`, and Indian `UPI AutoPay`—cap transaction fees at **`$0.25–$5.00` flat** (up to **`99%` cheaper**). However, exposing bank-rail checkout to AI agents without a deterministic **settlement finality, real-time balance verification, and `FAPI OAuth2` mandate control plane** triggers three fatal financial failure modes:
1. **Instant Shipment on Unsettled `T+3 ACH` (`Nacha R01 Insufficient-Funds Fraud`)**: Unlike credit cards or instant push rails, standard US `Nacha ACH Debit` is a delayed pull rail—returning `200 Pending` at checkout while taking **`2–4 business days`** to bounce with **`R01 (Insufficient Funds)`**. If an OMS ships a `$4,500` laptop immediately upon `ACH Initiated` without real-time balance verification or `Guaranteed ACH`, fraudsters drain high-value inventory using `$0`-balance checking accounts;
2. **Unsteered High-Ticket (`>=$1,500`) `290 bps` Card Interchange Bleed**: Defaulting `$10,000` B2B replenishment orders or luxury carts to corporate credit cards without offering a dynamic interchange-split incentive (e.g., `1%` instant cash discount for using `$5`-capped `A2A`) surrenders hundreds of basis points of pure margin per order;
3. **Screen-Scraping Bank Credentials (`PSD2 / CFPB Sec. 1033` Violation), `60-Day R10` Unauthorized Clawbacks & Orphaned `B2B` Wires**: Prompting users for plaintext bank usernames/passwords in chat or omitting signed `Nacha WEB / VRP` mandates allows consumers to file a no-questions-asked **`R10 (Unauthorized Debit)` clawback for up to 60 days**; meanwhile, accepting B2B bank transfers without per-invoice virtual accounts (`vIBANs`) and structured `ISO 20022 RmtInf` IDs leaves millions in unapplied cash sitting in suspense accounts.

| Commercial Scenario & Region | Primary A2A / Pay-by-Bank Stack | Alternative / Complement | Core Architectural Rationale (SA Verdict) |
|---|---|---|---|
| **North America (US / Canada) High-Ticket Retail & B2B Invoicing (`$500–$100,000+`)** | **`Stripe Financial Connections` + `Plaid Signal / Transfer`** | `Trustly / Aeropay (Guaranteed ACH)` | Official `Stripe ACH` fee is **`0.8%` capped at `$5.00` max** (`official_list_price`); `Plaid Signal` evaluates real-time available bank balance and 60+ `R01/R10` return risk features in `<200ms`, with optional `Guaranteed ACH` (100% non-recourse liability shift) or `FedNow / RTP Request-for-Pay`. |
| **UK & European Union (`PSD2 / PSR`) Instant E-Commerce & Variable Recurring (`VRP`)** | **`Adyen Open Banking` + `TrueLayer / Tink (Visa)`** | `Volt.io / Token.io` | Native `FAPI 2.0 OAuth2 App-to-App` redirect to the buyer's mobile banking biometric screen, settling funds **irrevocably in `<10 seconds` over `SEPA Instant / UK Faster Payments`** (`0%` chargeback exposure at `~€0.15–€0.50` flat). |
| **Global Recurring B2B SaaS Subscriptions (`ACH / Bacs / SEPA Direct Debit / BECS`)** | **`GoCardless` (`+ Nordigen Open Banking`)** | `Stripe SEPA / ACH Direct Debit` | Combines instant first-payment open-banking verification (`Instant Bank Pay`) with low-cost recurring bank debit (`1%` capped at `£4 / $5`) and ML-driven `Success+` payday retry scheduling (`-70%` NSF failures). |
| **Enterprise Treasury Real-Time Push & Emerging Super-Rails (`FedNow / RTP / Pix / UPI`)** | **`J.P. Morgan Kinexys / Citi Request-for-Pay` + Native `Pix / UPI`** | `dLocal / EBANX (LatAm/APAC)` | Dispatches **`ISO 20022 pain.013` Request-for-Payment (`RfP`)** messages settled `T+0` with central-bank finality (`FedNow`, `Pix Automático`, `UPI AutoPay`) and structured invoice remittance payloads. |

---

## 🎯 2. The Tough Questions (Business & Architect Q&A)

### Q1: Credit cards verify and lock funds in 1 second, whereas standard US `ACH` takes 2–4 business days to fail with `R01 (Insufficient Funds)`. How can an AI checkout agent safely approve instant fulfillment on a bank payment?
* **Commercial Pain Point & `ACH R01` Timing Arbitrage**:
  Treating a raw `Nacha ACH Debit` initiation like a credit card authorization is a classic architectural blunder: bad actors link a checking account with `$2` in it, order `$4,000` of electronics, and intercept the package before the `R01` return arrives at `T+3`.
* **Deterministic Architectural Fix (`Irrevocable Push RfP Priority + Plaid Signal 1.25x Real-Time Balance Buffer & Guaranteed ACH` · `HTTP 422`)**:
  1. **Priority 1: Route to Irrevocable Real-Time Push Rails (`FedNow RfP / TCH RTP / SEPA Instant / Pix`)**: Whenever the buyer's institution supports real-time push rails, issue an `ISO 20022 pain.013 Request-for-Pay`. Once the buyer approves via mobile banking biometrics, **good funds settle irrevocably in `<5 seconds`** with zero `R01` bounce risk and zero chargeback rights;
  2. **Priority 2 (Fallback to Pull `ACH Debit`): Enforce `Available_Balance >= 1.25 × Order_Total` + `Guaranteed ACH` Shift**: Before initiating a pull `ACH` for immediate fulfillment, synchronously query live account balances and return-risk telemetry via `Plaid Signal / Stripe Financial Connections`:
     $$\text{Allow\_Instant\_Fulfillment} \iff \left(\text{Rail} \in \{\text{FedNow, RTP, SEPA\_Inst, Pix}\}\right) \lor \left(\text{Available\_Bal} \ge 1.25 \times \text{Order\_Total} \land \text{Signal\_Return\_Risk} < 0.5\% \land \text{Guaranteed\_ACH\_Insured}\right)$$
     Any high-value physical/liquid order on unsettled `ACH` that fails the `1.25x` balance buffer without non-recourse `Guaranteed ACH` coverage is held until `T+3` settlement (`HTTP 422 UNSETTLED_ACH_INSTANT_SHIP_R01_NSF_BOUNCE_VETO`).

### Q2: Buyers love credit cards because they earn `1.5%–2%` airline miles or points. Even if `$5`-capped `A2A` saves us `$285` on a `$10,000` order, how do we convince the buyer to pick `Pay-by-Bank` at checkout?
* **Commercial Pain Point & Misaligned Checkout Incentives**:
  On a `$10,000` purchase, a `2.9% + $0.30` credit card costs the merchant **`$290.30`**, whereas `Stripe ACH / FedNow` costs **`$5.00` flat** (a `$285.30` fee spread). If the merchant keeps 100% of that savings, the buyer will rationally swipe their credit card to earn `$150` in credit-card points.
* **Deterministic Architectural Fix (`Dynamic Interchange-Split Incentive Steering Engine` · `HTTP 403`)**:
  1. **Win-Win Interchange-Split Instant Rebate (`1.0% Instant Cash Discount` on Orders `>=$1,500`)**: Whenever `Order_Total >= $1,500`, the checkout control plane computes the fee delta ($\Delta\text{Fee} = \text{Order\_Total} \times 2.9\% - \$5.00$) and renders a declarative `A2UI` incentive badge:
     - **"⚡ Pay by Instant Bank Transfer & Save `1.0%` Instantly (`-$100.00` off this `$10,000` order)"**;
     - **Unit Economics Math**: On a `$10,000` order, granting a `$100.00` (`1.0%`) buyer discount plus the `$5.00` bank rail fee reduces total merchant payment cost from `$290.30` down to **`$105.00`**—saving the merchant **`$185.30` (`-63.8%`) net** while giving the buyer an immediate cash discount that beats credit-card points (`HTTP 403` flags unsteered high-ticket card checkouts).

### Q3: How do we eliminate `Nacha R10` (60-day consumer unauthorized debit clawbacks), comply with `PSD2 / CFPB Section 1033` bans on credential screen-scraping, and achieve 100% zero-touch ERP invoice matching?
* **Commercial Pain Point & `R10` Repudiation + Unapplied Cash**:
  Legacy screen-scraping wrappers that ask users for bank passwords in chat violate open-banking regulations and leave merchants defenseless against 60-day `R10` unauthorized debit claims; meanwhile, B2B buyers paying via wire/ACH frequently omit invoice numbers in free-text memo fields.
* **Deterministic Architectural Fix (`FAPI OAuth2 App-to-App Biometric Mandate + Dynamic vIBAN & ISO 20022 RmtInf` · `HTTP 451`)**:
  1. **Zero Credential Scraping + `FAPI 2.0 OAuth2 App-to-App` Biometric Mandate Signing**: Physically prohibit plaintext bank credentials in agent contexts. Redirect via `OAuth2 PKCE + mTLS` to the bank's native mobile app for biometric approval, binding the signed **`Nacha WEB / UK VRP / UPI AutoPay` Mandate Hash** (containing account token, amount cap, frequency, device fingerprint, and timestamp);
  2. **Per-Invoice Dynamic Virtual Accounts (`vIBANs`) + `ISO 20022 RmtInf` Structured Remittance**: Provision a unique virtual routing/account number (`vIBAN`) per customer or invoice and populate `<RmtInf><Strd><CdtrRefInf>` with `Invoice_UUID` inside `ISO 20022 pain.013` payloads—enabling **`<1s` `100%` automated ERP GL reconciliation** (`HTTP 451` blocks screen-scraping or unsigned mandates).

---

## 🧭 3. Visual Architecture & Deterministic Flows

### 3.1 Global `A2A / Pay-by-Bank` vs. Card Rails Selection Decision Tree

```mermaid
flowchart TD
    A["🏦 Selecting Checkout & Invoice Settlement Rails<br/>(A2A Pay-by-Bank vs. Credit Card Networks)"] --> B{"Order Ticket Size (AOV),<br/>Geography & Recurrence?"}
    B -- "Low-Ticket Impulse Retail (< $150)<br/>Frictionless Apple Pay / Card Priority" --> C["💳 Keep Card Rails: Stripe SPT / Visa VIC<br/>Interchange fee is small in absolute dollars"]
    B -- "North America High-Ticket & B2B (>= $1,500)<br/>Compress 2.9% Card MDR to $5.00 Flat Cap" --> D["✅ Option 1: Stripe Financial Connections + Plaid Signal<br/>1% Instant Discount Steer + 1.25x Balance Lock + Guaranteed ACH"]
    B -- "UK & European Union Omnichannel Retail<br/>Needs <10s Irrevocable Settlement & Zero Chargebacks" --> E["✅ Option 2: Adyen Open Banking + TrueLayer / Tink<br/>FAPI App-to-App Biometric Redirect + SEPA Instant"]
    B -- "Global Recurring B2B SaaS Subscriptions<br/>Eliminate Expired-Card Involuntary Churn" --> F["✅ Option 3: GoCardless (ACH / SEPA / Bacs + VRP)<br/>Evergreen Bank Mandate + Success+ Payday ML Retry"]
    B -- "Enterprise Treasury & LatAm / India Super-Rails<br/>Central-Bank T+0 Credit Push Finality" --> G["✅ Option 4: J.P. Morgan FedNow/RTP RfP + Pix / UPI<br/>ISO 20022 pain.013 Request-for-Pay + Dynamic vIBAN"]

    style C fill:#1e293b,stroke:#94a3b8,color:#f8fafc
    style D fill:#064e3b,stroke:#10b981,color:#ecfdf5
    style E fill:#0c4a6e,stroke:#38bdf8,color:#e0f2fe
    style F fill:#78350f,stroke:#f59e0b,color:#fef3c7
    style G fill:#3b0764,stroke:#a855f7,color:#f3e8ff
```

### 3.2 High-Ticket Incentive Steering, Real-Time Balance Gate & `ISO 20022` Architecture

```mermaid
flowchart LR
    subgraph Steer ["1. Host A2UI Interchange-Split Layer"]
        S1["High-Ticket Detector (>= $1,500)<br/>Offers 1% Instant A2A Rebate (HTTP 403)"]
        S2["FAPI OAuth2 App-to-App Redirect<br/>Zero Passwords + Bank Biometrics (HTTP 451)"]
    end

    subgraph Control ["2. Deterministic Balance & Finality Control Plane"]
        C1["Primary Rail: Instant Credit Push<br/>FedNow RfP / RTP / SEPA Inst / Pix"]
        C2["Pull ACH Anti-NSF Gate (HTTP 422)<br/>Plaid Signal Bal >=1.25x + Guarantee"]
        C3["ISO 20022 & Dynamic vIBAN Binder<br/>Injects Structured RmtInf Invoice_UUID"]
    end

    subgraph Ledger ["3. Central-Bank Finality & ERP Auto-Cash"]
        L1["T+0 Irrevocable Good Funds<br/>0% R01 Bounce & 0% Card Chargeback"]
        L2["ERP AR Subledger (SAP / NetSuite)<br/><1s 100% Zero-Touch Reconciliation"]
    end

    S1 --> S2 --> C1
    S2 --> C2
    C1 --> C3
    C2 --> C3
    C3 --> L1 --> L2

    style Control fill:#0f172a,stroke:#10b981,color:#f8fafc
```

### 3.3 High-Ticket `1%` A2A Steer, `Plaid Signal` Balance Check & `FedNow / Guaranteed ACH` Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as Buyer / Corporate Buyer Agent
    participant Gate as A2A Payment & Risk Control Plane
    participant Bank as Open Banking Rail (Plaid / TrueLayer / FedNow)
    participant ERP as Merchant OMS & ERP AR Ledger

    Buyer->>Gate: 1. Initiate Checkout on $10,000 High-Ticket Order or B2B Invoice
    Gate->>Gate: 2. Detect Ticket >= $1,500: Compare $290.30 Card MDR vs. $5.00 Capped A2A (HTTP 403)
    Gate->>Buyer: 3. Render A2UI Offer: "Save 1% Instantly (-$100.00) with Instant Bank Pay ($9,900 Net)"
    Buyer->>Bank: 4. Approve via OAuth2 FAPI App-to-App Mobile Banking Biometrics (HTTP 451)
    alt Buyer Bank Supports FedNow / RTP / SEPA Instant / Pix Push Rail
        Bank-->>Gate: 5a. Return ISO 20022 pacs.002 Irrevocable Settlement Receipt (<5s Good Funds)
        Gate->>ERP: 6a. Auto-Reconcile via Dynamic vIBAN + RmtInf UUID & Release Shipment (HTTP 409)
    else Fallback to Pull Nacha ACH Debit Rail
        Bank-->>Gate: 5b. Return Live Plaid Signal Available_Balance & R01/R10 Risk Score (HTTP 422)
        Gate->>Gate: 6b. Verify Available_Balance >= $12,375 (1.25x) & Attach Guaranteed ACH ID
        Gate->>ERP: 7b. Release Immediate Fulfillment & Save $185.30 Net Processing Cost (HTTP 409)
    end
```

---

## 📊 4. Global `A2A / Pay-by-Bank` vs. Credit Card Selection Matrix

| Evaluation Dimension | `Stripe Financial Connections + Plaid Signal` | `Adyen Open Banking` (`+ TrueLayer / Tink`) | `GoCardless` (`+ Instant Bank Pay`) | `J.P. Morgan / Citi RfP` (`+ Pix / UPI`) | Corporate / Consumer Cards (`Visa / MC`) |
|---|---|---|---|---|---|
| **Primary Region & Use Case** | North America High-Ticket & B2B | UK & EU Omnichannel Retail & `VRP` | Global Recurring B2B SaaS Billing | Enterprise Treasury & Brazil `Pix`/India `UPI` | `<$150` Impulse Consumer Checkout |
| **Settlement Finality Speed** | `RTP/FedNow` `<5s`; Pull `ACH` `T+1–T+3` (with live balance lock) | **`SEPA Inst / UK FP` `<10s` irrevocable** | Instant first debit; scheduled recurring pull | **`FedNow / Pix / UPI` `<5s` central-bank finality** | `1s` Auth hold; `T+2` settlement |
| **`R01` Bounce & `R10` Clawback Defense** | **`Plaid Signal` `1.25x` balance lock + `Guaranteed ACH`** | Bank-app biometric push (**`0%` chargebacks**) | `Success+` ML payday retry (`-70%` NSF) | Credit-push architecture (**non-revocable**) | `120-day` chargeback window + `$15` fee |
| **Automated ERP Reconciliation** | Per-customer virtual routing/account numbers | Structured payer `IBAN` + reference ID | Native subscription invoice ID matching | **Native `ISO 20022 pain.013 / camt.054`** | Batched net settlement requires recon |
| **Official Pricing (`official_list_price`)** | **`0.8%` (capped at `$5.00` max!)** | ~**`€0.15–€0.50` flat** or `0.3%` capped | **`1% + £0.20` (capped at `£4 / $5`)** | ~**`$0.045–$0.25 per push`** | **`2.40%–3.50% + $0.30` (uncapped!)** |

---

## 🧪 5. Fee Arbitrage/Anti-NSF Modeling & 7-Card Benchmark Report (4:5 Portrait Standard)

> **Provenance & Honesty Disclosure**:
> - Rail fee percentages and dollar caps reflect publicly documented processor pricing (`official_list_price`);
> - Control-plane interception and quarterly savings metrics are produced by the deterministic evaluator `evaluate_agent_a2a_pay_by_bank_round595_policy` in `lab/webiq_commerce_demo.py` (modeling a `$480,000` quarterly exposure pool across unsettled `ACH` instant-shipment `R01 NSF` fraud, unsteered high-ticket `2.9%` credit card `MDR` bleed, and credential screen-scraping / `R10` unauthorized debit clawbacks), explicitly labeled `provenance = "synthetic"` and `independently_reproduced = False`.

```chart
{
  "data": {
    "values": [
      { "scenario": "1. Unsteered 2.9% Cards on High-AOV + Blind Unsettled ACH Ship", "category": "Quarterly Card MDR Bleed, R01 Bounce & R10 Clawback ($K)", "value": 480.0 },
      { "scenario": "2. Passive ACH Option Only (No 1% Steer or Live Balance Lock)", "category": "Quarterly Card MDR Bleed, R01 Bounce & R10 Clawback ($K)", "value": 374.0 },
      { "scenario": "3. 1% Steer to $5-Capped A2A + Live Balance Lock + ISO 20022 (HTTP 409)", "category": "Quarterly Card MDR Bleed, R01 Bounce & R10 Clawback ($K)", "value": 268.8 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "value": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "$5-Capped A2A Steering + Real-Time Balance Lock Saves $211.2K/Quarter (-44%)",
    "subtitle": "Quarterly 2.9% Card MDR Bleed, R01 NSF Bounce & R10 Clawback Loss ($K USD, synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "value",
      "color": "category"
    }
  }
}
```

### 7-Card 4:5 Visual Report Mapping (`EvaluateAgentA2aPayByBankRound595`)

| Card # | Headline-as-Finding | Core Quantitative / Architectural Takeaway |
|---|---|---|
| **Card 1 (`1 / 7` · `HANDS-ON · AGENT A2A PAY-BY-BANK`)** | **High-Ticket 1% Rebate Steering to $5-Capped A2A + Real-Time Balance Locks Cut Quarterly Bleed by 44% (`$211,200` Saved)** | On a `$480,000` quarterly exposure pool, deterministic `HTTP 422 / 403 / 451` gates reduce net execution cost to `$268,800` (`mandate_token = "agent_a2a_round595_optim_409"`). |
| **Card 2 (`2 / 7` · `SCENARIO: $10K ORDER & ACH R01 SHIELD`)** | **Cuts `$10,000` Order Processing Fee from `$290.30` to `$5.00` and Blocks `$0`-Balance `R01` Instant-Ship Fraud** | Action pill: `Confirm` (`HTTP 409`); prioritizes `FedNow / SEPA Inst` push finality or enforces `Available_Balance >= 1.25x`. |
| **Card 3 (`3 / 7` · `WHAT I TESTED`)** | **5 Deterministic States Verified: Baseline `200`, Unsettled ACH Bounce `422`, Unsteered 2.9% Card Bleed `403`, Scraping/R10 `451`, Optimized `409`** | Verified by `test_agent_a2a_pay_by_bank_round595_selection` in `tests/test_webiq_commerce_demo.py`. |
| **Card 4 (`4 / 7` · `UNDER THE HOOD`)** | **Contract `AgentA2aPayByBankRound595PolicyInput` & Evaluator `evaluate_agent_a2a_pay_by_bank_round595_policy`** | Strict deterministic precedence (`451 -> 403 -> 422 -> 409 -> 200`) with zero external network calls. |
| **Card 5 (`5 / 7` · `ROBUSTNESS CHECK`)** | **Zero-Floor Clamping on Negative Exposure & Regulatory Precedence (`451 > 403 > 422`) Under Concurrent Faults** | Any plaintext bank-password scraping or missing `Nacha WEB` mandate deterministically triggers `HTTP 451` even when optimization is enabled. |
| **Card 6 (`6 / 7` · `LATENCY`)** | **Sub-Millisecond (`< 0.15ms`) In-Memory Interchange-Split Rebate & Balance-Buffer Gate** | Computes optimal buyer incentive and rail routing locally before rendering checkout options. |
| **Card 7 (`7 / 7` · `MY TAKE`)** | **`✅ Good fit`: `>=$1,500` retail, B2B wholesale & SaaS renewals; `⛔ Not for`: `<$20` impulse micro-checkout** | Explicitly labeled `provenance: "synthetic"` and `independently_reproduced: False`. |

---

## 🛠️ 6. Production Risk & Architecture Review Checklist

- [ ] **[Instant Push Priority & `1.25x` Balance Gate (`HTTP 422`)]** Does the payment router prioritize irrevocable push rails (`FedNow RfP / RTP / SEPA Instant / Pix`) and, when falling back to pull `ACH Debit`, require `Plaid Signal Available_Balance >= 1.25 * Order_Total` or non-recourse `Guaranteed ACH` before releasing shipment?
- [ ] **[High-Ticket (`>=$1,500`) Interchange-Split Steering (`HTTP 403`)]** For orders or invoices `>=$1,500`, does the `A2UI` checkout surface automatically offer a `0.8%–1.0%` instant cash discount to steer buyers from uncapped `2.9%` credit cards to `$5.00`-capped `A2A` rails?
- [ ] **[Zero Screen-Scraping & `FAPI OAuth2 + Nacha WEB` Mandate (`HTTP 451`)]** Are plaintext bank credential prompts banned in favor of `OAuth2 App-to-App` biometric bank redirects that persist signed `Nacha WEB / VRP / UPI AutoPay` mandate hashes against 60-day `R10` clawbacks?
- [ ] **[Per-Invoice Dynamic `vIBAN` & `ISO 20022 RmtInf` Matching]** Do B2B bank transfers use customer/invoice-scoped virtual account numbers (`vIBANs`) and structured `ISO 20022 pain.013` `<RmtInf>` invoice UUIDs for `<1s` zero-touch ERP reconciliation?
- [ ] **[Payday-Aware Smart Retry Cap]** On recurring `ACH / SEPA` direct debits, does the retry engine cap retries at `<=2` using open-banking cashflow signals so customers are not hit with repeated `$35` bank `NSF` fees?
