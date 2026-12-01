# 🏆 Enterprise B2B Accounts Payable (`AP`) Line-Item 3-Way Match (`PO == GRN == Invoice`), `Base-UoM` Conversion, Anti-`BEC` Bank Shield & `2/10 Net 30` Dynamic Discounting Agent Selection Playbook: `Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence` (`-43%` Loss FAQ · 🏆 Round 460 Major Milestone!)

> **Executive Summary (Benchmarked against `ib-vs-ethernet-roce-selection-faq.md` · 🏆 Round 460 Major Milestone · 579th Bilingual SA Guide · 903rd SVG · 353rd Sandbox · 1,457th Unit Test)**: Built for **Cloud & AI Solution Architects** designing autonomous Accounts Payable (`AP`), line-item 3-Way Matching (`PO == GRN == Invoice`), Business Email Compromise (`Anti-BEC`) defense, and treasury dynamic discounting (`2/10 Net 30`) agents across manufacturing, retail, and enterprise finance shared-service centers. Connecting multimodal OCR/LLM invoice extraction directly to ERP payment release without deterministic unit-of-measure, bank-master, and treasury-yield guardrails exposes three catastrophic financial failures: (1) **The `Carton vs. Each` `12x` Overpayment & Pre-`GRN` Billing Trap**: A PO orders `100 Cartons (12 EA/Carton = 1,200 EA)` at `$24.00/Carton ($2,400 total)`; the vendor's PDF invoice bills `1,200` units at the `$24.00` carton price (`$28,800`—a **`12x` (`+$26,400`) overpayment**!) and a naive AI approves it because both `"1,200"` and `"$24.00"` appear in the PO/GRN records, or pays for `1,000` units when the warehouse dock (`SAP MIGO 101`) only accepted `650` undamaged units; (2) **`BEC` Invoice Footer `IBAN / ACH` Hijacking & Cross-Channel Duplicate Invoices**: A hacker compromises a supplier's email (`BEC`), alters the PDF invoice footer (`"Please wire payment to our new bank IBAN..."`), and tricks an unconstrained AP agent into mutating the Vendor Master File (`VMF`) and wiring `$185,000` to an offshore account—or a supplier submits `INV-00982` via EDI and emails `982` as a PDF to get paid twice; and (3) **Forfeited `2/10 Net 30` (`36.7% APR`) Early-Pay Discounts & Premature `0%`-Yield Payouts**: Slow exception queues take 16 days to clear clean invoices, missing the Day-10 `2/10 Net 30` window (`36.7%` annualized risk-free return!), while paying `0%`-discount `Net-60` invoices on Day 3! This guide compares the four leading enterprise `AP` and dynamic-discounting stacks and implements deterministic guards for **`SAP MARM Base-UoM (EA)` Normalization + `MIGO 101` Net-Accepted Quantity Caps (`HTTP 422`)**, **Read-Only `VMF` Bank Master Isolation + Alphanumeric-Stripped 5-Tuple Deduplication (`HTTP 403`)**, and **`<4h` Straight-Through Processing (`STP`) for `APR >= 8.5%` Early-Pay Capture + `Due_Date - 1d` Scheduling (`HTTP 451/409`, `-43%` AP overpayment, fraud & treasury loss)**.

![Enterprise B2B AP 3-Way Match, Anti-BEC Bank Shield & 2/10 Net 30 Agent](../assets/svg/903-b2b-ap-three-way-match-dynamic-discount-r460-2026-12-02.svg)

---

## 1. 📌 Executive Summary & 4-Platform Architectural Selection Verdict

1. **Top-Line Enterprise B2B `AP` 3-Way Match & Dynamic Discounting Platform Selection Verdict**:
   - **Enterprises Standardized on `Coupa` or `SAP S/4HANA` Seeking End-to-End `Requisition -> PO -> GRN -> Invoice -> Virtual Card / ACH` Unification (`85%+ STP`)**: Select **`Coupa Pay + SAP S/4HANA`**.
   - **Billion-Dollar Manufacturing & Retail Supply Chains Deploying Surplus Corporate Cash into Sliding-Scale Dynamic Discounting (`12%–36% APR` Risk-Free Yield)**: Select **`SAP Ariba + SAP Taulia (or C2FO)`**.
   - **High-Growth Multi-Entity Tech, E-Commerce & Global Businesses Automating Cross-Border Payouts in 190+ Countries With Built-In `IRS W-9 / W-8BEN` Tax Compliance**: Select **`Tipalti + Oracle NetSuite`**.
   - **Finance Teams Handling Complex Non-Standard Multi-Page PDF Invoices, Freight Allocations & Cross-Department Exception Workflows Above Legacy ERPs**: Select **`Stampli / Medius + Azure AI Document Intelligence`**.
