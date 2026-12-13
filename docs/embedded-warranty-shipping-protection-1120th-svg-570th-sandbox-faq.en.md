# 🏆 1,120th Architecture SVG & 570th Interactive Policy Sandbox Dual Milestone: Embedded Extended Warranty (`ADH`), Shipping Protection, Post-Purchase `IMEI` Diagnostic Locks & Co-Terminous `Pro-Rata` Refund Agent Selection Guide: Extend vs. Mulberry / Clyde vs. Route / Corso vs. Assurant / Allstate Protection Plans

> **Reading Guide**: This decision guide is written for **Cloud & AI Solution Architects** designing **Checkout-Embedded Extended Warranties & Accidental Damage from Handling (`ADH`), Porch-Piracy Shipping Protection, 90-Second AI Claims with Replacement-Order Flywheels, and Co-Terminous `RMA` Pro-Rata Refunds** across consumer electronics, appliances, furniture, jewelry, and D2C retail. Modeled strictly after `ib-vs-ethernet-roce-selection-faq.md`, it delivers a 6-part executive decision framework, three architectural Q&As, Mermaid visual flows, a 4-platform comparison matrix, a 7-Card benchmark report, and a production risk checklist.

![Embedded Warranty, Shipping Protection & Claims AI Architecture](../assets/svg/1120-embedded-warranty-shipping-protection-1120th-svg-2026-12-14.svg)

---

## 1. 📌 Executive Summary

In consumer electronics, appliances, and furniture e-commerce, product net margins often sit at `8%–12%`, whereas attaching a `$79–$149` **embedded extended warranty or shipping protection plan (`8%–16%` attach rate)** yields a **`40%–55%` pure-profit merchant commission**—lifting total operating profit by `25%+` with zero inventory risk. However, deploying autonomous warranty upsell and claims agents without strict regulatory and anti-fraud gates exposes merchants to **three costly failure modes**:
1. **Pre-Checked Shipping-Protection Toggles (`FTC / CA SB-478` Drip-Pricing Lawsuits) & Post-Purchase "Broken-Screen" Adverse Selection**: Pre-checking a `$4.95` shipping protection switch in the cart triggers regulatory fines and "unauthorized charge" disputes; meanwhile, allowing buyers to purchase Accidental Damage (`ADH`) coverage 20 days after delivery without a hardware diagnostic check lets users drop their tablet first, buy a `$39` plan five minutes later, and claim a `$999` replacement the next morning;
2. **Orphaned Warranty Contracts on Main-Item `RMA` Returns & Sales-Tax Misclassification**: When a buyer returns a `$1,200` espresso machine on Day 14, naive OMS workflows refund the `$1,200` hardware line but leave the `$129` 3-year warranty active (`Orphaned Contract`), sparking instant chargebacks; or when an OEM swaps a defective unit in Year 1 (`Old_Serial -> New_Serial`), the Year 2 extended warranty claim fails due to serial mismatch;
3. **Porch-Piracy (`DNR`) Double-Dipping (Shipping-Protection Replacement + Credit-Card Chargeback) & Limit-of-Liability (`LoL`) Overruns**: Fraud rings claim a package was stolen to get a free instant replacement shipment and simultaneously file a `Visa 13.1 (Merchandise Not Received)` chargeback with their bank.

