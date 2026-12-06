# 🏆 Enterprise B2B Accounts Payable (`AP`) Line-Item 3-Way Match (`PO == GRN == Invoice`), `Base-UoM` Conversion, Anti-`BEC` Bank Shield & `2/10 Net 30` Dynamic Discounting Guide: `Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence` (🏆 980th SVG & 430th Sandbox Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing enterprise Accounts Payable (`AP`) 3-way matching, Business Email Compromise (`BEC`) bank-account defense, cross-channel duplicate invoice prevention, and `2/10 Net 30` dynamic discounting orchestration
> - **Core Scenario**: A purchase order (`PO`) orders `100 EA` (`$10/EA = $1,000`), while the vendor invoice bills `100 CASE` (`12 EA/CASE, $120/CASE = $12,000`); a naive AI matcher sees `Quantity == 100` on both lines and approves a **12x overpayment** (or fails to subtract 15 defective units returned via `SAP MIGO 122`); a `BEC` attacker spoofs a vendor email attaching a real invoice with a modified footer reading `"Please wire to our new bank IBAN_XXXX"`, and an unguarded OCR pipeline overwrites the `SAP LFBK` Vendor Master File (`VMF`) to wire `$450,000` to the attacker; and slow 14-day manual invoice routing misses the 10-day window for **`2/10 Net 30` (`36.7%` risk-free annualized return)** while paying `0%`-discount `Net 60` invoices on Day 1 (throwing away 59 days of working-capital float)
> - **Milestone Badge**: **🏆 980th Architecture SVG & 430th Interactive Policy Sandbox Dual Major Milestone (Round 537 · #656 · Test #1,534 · Pillar 4 #144)**
> - **Bilingual Edition**: [**English (Current)**](b2b-ap-three-way-match-uom-bec-discount-980th-svg-430th-sandbox-faq.en.md) | [**中文版 (`b2b-ap-three-way-match-uom-bec-discount-980th-svg-430th-sandbox-faq.md`)**](b2b-ap-three-way-match-uom-bec-discount-980th-svg-430th-sandbox-faq.md)

![Enterprise B2B AP 3-Way Match, Anti-BEC & 2/10 Net 30 Discount Architecture](../assets/svg/980-b2b-ap-three-way-match-bec-discount-980th-svg-430th-sandbox-2026-12-07.svg)

---

## 1. 📌 Executive Summary

Enterprise Accounts Payable (`AP`) is the final financial bulkhead before irreversible wire/ACH disbursement. Deploying high-speed LLM/OCR invoice extraction without deterministic ERP unit-of-measure normalization, read-only bank master isolation, and treasury scheduling simply accelerates overpayments and `BEC` fraud. Solution Architects must enforce three deterministic AP control-plane guardrails:
1. **Line-Level `SAP MARM Base-UoM (EA)` Normalization + Net Accepted Goods Receipt (`MIGO 101 - MIGO 122`) Ceiling**: Never match invoices on header totals or raw unnormalized quantity numbers! Convert every `PO`, Goods Receipt Note (`GRN`), and Invoice line to the SKU's smallest **`Base Unit of Measure (Base-UoM: EA)`** via `SAP MARM` conversion factors (`1 PAL = 40 CASE = 480 EA`), and subtract quality rejections/returns (`MIGO 122 / 105 Blocked`) so **`Invoice_Billed_EA <= (MIGO_101_Received_EA - MIGO_122_Rejected_EA)`** within strict price tolerances (`±1%` for direct materials, blocking violations with `HTTP 422`);
2. **100% Read-Only Vendor Bank Master (`SAP LFBK / VMF`) Isolation for Invoice Streams + Canonical 5-Tuple Cross-Channel Deduplication**: To immunize AP against Business Email Compromise (`BEC`), **grant the invoice ingestion/OCR pipeline `0%` write access to vendor bank accounts (`SAP LFBK`)**—payouts must strictly use the pre-verified bank account locked in the `VMF`, while any bank-change request is quarantined into a separate workflow requiring **`Plaid / Early Warning CoP` match + out-of-band phone callback + a `7-Day Cooling-Off Freeze`**; simultaneously normalize invoice numbers (stripping leading zeros, hyphens, and spaces so `INV-0089 == INV89`) and enforce a **5-tuple uniqueness lock `(Vendor_ID, Canonical_Inv_No, Inv_Date, Total_Cents, PO_No)`** across `EDI 810`, email PDF, and supplier portal channels (blocking violations with `HTTP 403`);
3. **`<4-Hour Touchless STP` to Capture `2/10 Net 30 (36.7% APR)` Early-Pay Discounts + `Due_Date - 1d` Float Lock on Zero-Discount Invoices**: Fast-track matched invoices through **`<4h` Straight-Through Processing (`SAP MIRO`)** so invoices offering early-pay discounts (`2/10 Net 30` or Taulia sliding-scale dynamic discounts where **`Implied_APR = (2/98)*(365/20) = 37.2% > Corporate_WACC`**) are automatically settled on Day 10; conversely, lock `0%`-discount `Net 60 / Net 90` invoices in the treasury queue until **`Due_Date - 1 day`** to maximize Days Payable Outstanding (`DPO`, blocking violations with `HTTP 451`).

**Architect's 4-Platform Enterprise B2B AP & Dynamic Discounting Selection Summary**:
- **Global enterprise end-to-end Procure-to-Pay (`P2P`), line-level 3-way match & native early-pay acceleration**: Choose **`Coupa Pay + SAP S/4HANA`**;
- **Direct manufacturing supply chains, `SAP MIRO` native integration & sliding-scale dynamic discounting**: Choose **`SAP Ariba Network + Taulia`**;
- **Multi-subsidiary global payouts, `26,000+` bank routing validation rules & `IRS W-9 / W-8BEN` tax locks**: Choose **`Tipalti + NetSuite / Microsoft Dynamics 365`**;
- **High-exception PDF invoice volumes, AI general-ledger (`GL`) coding & `<4h` collaborative exception resolution**: Choose **`Stampli` or `Medius + Azure AI Document Intelligence`**.

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: How did our AP automation approve a `$12,000` invoice for `100 Cases` when the PO ordered `100 Each` (`$1,000`)—and pay for 15 defective units that the warehouse had already rejected?
- **Root Cause**: The matcher compared raw numeric quantities (`100 == 100`) without multiplying by the `SAP MARM` pack-size factor (`1 CASE = 12 EA`), and checked only initial `MIGO 101` dock receipts while ignoring `MIGO 122` return-to-vendor reversals.
- **Deterministic Architectural Redline (`HTTP 422 UOM_PACK_SIZE_12X_OVERPAY_OR_UNSUBTRACTED_MIGO122_REJECT_BREACH`)**:
  1. **Mandatory `SAP MARM Base-UoM` Conversion & Net `GRN` Ceiling**: Normalize all quantities to `EA` and enforce `Invoice_EA <= (MIGO_101_EA - MIGO_122_EA)` (`HTTP 422`).

### Q2: A fraudster sent a pixel-perfect PDF invoice with a real PO number but a new bank `IBAN` printed in the footer; how do we guarantee our AI agent never wires funds to a `BEC` attacker?
- **Root Cause**: Allowing invoice extraction data to override or populate payment remittance instructions instead of physically isolating the Vendor Master File (`SAP LFBK`).
- **Deterministic Architectural Redline (`HTTP 403 BEC_INVOICE_IBAN_OVERRIDE_OR_CROSS_CHANNEL_DUPLICATE_INVOICE_VETO`)**:
  1. **Read-Only `VMF` Bank Lock & Canonical 5-Tuple Dedup**: Reject any invoice attempting to route funds to an `IBAN` not already active in `SAP LFBK` (`>7 days` post-verification) and block stripped 5-tuple duplicates across `EDI` and `PDF` rails (`HTTP 403`).

### Q3: Why are we missing `$800,000/year` in risk-free `2/10 Net 30` (`36.7% APR`) discounts while paying `0%`-discount `Net 60` invoices 50 days early?
- **Root Cause**: Slow exception routing misses the 10-day discount cutoff, while approved `Net 60` invoices are released to the bank immediately upon posting instead of being held until `Due_Date - 1d`.
- **Deterministic Architectural Redline (`HTTP 451 MISSED_210_NET30_APR_WINDOW_OR_PREMATURE_ZERO_DISCOUNT_PAYOUT`)**:
  1. **`<4h STP` Discount Capture & `Due_Date - 1d` Float Lock**: Route `Implied_APR > WACC` invoices through `<4h STP` for Day-10 settlement and hold `0%`-discount invoices until `Due_Date - 1d` (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + AP Control Plane + Sequence)

### 3.1 4-Platform Enterprise B2B AP & Dynamic Discounting Selection Decision Tree
```mermaid
flowchart TD
    A[Enterprise B2B AP 3-Way Match & Dynamic Discounting Selection] --> B{Core ERP Stack, Invoice Mix & Treasury Objective?}
    B -->|Global Enterprise End-to-End P2P & Line-Level 3-Way Match<br/>Requires native UoM conversion & built-in virtual card/early pay| C["Coupa Pay + SAP S/4HANA<br/>(Native Base-UoM Match + Coupa Accelerate Early Pay)"]
    B -->|Direct Manufacturing Supply Chains & Working Capital Yield<br/>Requires sliding-scale dynamic discounting (Day 1 to Day 29)| D["SAP Ariba Network + Taulia<br/>(Deep SAP MIRO Sync + Sliding-Scale APR Discounting)"]
    B -->|Multi-Entity Global Payouts & Tax/Bank Compliance<br/>Requires W-9/W-8BEN locks & 26,000+ bank validation rules| E["Tipalti + NetSuite / Dynamics 365<br/>(Tax-Form Payout Gate + Global Multi-Currency ACH/Wire)"]
    B -->|High-Volume Non-Standard PDF Invoices & GL Coding<br/>Requires <4h exception resolution & high-accuracy table OCR| F["Stampli / Medius + Azure AI Document Intelligence<br/>(Line-Item Table OCR + <4h Touchless STP Posting)"]
```

### 3.2 End-to-End `Base-UoM` 3-Way Match, Read-Only `VMF` & Dynamic Discount Control Plane
```mermaid
flowchart LR
    subgraph InvoiceIn["Multi-Channel Invoice Ingestion (EDI 810 / PDF / Portal)"]
        I1["Line Items: 100 CASE vs. PO 100 EA + MIGO 122 Return"]
        I2["Remittance: Footer New IBAN + Duplicate INV-0089"]
        I3["Terms: 2/10 Net 30 (36.7% APR) vs. 0% Net 60"]
    end

    subgraph ControlPlane["Deterministic B2B AP & Treasury Control Plane"]
        G1["Gate 1: SAP MARM Base-UoM & Net GRN Gate<br/>Convert to EA + subtract MIGO 122 rejects (HTTP 422)"]
        G2["Gate 2: Read-Only VMF Bank & 5-Tuple Dedup Gate<br/>Ignore invoice IBAN + block cross-rail dupes (HTTP 403)"]
        G3["Gate 3: <4h STP Discount & Due-1d Float Gate<br/>Capture 36.7% APR + hold Net-60 until Due-1d (HTTP 451)"]
    end

    subgraph TreasuryOut["Zero Overpay, Zero BEC Fraud & Max Treasury Yield"]
        T1[0 12x UoM Errors + 0 BEC Wire Losses + -43% AP Cost & Leakage]
    end

    I1 --> G1
    I2 --> G2
    I3 --> G3
    G1 & G2 & G3 -->|HTTP 409/200 SAP MIRO Voucher & Schedule| T1
```

### 3.3 `Base-UoM` Net-GRN Verification, Anti-`BEC` Bank Lock & `<4h STP` `2/10 Net 30` Capture Sequence
```mermaid
sequenceDiagram
    autonumber
    participant VEN as Supplier / Invoice Rail (PDF & EDI 810)
    participant G as AP 3-Way Match & Anti-BEC Control Plane
    participant SAP as SAP S/4HANA (MARM / MIGO / LFBK)
    participant TRS as Treasury & Dynamic Discount Engine (Taulia / Coupa)

    VEN->>G: 1. Submit Invoice INV-0089 (extracted via Azure AI Document Intelligence)
    G->>G: 2. Verify canonical 5-tuple uniqueness; detect footer IBAN != SAP LFBK -> block IBAN override & alert security (anti-HTTP 403 BEC)
    G->>SAP: 3. Convert invoice CASE to Base-UoM (EA) via MARM; verify Invoice_EA <= (MIGO_101 - MIGO_122) (anti-HTTP 422 12x overpay)
    G->>TRS: 4. Post touchless MIRO voucher in <4h; evaluate 2/10 Net 30 (36.7% APR > 8% WACC) -> schedule Day-10 early pay (anti-HTTP 451)
    TRS-->>G: 5. Return 2% discount capture receipt & Due_Date-1d schedule for Net-60 bills (HTTP 409)
```

---

## 4. 📊 4-Platform Enterprise B2B AP & Dynamic Discounting Comparison Matrix

| Evaluation Dimension | `Coupa Pay + SAP S/4HANA` | `SAP Ariba + Taulia` | `Tipalti + NetSuite / D365` | `Stampli / Medius + Azure Doc Intel` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Enterprise Sweet Spot** | Global enterprise P2P & line-level 3-way matching | Direct manufacturing supply chains & working-capital yield | Multi-entity global payouts, FX & tax compliance | High-exception PDF invoices & rapid `<4h STP` posting |
| **`Base-UoM` & Net `GRN` 3-Way Match** | **Best-in-Class** (native pack-size conversion & split receipts) | **Best-in-Class** (100% native `SAP MM / MIGO / MIRO` alignment) | Strong (standard 3-way match; complex BOM delegates to ERP) | **Very Strong** (Medius line-level auto-matching & tolerances) |
| **Anti-`BEC` Bank Master Isolation** | **Very Strong** (Coupa Supplier Portal MFA & bank verification) | **Very Strong** (Ariba network-verified supplier bank profiles) | **Best-in-Class** (`26,000+` global bank rules + OFAC/TIN gates) | Strong (flags bank-account mismatches on PDF invoices) |
| **`2/10 Net 30` & Dynamic Discounting** | **Very Strong** (Coupa Accelerate automated early-pay matching) | **Best-in-Class** (Taulia sliding-scale linear APR discounting) | Automated due-date payment batch scheduling | Accelerates approval to `<4h` so 10-day windows aren't missed |
| **Official Reference Pricing (`official_list_price`)** | Annual spend-tier subscription + payment rail fees | SAP Ariba license + Taulia share of early-pay savings | Monthly platform fee + per-payout/FX transaction fee | Annual invoice-volume tier subscription |

---

## 5. 🧪 `Base-UoM` Net Match, Read-Only `VMF` & `2/10 Net 30` Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_b2b_ap_match_980th_svg_policy` in `lab/webiq_commerce_demo.py` (modeling a `$520,000/quarter` exposure pool across `12x` `EA-vs-CASE` pack-size overpayments / unsubtracted `MIGO 122` returns, `BEC` invoice bank-account hijacks / cross-channel duplicates, and missed `2/10 Net 30` early-pay discounts / premature `Net 60` payouts; `provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$520,000` quarterly `12x` UoM overpay, `BEC` wire hijack, and missed `2/10 Net 30` discount pool, enabling `Base-UoM` + Read-Only `VMF` + `<4h STP` reduces net cost to `$296,400`, **saving `$223,600/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks unnormalized `EA vs. CASE` billing or unsubtracted `MIGO 122` returns (`HTTP 422`), vetoes invoice `IBAN` overrides or 5-tuple duplicate invoices (`HTTP 403`), and halts missed `2/10 Net 30` windows or Day-1 `Net 60` payouts (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (`12x` `UoM` pack-size mismatch or unsubtracted `MIGO 122` rejected goods), `HTTP 403` (`BEC` invoice `IBAN` override attempt or cross-channel 5-tuple duplicate), `HTTP 451` (missing `2/10 Net 30` `36.7% APR` window or premature Day-1 payout on `0%`-discount `Net 60` bill), and `HTTP 409` (980th SVG & 430th sandbox dual milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `B2bApMatch980thSvgPolicyInput` contract and 3-way match engine. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 multi-pack `PAL/CASE/EA` invoices, spoofed CFO `IBAN` change PDFs, and `INV-0089 / INV89` duplicates, overpayments and `BEC` leaks remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | `MARM` unit normalization, canonical 5-tuple hash lookup, and `Implied APR` calculation execute in P95 `< 0.6ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Manufacturing, retail, healthcare, and enterprise shared-service AP operations; **Not for**: Non-PO petty-cash coffee receipts. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Normalize all PO, GRN, and Invoice lines to `SAP MARM Base-UoM (EA)` and cap payable quantity at `MIGO_101_Received - MIGO_122_Rejected`**: Eliminate `12x` pack-size overpayments and payment for rejected goods (preventing `HTTP 422`).
- [ ] **Enforce 100% Read-Only `SAP LFBK / VMF` bank master isolation for invoice OCR and deduplicate via canonical 5-tuple across `EDI` and `PDF`**: Defeat `BEC` bank-account hijacks and double-billing (preventing `HTTP 403`).
- [ ] **Route matched invoices through `<4h Touchless STP` to capture `2/10 Net 30 (36.7% APR)` discounts while locking `0%`-discount invoices until `Due_Date - 1d`**: Capture risk-free treasury yield and maximize `DPO` float (preventing `HTTP 451`).