2. **Three Non-Negotiable Fiduciary `AP` & Treasury Control Gates**:
   - **Gate 1 — `SAP MARM Base-UoM (EA)` Normalization & `MIGO 101` Net-Accepted Quantity Ceiling (`HTTP 422`)**: Never compare invoice quantities and unit prices without normalizing units of measure! Query the ERP Material Master conversion table (`SAP MARM`: `1 CS = 12 EA`, `1 PAL = 480 EA`) to convert `PO`, `GRN`, and `Invoice` lines into **Base Unit of Measure (`Base_Qty_EA` and `Price_Cents_Per_EA`)**, cap payable quantity at **`MIGO_101_Accepted_EA - MIGO_122_Returned_EA - Previously_Invoiced_EA`** (excluding `103` blocked inspection stock), and enforce a `±2.0% / <= $50` price tolerance via `HTTP 422 UOM_CARTON_EACH_12X_MISMATCH_OR_UNRECEIVED_GRN_QTY_BREACH`.
   - **Gate 2 — Read-Only `VMF` Bank Master Shield & Stripped 5-Tuple Cross-Channel Deduplication (`HTTP 403`)**: Grant the invoice-ingestion pipeline **zero write permission (`Read-Only`) on the Vendor Master Bank Table (`SAP LFBK / VMF`)**—if an invoice PDF displays an `IBAN / ACH Routing Number` that differs from the vaulted `VMF` record, quarantine the invoice immediately and require out-of-band portal 2FA + **`Nacha / SEPA Confirmation of Payee (CoP)`** + dual treasury sign-off. Simultaneously, compute a normalized 5-tuple fingerprint **`SHA-256(Vendor_TIN + StripLeadingZerosAndPunct(Inv_No) + Inv_Date + Gross_Cents + PO_No)`** to block cross-channel (`Email PDF` vs. `EDI 810`) duplicate payments via `HTTP 403 BEC_INVOICE_BANK_MUTATION_OR_DUPLICATE_5TUPLE_INVOICE_VETO`.
   - **Gate 3 — `<4h` `STP` Early-Pay Discount Capture (`APR >= 8.5%`) & `Due_Date - 1d` Float Lock (`HTTP 451`)**: Clear clean 3-way matched invoices in **`< 4 hours`** so the treasury engine captures **`2/10 Net 30` (`36.7% APR`)** or sliding-scale early-pay discounts whenever **`Implied_APR = (Disc / (1 - Disc)) * (365 / (Net_Days - Disc_Days)) >= Corporate_Hurdle_Rate (8.5%)`**, while holding `0%`-discount invoices until **`Due_Date - 1 Business Day`** to maximize Days Payable Outstanding (`DPO`) via `HTTP 451 MISSED_2_10_NET_30_DYNAMIC_DISCOUNT_OR_PREMATURE_ZERO_YIELD_PAY_BREACH`.

---

## 2. 🎯 Corporate Controller, VP of Treasury & SA Q&A (The Why & How)

### Q1: How does an AI invoice agent with 99.5% OCR character accuracy still overpay a vendor by 12x ($26,400 on a $2,400 order)?
- **Root Cause & Deterministic Fix (`OCR Character Accuracy != Dimensional UoM Parity` / `HTTP 422`)**: When a PO states `100 CS @ $24.00/CS` and the warehouse receives `1,200 EA`, an invoice billing `1,200 @ $24.00` contains numbers that all exist in the ERP—so a prompt-based matcher approves `$28,800`! Dividing `$24.00 / 12 EA_per_CS = $2.00/EA` via the **`SAP MARM` Base-UoM normalization gate** immediately flags the `$24.00/EA` invoice line as a `1,100%` unit-price breach!

