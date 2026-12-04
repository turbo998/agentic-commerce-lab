# Enterprise B2B Accounts Payable (`AP`) Line-Item 3-Way Match (`PO == GRN == Invoice`), `Base-UoM` Conversion, Anti-`BEC` Bank Shield & `2/10 Net 30` Dynamic Discounting Agent Selection: `Coupa Pay + SAP S/4HANA` vs. `SAP Ariba + Taulia` vs. `Tipalti + NetSuite` vs. `Stampli / Medius + Azure AI Document Intelligence` Architecture Guide

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing automated Accounts Payable (`AP`) 3-way matching, Business Email Compromise (`BEC`) bank-hijack defense, and treasury dynamic discounting (`2/10 Net 30`) agents for manufacturing, retail, and global shared-service centers
> - **Core Scenarios**: Overpaying `12x` when a Purchase Order (`PO`) specifies `100 Each (EA @ $10)` while the vendor PDF invoice bills `100 Cases (CS = 12 EA @ $120)` without `SAP MARM` Base-UoM normalization (or paying for 20 defective units rejected under `MIGO 122`), wiring `$250,000` to a `BEC` attacker whose spoofed PDF invoice overwrote the `SAP LFBK` vendor bank master, and missing the **`2/10 Net 30` (`36.7%` annualized risk-free yield)** early-payment window due to slow manual exception routing
> - **Language / 双语版本**: [**English (Current)**](b2b-ap-three-way-match-uom-bec-dynamic-discount-r499-faq.en.md) | [**中文 (`b2b-ap-three-way-match-uom-bec-dynamic-discount-r499-faq.md`)**](b2b-ap-three-way-match-uom-bec-dynamic-discount-r499-faq.md)

![Enterprise B2B AP 3-Way Match, Anti-BEC & Dynamic Discounting Architecture](../assets/svg/942-b2b-ap-three-way-match-bec-discount-r499-2026-12-05.svg)

---

## 1. 📌 Executive Summary

In Enterprise Accounts Payable (`AP`), wiring an LLM/OCR extractor directly into `SAP MIRO` voucher posting without deterministic unit conversion and master-data isolation causes three catastrophic treasury leaks:
1. **`12x` Pack-Size `UoM` Overpayments & Unadjusted `MIGO 122` Rejections**: Procurement buyers issue POs in `Each (EA)`, receiving docks scan `Pallets (PAL)`, and suppliers bill in `Cases (CS = 12 EA)`. Matching raw line-item numbers without normalizing via the **`SAP MARM` Material Unit-of-Measure conversion table** causes `12x` overpayments, while matching against gross `MIGO 101` receipts without subtracting `MIGO 122` quality-control returns pays vendors for rejected goods;
2. **PDF Invoice `BEC` `IBAN` Hijacking & Leading-Zero Duplicate Payouts (`INV-00892 == 892`)**: In Business Email Compromise (`BEC`) attacks, fraudsters intercept a real vendor thread and attach a PDF invoice with altered `Remit-To IBAN` coordinates. If the invoice ingestion pipeline has write access to the Vendor Master Bank File (`SAP LFBK / VMF`), `$250,000+` wires are stolen irreversibly. Meanwhile, submitting `892` via `EDI 810` and `INV-00892` via email bypasses naive string deduplication;
3. **Forfeited `2/10 Net 30` (`36.7% APR`) Discounts & Premature Zero-Discount Cash Outflow**: Taking 14 days to approve an invoice forfeits the `2%` 10-day early-pay discount (`36.7%` annualized risk-free treasury return); conversely, disbursing a zero-discount `Net-60` invoice on Day 1 destroys 59 days of treasury yield.

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Closed-Loop `P2P`, Native `PO Flip`, Virtual Card Rebates & Early Pay**: Choose **`Coupa Pay + SAP S/4HANA`**;
- **Global Direct Manufacturing 3-Way Match & Sliding-Scale Dynamic Discounting**: Choose **`SAP Ariba + Taulia`**;
- **196-Country Cross-Border Mass Payouts & `KPMG`-Validated `W-9 / W-8BEN` Tax Compliance**: Choose **`Tipalti + NetSuite`**;
- **Complex Non-PO / Multi-Line PDF Invoice `GL` Coding & Multi-ERP Bridging**: Choose **`Stampli` or `Medius + Azure AI Document Intelligence`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we match a PO in `EA`, a warehouse receipt in `Pallets`, and an invoice in `Cases` with zero risk of a 12x pack-size overpayment?
- **Root Cause**: Comparing unnormalized quantity/price fields and ignoring reverse return movement types (`MIGO 122`).
- **Deterministic Architectural Redline (`HTTP 422 UOM_CONVERSION_MISMATCH_OR_UNADJUSTED_MIGO122_GRN_BREACH`)**:
  1. **Mandatory `SAP MARM` `Base-UoM (EA)` Normalization & Net-Accepted `GRN` Ceiling**: Convert all `PO`, `GRN`, and `Invoice` lines to `Base-UoM (EA)` before comparison:
     $$\text{Invoiced\_Qty}_{\text{EA}} \le \text{Net\_Accepted\_GRN}_{\text{EA}} = \sum \text{MIGO}_{101} - \sum \text{MIGO}_{122} - \sum \text{Prior\_MIRO}_{\text{EA}}$$
  2. **Strict Line-Level Price/Qty Tolerance Gate**: Block (`HTTP 422`) any voucher where normalized unit price exceeds `PO` price by `> 1.0%` or normalized quantity exceeds `Net_Accepted_GRN_EA`.