| Evaluation Dimension | **Extend (Product & Shipping Protection)** | **Mulberry / Clyde** | **Route / Corso (Shipping Protection)** | **Assurant / Allstate Protection Plans** |
| :--- | :--- | :--- | :--- | :--- |
| **Core Positioning** | API-first embedded warranty + shipping protection + 90-second AI claims that buy replacement units directly from the merchant's store | High-converting PDP/cart warranty modals tailored for mid-market furniture, jewelry, and D2C brands | Visual package tracking, carbon-neutral shipping, and instant 1-click reorder on lost/stolen parcels | Global Fortune 500 licensed insurance underwriters with physical depot & in-home technician networks |
| **Best-Fit Scenario** | Electronics, appliances, e-bikes, fitness gear, and auto parts (`$150–$3,000` AOV) | Furniture (stain/structural protection), mattresses, watches, and cookware on Shopify/BigCommerce | Apparel, beauty, and lifestyle brands battling high porch-piracy (`DNR`) volume | Big-box retail chains, telcos, and major white-goods appliances requiring on-site field repair |
| **Replacement-Order GMV Flywheel** | ⭐⭐⭐⭐⭐ (Extend pays full retail price to place a new replacement order in the merchant's OMS—generating a 2nd sale!) | ⭐⭐⭐⭐ (Issues merchant-locked store credit / replacement vouchers) | ⭐⭐⭐⭐⭐ (Auto-places `$0` replacement order funded by the protection pool) | ⭐⭐⭐ (Primarily depot repair, field service, or cash reimbursement) |
| **Anti-Fraud & Post-Purchase Screening** | ⭐⭐⭐⭐⭐ (`Kalepa` AI underwriting + post-purchase diagnostic & 30-day waiting locks) | ⭐⭐⭐⭐ (Rule-based eligibility window & serial binding) | ⭐⭐⭐⭐ (Carrier GPS delivery photo verification + police report gate `>$300`) | ⭐⭐⭐⭐⭐ (Actuarial SIU fraud investigation & physical salvage return verification) |

> 💡 **Architect's One-Line Selection Rule**:
> - **Electronics, appliance, fitness, and mobility brands wanting `40%–55%` commission share AND an automatic 2nd retail sale on every approved replacement claim** 👉 Choose **Extend**;
> - **Furniture, mattress, and jewelry D2C brands seeking rapid deployment and stain/accidental coverage** 👉 Choose **Mulberry (or Clyde)**;
> - **High-volume parcel brands seeking visual tracking and instant porch-piracy reorders** 👉 Choose **Route or Corso**;
> - **Global omnichannel giants and major home appliances requiring in-home field repair technicians** 👉 Choose **Assurant or Allstate Protection Plans**.

---

## 2. 🎯 Architect & Business Stakeholder Q&A (The Tough Questions)

### Q1: Why is pre-checking the `$4.95` shipping-protection box in the cart a massive legal liability—and how do we offer high-converting Post-Purchase warranty emails without getting scammed by people who already cracked their screen?
- **Business Pain Point**: The US `FTC Junk Fee Rule` and `California SB-478` strictly prohibit pre-checked negative-option add-ons. Meanwhile, post-delivery warranty emails convert well (`4%–7%`), but without verification, buyers only click the email *after* they drop their device.
- **Architectural Solution (`Explicit Click-Event Opt-In Hash` + `Post-Delivery Diagnostic & 30-Day Waiting Lock`)**:
  1. **Cryptographic Opt-In Event Binding (`HTTP 422`)**: Default all warranty and shipping-protection toggles to `checked = false`. The checkout API only accepts a protection line item if accompanied by a signed client interaction proof (`explicit_opt_in_event_hash`). Any pre-checked injection or post-delivery `ADH` purchase lacking verification returns `HTTP 422 PRECHECKED_JUNK_FEE_OR_POST_PURCHASE_CRACKED_VETO`;
  2. **Post-Delivery Mirror-Selfie & `IMEI` Telemetry Gate**: For `ADH` plans bought `>48h` after carrier delivery, require an automated **WebRTC mirror-reflection screen integrity scan + device health ping** or enforce a mandatory **30-day waiting period** before accidental claims activate.

### Q2: When a customer returns a `$1,200` laptop within 30 days, why does the `$149` extended warranty often stay unrefunded (`Orphaned Contract`)—and what happens when an OEM swaps the hardware serial number in Year 1?
- **Business Pain Point**: Treating the warranty as an unlinked digital SKU leaves the customer billed for a warranty on a product they already returned. Furthermore, if the manufacturer replaces a lemon unit in Month 6 (`SN-001 -> SN-002`), the extended warranty provider will reject a Month 18 claim because `SN-002` isn't on the policy.
- **Architectural Solution (`Parent-Child Co-Terminous RMA Cascade` + `Daily Pro-Rata Formula` + `Serial Hot-Swap`)**:
  1. **Atomic Co-Terminous `RMA` Cascade (`HTTP 403`)**: Link every warranty contract via `parent_order_line_id`. Returning the hardware within the full-refund window automatically triggers a `100%` refund of the attached warranty; mid-term cancellations execute the statutory daily pro-rata formula:
     $$\text{Refund} = \text{Gross\_Premium} \times \frac{\text{Remaining\_Days}}{\text{Total\_Contract\_Days}} - \text{Claims\_Paid}$$
  2. **Automated `Serial_Number` Hot-Swap & Statutory Tax Code (`SW054000`)**: Whenever an OEM warranty exchange updates the unit serial in OMS, automatically patch `/contracts/{id}/serial`. Any unrefunded orphaned warranty on `RMA` or misclassified service-contract sales tax triggers `HTTP 403 ORPHANED_WARRANTY_ON_RMA_OR_TAX_MISCLASS_VETO`.

### Q3: How do we prevent "Porch Piracy (`DNR`)" double-dipping—where a fraudster claims a free replacement order via shipping protection and simultaneously files a credit card chargeback?
- **Business Pain Point**: Paying out cash or unverified replacements on `Did Not Receive` claims invites organized double-dipping across the insurance rail and the card-network dispute rail.
- **Architectural Solution (`Carrier GPS Photo Proof` + `Replacement-Order OTP Lock` + `100% Limit-of-Liability Cap`)**:
  1. **Carrier GPS (`<50m`) & Porch Photo Verification + Subrogation Lock**: Cross-check carrier delivery GPS coordinates and porch photos; require an online police report number and signed subrogation assignment for stolen claims `>$300`;
  2. **Replacement-Order Flywheel & `100% LoL` Ceiling (`HTTP 451`)**: Fulfill approved claims by having the underwriter fund a replacement order in the merchant's OMS with mandatory `OTP/Signature Delivery`, and sync the replacement delivery proof into the `Visa CE 3.0` dispute defender. If cumulative claims exceed `100%` of the original item price (`Limit of Liability`) or match a repeat `DNR` fraud ring, raise `HTTP 451 CLAIM_EXCEEDS_LOL_CAP_OR_DOUBLE_DNR_FRAUD_BREACH`.

---

## 3. 🧭 Visual Architecture & Flows

### 3.1 4-Platform Selection Decision Tree

```mermaid
flowchart TD
    A[Embedded Warranty & Shipping Protection Selection] --> B{Primary Coverage Scope?}
    B -->|In-Transit Loss, Damage & Porch Piracy (Shipping Protection)| C[Route / Corso Green Shipping Protection<br/>Visual Parcel Tracking + 1-Click OMS Reorder]
    B -->|Multi-Year Extended Warranty & Accidental Damage (ADH)| D{Product Category & Service Model?}
    D -->|Electronics / Appliances / Mobility / Auto: Want 90s AI Claims & Replacement GMV| E[Extend Product & Shipping Protection<br/>API-First Dynamic Pricing + Replacement-Order Flywheel]
    D -->|Furniture / Mattresses / Jewelry / Lifestyle D2C| F[Mulberry / Clyde Embedded Warranty<br/>High-Converting Modals + Stain/Structural Coverage]
    D -->|Major White-Goods Appliances / Telco: Need On-Site Field Technicians| G[Assurant / Allstate Protection Plans<br/>Global Licensed Insurer + Physical Repair Depots]
```

### 3.2 End-to-End Opt-In Compliance, Post-Purchase Diagnostic & Co-Terminous RMA Control Plane

```mermaid
flowchart LR
    subgraph Checkout["Point-of-Sale & Post-Delivery Attach"]
        POS["Cart / PDP Upsell<br/>Strict Unchecked Default (Opt-In)"]
        POST["Post-Delivery (>48h) Email<br/>Requires Mirror-Selfie Screen Scan"]
    end

    subgraph ControlPlane["Embedded Protection Compliance & Claims Control Plane (G1 / G2 / G3)"]
        G1["Gate 1: Explicit Opt-In & Diagnostic Lock<br/>Ban Pre-Checked Toggles + 30d ADH Wait (HTTP 422)"]
        G2["Gate 2: Co-Terminous RMA & Tax Lock<br/>Auto-Refund Warranty on RMA + Serial Swap (HTTP 403)"]
        G3["Gate 3: 100% LoL Cap & Anti-DNR Lock<br/>Cap Payout <=Item Price + GPS Photo Check (HTTP 451)"]
    end

    subgraph Flywheel["Replacement-Order Flywheel"]
        REP["Underwriter Buys Replacement SKU from Merchant<br/>Merchant Earns 50% Premium Share + 2nd Retail Sale!"]
    end

    POS & POST --> G1 --> G2 --> G3 --> REP
```

### 3.3 90-Second AI Claim Approval & Replacement-Order Flywheel Sequence

```mermaid
sequenceDiagram
    autonumber
    participant User as Customer
    participant Agent as Embedded Warranty & Claims Agent (Extend)
    participant Store as Merchant OMS (Shopify / ERP)
    participant WMS as Merchant WMS

    Note over User,Store: Day 1: Buys $499 Espresso Machine + Explicit Opt-In $49 2-Yr Plan (Merchant nets $24.50 instant profit)
    User->>Agent: Day 410: Pump fails; submits contract ID & short symptom video
    Agent->>Agent: Verify active policy & cumulative claims <= $499 LoL cap (Gate 3); approve in 90s
    Agent->>Store: Fund $499 virtual card / credit to place $0 Replacement Order in Merchant OMS (+$499 new GMV!)
    Store->>WMS: Dispatch replacement unit & bind new serial SN-NEW-882 to remaining policy term
    WMS-->>User: Ship replacement unit (Mandate: emb_warr_1120_optim_409)
```

---

## 4. 📊 4-Platform Comparison Matrix

| Dimension | **Extend** | **Mulberry / Clyde** | **Route / Corso** | **Assurant / Allstate** |
| :--- | :--- | :--- | :--- | :--- |
| **Merchant Commission Share** | `40%–55%` of gross warranty premium | `35%–50%` of gross warranty premium | Conversion lift / revenue-share tiers | Custom enterprise tiered commission |
| **Replacement-Order GMV Flywheel** | **Industry benchmark** (buys replacement unit directly from merchant store) | Issues merchant store credit / gift cards | **Instant 1-click reorder** in merchant OMS | Primarily repair depot or cash check |
| **Regulatory Compliance (`FTC / SB-478`)** | Licensed in all 50 states + strict explicit Opt-In widgets | Licensed carrier backing + compliant modals | Compliant explicit Opt-In checkout toggles | Global Tier-1 insurance regulatory compliance |
| **Co-Terminous `RMA` Auto-Refund** | Native webhook sync with Shopify, Magento, Netsuite, SAP | Native e-commerce cart/refund sync | Auto-refunds protection if order cancels pre-ship | Requires custom ERP/POS integration |
| **Pricing (`official_list_price`)** | **$0 setup / $0 SaaS fee** (pure revenue-share split) | Free plugin or SaaS tier + revenue share | Free merchant install (buyer pays `~1.5%–3%` premium) | Enterprise custom contract (3–6 mo integration) |

---

## 5. 🧪 Warranty Profit & Anti-Fraud Savings & 7-Card Benchmark Report

> **Provenance & Anonymization**: Metrics below are generated deterministically by `evaluate_embedded_warranty_shipping_protection_1120th_svg_policy` in `lab/webiq_commerce_demo.py` (`provenance="synthetic"`, `independently_reproduced=False`), modeling a `$40M/yr` electronics and home-goods retailer facing a `$470,000/quarter` pre-checked drip-fee dispute, post-delivery cracked-screen fraud, orphaned warranty chargeback, and `DNR` double-dip pool.

| Card # | Headline-as-Finding | Key Quantitative Evidence & Architectural Finding |
| :---: | :--- | :--- |
| **Card 1** | **HANDS-ON · EMBEDDED WARRANTY & SHIPPING PROTECTION** | Quarterly warranty fraud, orphaned-RMA dispute, and drip-fee bleed drops from **$470,000** to **$263,200**, saving **$206,800/quarter (-44.0%)** with mandate `emb_warr_1120_optim_409`. |
| **Card 2** | **SCENARIO: $499 APPLIANCE & POST-DELIVERY ADH** | Blocks an uninspected Day-18 post-delivery cracked-screen policy, auto-refunds a `$49` plan on hardware `RMA`, and drives a `$499` underwriter-funded replacement order on Day 410. |
| **Card 3** | **WHAT I TESTED (FULL EVALUATION MATRIX)** | Evaluates 4 deterministic states: `HTTP 422` (pre-checked junk fee / uninspected post-purchase `ADH`), `HTTP 403` (orphaned warranty on `RMA` / tax error), `HTTP 451` (`>100% LoL` cap / `DNR` double-dip), and `HTTP 409/200`. |
| **Card 4** | **UNDER THE HOOD (PRO-RATA & LOL CONTRACT)** | Deterministic verifier: `Valid_Claim = (Explicit_OptIn_Hash) and (not PostPurchase or Diag_Passed) and (Cum_Claims + Claim <= Item_Price)`. |
| **Card 5** | **ROBUSTNESS CHECK (PERTURBATION TEST)** | Parent-child line-item graph cascades partial-bundle hardware `RMAs` to their linked warranty contracts at **100%** accuracy (**0.0 pts** variance). |
| **Card 6** | **LATENCY (DYNAMIC UNDERWRITING QUOTE)** | Fetching SKU-specific dynamic warranty pricing and statutory tax codes on PDP/cart completes in **24 ms P95**. |
| **Card 7** | **MY TAKE (GOOD FIT VS. NOT FOR)** | ✅ **Good fit**: Electronics, appliances, furniture, watches, mobility, and parcel D2C; ⛔ **Not for**: Perishable groceries or instant digital downloads. |

```chart
{
  "data": {
    "values": [
      { "scenario": "Ungoverned Baseline (Pre-Checked Fines + ADH Fraud + Orphan RMA)", "category": "Quarterly Warranty Bleed (USD)", "amount": 470000 },
      { "scenario": "Governed Explicit Opt-In + Diag Lock + Co-Terminous RMA Plane", "category": "Quarterly Warranty Bleed (USD)", "amount": 263200 },
      { "scenario": "Quarterly Saved Disputes, Fraud & Replacement Margin (-44%)", "category": "Quarterly Net Savings (USD)", "amount": 206800 }
    ]
  },
  "semantic_types": {
    "scenario": "Category",
    "category": "Name",
    "amount": "Amount"
  },
  "chart_spec": {
    "chartType": "Bar Chart",
    "title": "Embedded Warranty Opt-In, Diagnostic Lock & Co-Terminous RMA Save $206,800/Qtr (-44%)",
    "subtitle": "Deterministic simulation across a $470,000 quarterly warranty fraud & compliance bleed pool (synthetic)",
    "encodings": {
      "x": "scenario",
      "y": "amount",
      "color": "category"
    }
  }
}
```

---

## 6. 🛠️ Production Readiness & Risk Review Checklist

- [ ] **1. Ban Pre-Checked Toggles & Enforce Signed Opt-In Proofs (`HTTP 422`)**: Are all shipping-protection and warranty switches unchecked by default with `explicit_opt_in_event_hash` logging for `FTC / CA SB-478` compliance?
- [ ] **2. Post-Delivery (`>48h`) Hardware Diagnostic & 30-Day Waiting Lock (`HTTP 422`)**: Do post-purchase `ADH` warranty offers require a live mirror-selfie screen check or a 30-day activation waiting period?
- [ ] **3. Co-Terminous Hardware-to-Warranty `RMA` Auto-Refund (`HTTP 403`)**: Does refunding the physical product automatically refund `100%` (or statutory daily pro-rata) of the linked warranty contract?
- [ ] **4. Automated `Serial_Number` Hot-Swap on Year-1 OEM Exchanges**: When a defective unit is swapped under manufacturer warranty, is the new serial number automatically patched onto the extended warranty contract?
- [ ] **5. `100% Limit-of-Liability` Cap & `DNR` Subrogation Lock (`HTTP 451`)**: Are cumulative claims capped at original purchase price, with replacement delivery proofs synced to `Visa CE 3.0` chargeback defense?