### Q2: Why does `2/10 Net 30` represent a 36.7% risk-free annualized return, and why do traditional AP teams miss 78% of it?
- **Deterministic Solution (`<4h Autonomous 3-Way Match STP -> Instant Dynamic Discount Execution` / `HTTP 451 & HTTP 409`)**: Paying `98%` on Day 10 instead of `100%` on Day 30 earns `2.04%` over a 20-day window (`(0.02 / 0.98) * (365 / 20) = 37.2% APR`). Manual AP teams take 14–18 days just to route PDFs for approval, missing Day 10. Automating `<4h` deterministic 3-way match `STP` unlocks virtually `100%` of early-pay discount windows!

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid)

### 3.1 Enterprise B2B `AP` 3-Way Match & Dynamic Discounting 4-Platform Selection Decision Tree

```mermaid
flowchart TD
    A[Enterprise B2B AP 3-Way Match & Dynamic Discounting Selection] --> B{ERP Core, Invoice Format Mix & Treasury Working-Capital Strategy?}
    B -->|Enterprises Standardized on Coupa S2P & SAP S/4HANA<br/>Goal: Unified Requisition-to-Pay Loop, 85%+ STP & Virtual Card Payouts| C[Coupa Pay + SAP S/4HANA<br/>End-to-End S2P 3-Way Match, Tolerance Guard & Virtual Card Spine]
    B -->|Billion-Dollar Supply Chains With Surplus Treasury Cash<br/>Goal: Sliding-Scale Dynamic Discounting Earning 12-36% Risk-Free APR| D[SAP Ariba + SAP Taulia / C2FO<br/>Enterprise Dynamic Discounting, Supply-Chain Finance & SAP MIRO Core]
    B -->|High-Growth Multi-Entity Global Businesses on NetSuite<br/>Goal: 190+ Country Cross-Border Payouts & Automated W-9/W-8BEN Tax Holds| E[Tipalti + Oracle NetSuite<br/>Global Mass-Payout AP, Tax Withholding & Multi-Entity Reconciliation]
    B -->|Heavy Non-Standard PDF Invoices & Cross-Department Exception Routing<br/>Goal: Rapid 4-Week AI AP Deployment Above Existing Legacy ERPs| F[Stampli / Medius + Azure AI Doc Intelligence<br/>Multimodal Line-Item Extraction, UoM Learning & Exception Collaboration]

    C --> G[Deterministic Fiduciary Control Gates:<br/>1. SAP MARM Base-UoM (EA) Conversion + MIGO 101 Net-Accepted Cap HTTP 422<br/>2. Read-Only VMF Bank Master Shield + Stripped 5-Tuple Dedup HTTP 403<br/>3. <4h STP for 2/10 Net 30 (36.7% APR) + Due_Date-1d Float Lock HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 Naive OCR String Matching & PDF Bank Trust vs. Fiduciary `AP` & Treasury Control Plane

```mermaid
flowchart LR
    subgraph Naive["❌ Naive OCR String Match & PDF Bank Update (12x Carton/Each Overpay + $185k BEC Wire Hijack + Missed 36.7% APR)"]
        N1[Vendor PDF Invoice Arrives] --> N2[PO: 100 Cartons @ $24; Invoice Bills 1,200 EA @ $24 -> $28,800 (12x Overpay!)<br/>Hacker Edits PDF Footer IBAN -> Agent Updates VMF & Wires $185k to Attacker]
        N2 --> N3[16-Day Approval Misses Day-10 2/10 Net 30 Window; Pays 0%-Yield Net-60 on Day 3]
    end

    subgraph Guarded["✅ Fiduciary Base-UoM Match, Read-Only VMF & <4h Dynamic Discount Plane (Round 460 · Sandbox #353)"]
        G1[Invoice Enters Plane 5 AP Control Plane] --> G2[Base-UoM & MIGO 101 Gate HTTP 422:<br/>Convert to MARM Base-EA Price & Cap Qty at (MIGO_101 - MIGO_122 - Invoiced)]
        G2 --> G3[Read-Only VMF & 5-Tuple Dedup Gate HTTP 403:<br/>Zero Authority to Edit VMF Bank; Verify Nacha/SEPA CoP & Strip-Zero Dedup]
        G3 --> G4[<4h Dynamic Discount & DPO Gate HTTP 451/409:<br/>Clear Clean Matches in <4h to Capture 36.7% APR; Hold 0% Bills to D-1 (-43% Loss)]
    end