### Q2: How do we make our AP pipeline 100% immune to PDF invoices that try to change a vendor's bank account (`BEC`), and how do we catch cross-channel duplicates?
- **Root Cause**: Allowing invoice ingestion workers to mutate vendor banking records and checking duplicate invoice numbers via raw string equality.
- **Deterministic Architectural Redline (`HTTP 403 INVOICE_BEC_IBAN_MUTATION_OR_NORMALIZED_5TUPLE_DUPLICATE_VETO`)**:
  1. **100% Read-Only `VMF` (`SAP LFBK`) Isolation from Invoice Streams**: The invoice processing plane has **zero write permissions** to vendor bank master tables; all payouts route exclusively to pre-verified `VMF` accounts, and any mismatch between invoice-printed `IBAN` and `VMF` triggers an immediate `HTTP 403` security quarantine;
  2. **Prefix/Leading-Zero Stripped 5-Tuple Deduplication**: Canonicalize invoice numbers (`"INV-000892"` $\to$ `"892"`) and enforce a unique hash across `(Vendor_ID, Canonical_Inv_No, Inv_Date, Gross_Cents, Tax_ID)` across EDI, portal, and PDF channels (`HTTP 403`).

### Q3: How do we capture every `2/10 Net 30` (`36.7% APR`) discount while keeping zero-discount cash in our treasury account until the last possible day?
- **Root Cause**: FIFO manual review queues that treat discount-bearing invoices identically to `Net-60` zero-discount bills.
- **Deterministic Architectural Redline (`HTTP 451 MISSED_2_10_NET_30_DISCOUNT_OR_PREMATURE_ZERO_DISCOUNT_PAYOUT_BREACH`)**:
  1. **Sub-`4h` Straight-Through Processing (`STP`) for Early-Pay Discounts**: Prioritize matched invoices carrying `2/10 Net 30` or `Taulia` sliding-scale `APR > WACC + 300 bps` to complete `SAP MIRO` posting in `< 4 hours` and settle on Day 10;
  2. **`Due_Date - 1d` Treasury Float Lock for Zero-Discount Invoices**: Schedule `ISO 20022 pain.001` disbursement for `0%`-discount invoices strictly at **`Due_Date - 1 Business Day`** (`HTTP 451` if discount is forfeited or zero-discount cash is released early).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + `AP` 3-Way Match Control Plane + `<4h STP` Sequence)