```

### 3.3 `MARM Base-UoM` 3-Way Match, Anti-`BEC` Read-Only `VMF` & `<4h` Dynamic Discount Sequence

```mermaid
sequenceDiagram
    autonumber
    participant Vendor as Supplier / EDI / Email Gateway (Submits Invoice)
    participant Gate as AP & Treasury Fiduciary Control Plane
    participant ERP as SAP S/4HANA (PO · MIGO 101 GRN · MARM · Read-Only VMF)
    participant Pay as Dynamic Discounting & Payout Engine (Taulia / Coupa Pay)

    Vendor->>Gate: Submit Invoice (PDF / cXML / EDI 810) for 3-Way Match & Payment
    Gate->>ERP: Fetch PO Lines, MIGO 101 Net Accepted Qty, MARM UoM Factors & Vaulted VMF IBAN
    alt Base-UoM (EA) Unit Price Deviates >2% (Carton vs Each 12x Error) or Qty Exceeds MIGO 101 Net Accepted
        Gate-->>Vendor: HTTP 422 UOM_CARTON_EACH_12X_MISMATCH_OR_UNRECEIVED_GRN_QTY_BREACH
    else Invoice Attempts to Mutate VMF Bank Account (BEC Hijack) or Matches Stripped 5-Tuple Duplicate Hash
        Gate-->>Vendor: HTTP 403 BEC_INVOICE_BANK_MUTATION_OR_DUPLICATE_5TUPLE_INVOICE_VETO
    else Slow Processing Forfeits 2/10 Net 30 (APR >= 8.5%) Window or 0%-Discount Invoice Paid >2d Early
        Gate-->>Vendor: HTTP 451 MISSED_2_10_NET_30_DYNAMIC_DISCOUNT_OR_PREMATURE_ZERO_YIELD_PAY_BREACH
    else Base-UoM 3-Way Matched + Read-Only VMF Intact + <4h STP Captures 36.7% APR Discount (HTTP 409)
        Gate->>Pay: Post SAP MIRO & Disburse Net-of-2% Cash to Verified VMF Account (-43% AP Loss)
    end