### 3.1 Enterprise B2B `AP` & 3-Way Match Platform Selection Decision Tree
```mermaid
flowchart TD
    A[Enterprise B2B AP & 3-Way Match Platform Selection] --> B{ERP Backbone & Treasury Settlement Goal?}
    B -->|Coupa P2P + SAP S/4HANA Enterprises<br/>Needs closed-loop PO Flip, VCN rebates & Early Pay| C["Coupa Pay + SAP S/4HANA (MIRO)<br/>(Native PO Flip + 1.5% VCN rebate + Early Pay)"]
    B -->|Global Direct Manufacturing Supply Chains<br/>Needs sliding-scale dynamic discounting & MIGO sync| D["SAP Ariba + Taulia Dynamic Discounting<br/>(Native MIGO 101/122 match + 36.7% APR yield)"]
    B -->|Multi-Subsidiary Global Payouts on NetSuite / Mid-ERP<br/>Needs 196-country FX wires & automated W-8/W-9 tax| E["Tipalti + NetSuite<br/>(Global mass payouts + KPMG-certified tax withholding)"]
    B -->|Complex Non-Standard PDFs Across Multiple ERPs<br/>Needs line-item UoM normalization & AI GL coding| F["Stampli / Medius + Azure AI Document Intelligence<br/>(Billy AI line-item GL coding + 99% touchless STP)"]
```

### 3.2 End-to-End `Base-UoM` 3-Way Match, Read-Only `VMF` & `2/10 Net 30` Control Plane
```mermaid
flowchart LR
    subgraph Ingress["Multi-Channel Invoice Ingress"]
        I1["PDF Email / EDI 810 / Ariba cXML"]
    end

    subgraph ControlPlane["Deterministic AP 3-Way Match & Anti-BEC Control Plane"]
        G1["Gate 1: SAP MARM Base-UoM & Net GRN Gate<br/>Convert CS->EA + subtract MIGO 122 rejects (HTTP 422)"]
        G2["Gate 2: Read-Only VMF Bank Lock & 5-Tuple Dedup<br/>Block PDF IBAN changes (BEC) & leading-0 dups (HTTP 403)"]
        G3["Gate 3: <4h STP 2/10 Net 30 & D-1 Float Gate<br/>Capture 36.7% APR discount + hold 0% bills (HTTP 451)"]
    end

    subgraph Payout["SAP MIRO & ISO 20022 Treasury Execution"]
        S1[Disburse Exclusively to Verified VMF IBAN]
    end

    I1 --> G1 --> G2 --> G3 -->|HTTP 409/200 Zero-Leakage Voucher| S1
```

### 3.3 `Base-UoM` Normalization, `BEC` Quarantine & `<4h STP` `2/10 Net 30` Capture Sequence
```mermaid
sequenceDiagram
    autonumber
    participant V as Supplier / Email Gateway
    participant G as AP 3-Way Match Control Plane
    participant SAP as SAP S/4HANA (MARM / MIGO / LFBK)
    participant TRS as Treasury Payment Engine (ISO 20022)

    V->>G: 1. Ingest Invoice #INV-00892 (10 CS @ $120/CS = $1,200, Terms: 2/10 Net 30)
    G->>G: 2. Canonicalize 5-tuple (INV-00892 -> 892) -> Confirm zero prior EDI/PDF duplicate
    G->>SAP: 3. Compare printed IBAN vs. SAP LFBK: Mismatch detected -> Ignore PDF IBAN & flag BEC alert (prevent HTTP 403)!
    G->>SAP: 4. Normalize via SAP MARM: 10 CS × 12 EA/CS = 120 EA @ $10/EA == Net MIGO 101 Accepted (120 EA)
    G->>SAP: 5. Post touchless SAP MIRO voucher in < 4 hours
    G->>TRS: 6. Schedule Day-10 payout of $1,176 ($24 / 36.7% APR saved) to verified LFBK IBAN (HTTP 409)
```

---

## 4. 📊 4-Platform Enterprise B2B `AP` & 3-Way Match Comparison Matrix