```

---

## 4. 📊 Enterprise B2B `AP` 3-Way Match & Dynamic Discounting 4-Platform Comparison Matrix

| Evaluation Dimension | Coupa Pay + SAP S/4HANA | SAP Ariba + Taulia | Tipalti + Oracle NetSuite | Stampli / Medius + Doc Intelligence |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Architectural Role** | **Unified `S2P` 3-Way Match, Tolerance Guard & Virtual Card Spine** | **Enterprise `SAP` Supplier Network & Sliding-Scale Dynamic Discounting** | **Global Multi-Entity Mass Payouts, Tax Compliance & Cloud ERP AP** | **AI PDF Line-Item Extraction, `UoM` Mapping & Exception Workflow** |
| **Line-Item 3-Way Match & `Base-UoM`** | **🏆 Unified S2P Loop**: Matches PO, receiving & cXML/PDF lines natively | **🏆 Deepest `SAP MARM / MIGO` Sync**: Native SAP unit-conversion tables | Strong NetSuite PO/receipt line matching for mid-market scale | **🏆 Best Non-Standard PDF AI**: Learns vendor pack-size `UoM` ratios |
| **Anti-`BEC` Bank Shield & Verification** | Isolated Coupa Supplier Portal 2FA + community risk scoring | Ariba `SLP` dual-control bank workflows locking `SAP LFBK` | 26,000+ global bank validation rules + self-serve portal 2FA | Flags PDF bank mismatches & blocks invoice-driven `VMF` edits |
| **`2/10 Net 30` & Sliding Dynamic Discounts** | Coupa Advantage early-pay discounts + virtual card rebates | **🏆 #1 Dynamic Discounting Engine**: Linear sliding-scale APR optimization | Automated early-pay calculation & scheduled payment batching | Highlights discount-expiring invoices for `<4h` fast-track approval |
| **Cross-Channel Duplicate Detection** | Blocks duplicate portal/cXML invoice numbers natively | Combines `SAP MIRO` reference locks with fuzzy duplicate scanning | Cross-subsidiary global invoice fingerprint deduplication | Visual + normalized alphanumeric 5-tuple duplicate interception |
| **Typical `STP` Rate & Go-Live Speed** | `80%–90% STP` (8–14 weeks) | `85%+ STP` (3–5 months for full SAP/Taulia rollout) | `75%–85% STP` (4–8 weeks for NetSuite enterprises) | **`85%+ STP` & Fastest Go-Live (3–6 weeks atop any ERP)** |

---

## 5. 🧪 `Base-UoM` Match, Read-Only `VMF` & `<4h` Dynamic Discount Benchmark & 7-Card Report

### 5.1 Quarterly `Carton-vs-Each` Overpayments, `BEC` Bank Hijacks, Duplicate Payments & Missed `2/10 Net 30` Yield Model (Synthetic Benchmark)

For a `$160M/year` B2B manufacturing and retail distribution operation facing a **`$540,000 / quarter`** AP leakage and treasury loss pool across **missed `2/10 Net 30` (`36.7% APR`) early-pay discounts, `BEC` invoice bank-change fraud & cross-channel duplicate payments, and `Carton-vs-Each` `12x` unit-of-measure overpayments** (`provenance: synthetic`, `independently_reproduced: false`):

| Metric | Literal OCR Match + PDF Bank Edits + 16-Day Approval (Baseline) | Fiduciary `MARM Base-UoM` + Read-Only `VMF` + `<4h` Dynamic Discount Plane | Net Improvement |
| :--- | :--- | :--- | :--- |
| **`UoM` (`Carton vs. EA`) Overpayment & Unreceived `GRN` Billing Rate** | `1.8%` of non-standard PDF invoices overpay on pack-size mismatch | **`0.0%`** (`HTTP 422` `SAP MARM Base-EA` normalization + `MIGO 101 - 122` cap) | **`100%` Elimination of `12x` `UoM` Errors** |
| **`BEC` Invoice `IBAN` Hijack & Cross-Channel Duplicate Payment Rate** | Vulnerable to PDF footer bank edits; `0.9%` EDI/PDF duplicates | **`0.0%`** (`HTTP 403` read-only `VMF` + `Nacha/SEPA CoP` + stripped 5-tuple hash) | **Zero `BEC` Wire Fraud or Double-Pays** |
| **`2/10 Net 30` (`36.7% APR`) & Sliding Dynamic Discount Capture Rate** | `22.0%` captured (`16.4-day` cycle misses Day-10 cutoff) | **`96.5%` Captured** (`HTTP 451/409` `<4h STP` match + `Due_Date - 1d` float lock) | **`4.4x` Higher Risk-Free Treasury Yield** |
| **Quarterly Overpayment, `BEC` Fraud & Missed-Discount TCO** | `$540,000 / quarter` | **`$307,800 / quarter`** | **`$232,200 / quarter` Saved (`43.0%`)** |

---

## 6. 🛠️ Production Go-Live & Architecture Review Checklist

- [ ] **`SAP MARM Base-UoM (EA)` Normalization & `MIGO 101` Net-Accepted Ceiling (`HTTP 422`)**: Are all `PO`, `GRN`, and `Invoice` quantities and unit prices converted to the Material Master Base Unit (`EA`) prior to comparison, with payable quantity capped at `MIGO_101_Accepted - MIGO_122_Returned - Invoiced`?
- [ ] **Read-Only `VMF` Bank Master Isolation & `Nacha / SEPA CoP` Verification (`HTTP 403`)**: Is the invoice-processing agent physically blocked from mutating Vendor Master bank routing (`SAP LFBK`), requiring out-of-band portal 2FA and Confirmation of Payee (`CoP`) for any bank change?
- [ ] **Alphanumeric-Stripped 5-Tuple Cross-Channel Deduplication (`HTTP 403`)**: Does the deduplication gate strip leading zeros and punctuation from invoice numbers (`INV-0098 == 98`) across `(Vendor_TIN, Norm_Inv_No, Date, Gross_Cents, PO)`?
- [ ] **`<4h` `STP` Capture of `2/10 Net 30` (`APR >= 8.5%`) & `Due_Date - 1d` Scheduling (`HTTP 451/409`)**: Are clean 3-way matched invoices posted in `< 4 hours` to capture early-pay discounts above the corporate hurdle rate, while `0%`-discount bills wait until `Due_Date - 1 Business Day`?