| Evaluation Dimension | `Coupa Pay + SAP S/4HANA` | `SAP Ariba + Taulia` | `Tipalti + NetSuite` | `Stampli / Medius + Azure Doc AI` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Closed-loop P2P, PO Flip, virtual-card rebates & spend control | Direct manufacturing 3-way match & sliding-scale dynamic discounting | Global 196-country FX mass payouts & `W-9 / W-8BEN` compliance | Complex PDF line-item extraction, `UoM` mapping & multi-ERP `GL` coding |
| **`Base-UoM` & `MIGO 101/122` Match** | **Best-in-Class** (native PO Flip & line-level tolerance locks) | **Best-in-Class** (native `SAP MARM` & real-time `MIGO` receipt sync) | Strong (deep 3-way match with NetSuite receipts) | **Best-in-Class** (automated pack-size `CS->EA` conversion & split lines) |
| **Anti-`BEC` Bank Shield & Dedup** | **Best-in-Class** (decoupled Coupa Supplier Portal bank verification) | **Best-in-Class** (immutable `SAP LFBK` dual-control workflow) | **Best-in-Class** (26,000+ global bank validation rules & OFAC screening) | **Best-in-Class** (strict read-only separation from ERP bank master) |
| **`2/10 Net 30` Dynamic Discounting** | **Best-in-Class** (Coupa Early Pay + instant VCN settlement) | **Best-in-Class** (Taulia linear day-1-to-29 sliding-scale APR) | Automated early-pay term scheduling | Auto-prioritizes discount-bearing invoices for `<4h` review |
| **Reference Pricing (`official_list_price`)** | Enterprise P2P platform subscription | SAP network tier + % of captured early-pay discount | `$129–$600+/mo` + per-payout transaction fee | Annual invoice-volume tier |

---

## 5. 🧪 `Base-UoM` 3-Way Match, Anti-`BEC` & `2/10 Net 30` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_b2b_ap_3way_match_r499_policy` in `lab/webiq_commerce_demo.py` modeling a `$530,000/quarter` `12x` pack-size `UoM` overpayment, `BEC` `IBAN` hijack, duplicate invoice, and missed `2/10 Net 30` discount risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$530,000/quarter` `UoM` overpay, `BEC` fraud, duplicate billing, and missed early-pay discount risk pool, enforcing `SAP MARM Base-UoM` + Read-Only `VMF` + `<4h STP` Dynamic Discounting cuts net loss to `$302,100`, **saving `$227,900/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks unconverted `Case vs. Each` invoices or charges for `MIGO 122` rejected goods (`HTTP 422`), and vetoes PDF `IBAN` overwrites or stripped 5-tuple duplicates (`HTTP 403`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (`Base-UoM` conversion mismatch or invoice qty `> MIGO 101 - MIGO 122`), `HTTP 403` (invoice attempting `VMF` `IBAN` mutation or hitting normalized 5-tuple duplicate check), `HTTP 451` (missing `2/10 Net 30` discount window or paying `0%`-discount bill prior to `Due_Date - 1d`), and `HTTP 409` (`<4h STP` 3-way match & discount confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `B2bAp3WayMatchR499PolicyInput` and the 3-way conservation equation. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `100.0%` `BEC` bank-change block rate and `100.0%` leading-zero duplicate detection across 100 multi-channel invoice permutations. |
| **Card 6** | `6/7 · LATENCY` | `MARM` unit normalization, 5-tuple hash lookup, and `APR` hurdle check complete in `< 1.0ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All B2B enterprises processing PO-backed and recurring supplier invoices; **Not for**: Ad-hoc employee petty-cash reimbursements. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Normalize All `PO / GRN / Invoice` Lines to `SAP MARM Base-UoM (EA)` & Cap at `MIGO 101 - MIGO 122`**: Eliminate `12x` case-vs-each overpayments and charges for rejected goods (`HTTP 422`).
- [ ] **Enforce 100% Read-Only `VMF` (`SAP LFBK`) Isolation & Stripped 5-Tuple Cross-Rail Deduplication**: Never allow an invoice payload to modify vendor bank coordinates and strip prefixes/zeros (`INV-00892 -> 892`) before duplicate checking (`HTTP 403`).
- [ ] **Fast-Track `2/10 Net 30` Invoices (`<4h STP`) & Lock `0%`-Discount Bills to `Due_Date - 1d`**: Capture `36.7%` annualized early-pay yields while preserving treasury float (`HTTP 451`).
