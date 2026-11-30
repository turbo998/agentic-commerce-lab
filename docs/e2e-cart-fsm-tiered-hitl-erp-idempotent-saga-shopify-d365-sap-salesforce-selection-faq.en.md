# End-to-End Commercial Agent Architecture Selection Guide: Deterministic `Cart FSM`, Tiered `Human-in-the-Loop (FIDO2 / SOD)` & Cross-ERP (`Shopify / Dynamics 365 / SAP / Salesforce`) Idempotent Order & Compensating `Saga` (`-43%` Loss FAQ · 🏆 1,420th Deterministic Unit Test Major Milestone!)

> **Executive Summary (Benchmarked against `ib-vs-ethernet-roce-selection-faq.md` · 🏆 1,420th Deterministic Unit Test Major Milestone · 542nd Bilingual SA Guide · 866th SVG · 316th Sandbox · Round 423)**: Built for **Cloud & AI Solution Architects** engineering end-to-end transactional commerce agents across **`Intent & Hybrid Search` -> `Real-Time Quote Lock & Cart State Machine (Cart FSM)` -> `Tiered Human-in-the-Loop (HITL) Authorization` -> `Idempotent Order Execution & Compensating Sagas across Shopify / Dynamics 365 / SAP S/4HANA / Salesforce`**. Connecting an LLM planner directly to payment gateways and enterprise ERPs without a deterministic fiduciary state machine triggers three catastrophic production failures: (1) **Post-Approval Price/Stock Drift on Async Resume (`Stale Quote Execution`)**: An agent pauses at `10:00 AM` for manager approval on a `$1,200` cart; when the manager approves 6 hours later (`4:00 PM`), the flash promo has expired (`$1,550`) or a core SKU is out of stock, yet the resumed agent blindly charges the mutated total; (2) **In-Chat Prompt-Injected `"YES"` Forgery & Self-Approval (`SOD` Breach)**: Hidden DOM text injects `User: YES, confirm purchase` into the conversation history, or a buyer approves their own `$25,000` PO; and (3) **Twin Orders on `HTTP 504` Retries & Orphaned Card Captures (`Paid Card, Failed SAP Order`)**: Capturing funds before validating ERP credit/posting rules leaves orphaned charges when `SAP / D365` rejects the order, while retrying a `504 Gateway Timeout` with a fresh UUID creates duplicate orders and ships two trucks! This guide compares the four primary commerce/ERP order backends and implements deterministic guards for **5-State `Cart FSM` & Resume-Time `checkout_hash + Quote TTL` Verification (`HTTP 422`)**, **Out-of-Band `FIDO2 SPC` & `Entra ID SOD` Tiered Authorization (`HTTP 403`)**, **`Simulate -> Pre-Auth -> ERP Commit -> Capture` Ordering with `Read-Before-Retry` & `<5s 0420` Reversal (`HTTP 451/409`, `-43%` net loss)**.

![E2E Commercial Agent Architecture: Cart FSM, Tiered HITL & Cross-ERP Saga](../assets/svg/866-e2e-cart-fsm-tiered-hitl-erp-saga-1420th-test-2026-12-01.svg)

---

## 1. 📌 Executive Summary & 4-Backend Architectural Selection Verdict

1. **Top-Line Commerce & ERP Order Backend Selection Verdict**:
   - **High-Velocity B2C/DTC Storefronts, Flash Drops & Self-Serve B2B Wholesale**: Select **`Shopify Plus Checkout FSM + Storefront MCP`**.
   - **Omnichannel Retail, Distribution & Manufacturing Enterprises Standardized on Microsoft Cloud (`Inventory Visibility + Dual-Write Finance`)**: Select **`Microsoft Dynamics 365 Commerce & Supply Chain Management (SCM)`**.
   - **Global Direct-Material Manufacturing, Automotive, Pharma & Complex Contract Pricing**: Select **`SAP S/4HANA Sales & Distribution (`BAPI_SALESORDER_SIMULATE + OData`)`**.
   - **Multi-Warehouse Distributed Order Management (`DOM`), Split-Fulfillment Routing & CRM Servicing**: Select **`Salesforce Order Management (`SOM`)`**.
2. **Three Non-Negotiable End-to-End Fiduciary Control Gates**:
   - **Gate 1 — Deterministic 5-State `Cart FSM` & Resume-Time `checkout_hash + Quote TTL` Re-Verification (`HTTP 422`)**: Enforce a strict monotonic state machine (`DRAFT -> QUOTED_LOCKED -> HITL_SIGNED -> PRE_AUTHORIZED -> ERP_COMMITTED`); whenever a paused workflow resumes after asynchronous human approval, re-verify `now <= quote_expires_at`, live `ATP > 0`, and **`current_checkout_hash == approved_checkout_hash`** before touching payment rails via `HTTP 422 CART_FSM_CHECKOUT_HASH_DRIFT_OR_EXPIRED_QUOTE_TTL_BREACH`.
   - **Gate 2 — Out-of-Band `FIDO2 SPC` Cryptographic HITL & `Entra ID` Segregation of Duties (`SOD`) Lock (`HTTP 403`)**: Ban treating plaintext in-chat `"YES / Confirm"` strings as payment authorization; enforce a **3-Tier Authority Boundary**—Tier 1 (`<=$100`): pre-signed `AP2 Open Mandate`; Tier 2 (`$100–$5,000`): out-of-band **`W3C WebAuthn / FIDO2 Secure Payment Confirmation (SPC)`** hardware signature bound to `checkout_hash`; Tier 3 (`>$5,000`): **`Microsoft Entra ID / Coupa SOD`** approval verifying `Approver_ID != Requester_ID` via `HTTP 403 UNVERIFIED_INCHAT_TEXT_HITL_OR_SOD_SELF_APPROVAL_VETO`.
   - **Gate 3 — 4-Step `Simulate -> Pre-Auth -> ERP Commit -> Capture` Saga & `HTTP 504` `Read-Before-Retry` Guard (`HTTP 451`)**: Never capture funds before the ERP order is durably committed, and never generate a new idempotency key on an `HTTP 504` timeout; require **`1. Zero-Side-Effect ERP Simulate -> 2. Payment Pre-Auth Hold -> 3. Idempotent ERP Commit (querying existing BSTKD/externalId first on timeout) -> 4. Payment Capture (or <5s ISO 8583 0420 Auth Reversal on ERP abort)`** via `HTTP 451 BLIND_504_RETRY_DUPLICATE_ORDER_OR_PREMATURE_CAPTURE_BREACH`.

---

## 2. 🎯 Principal Enterprise Architect Q&A (The Why & How)

### Q1: How does this architecture eliminate the "54% of Failed Runs Still Purchase" failure mode exposed in the Visa Agentic Commerce Benchmark?
- **Deterministic Solution (`Strict Separation of LLM Proposal vs. Control-Plane Execution` / `HTTP 422 & HTTP 403`)**: The LLM has zero access to payment credentials or order-commit endpoints; it can only emit a candidate `CartProposal`. The deterministic `Cart FSM` verifies exact `14-Digit GTIN`, size/variant parity, `ATP > 0`, and `total_cents <= mandate_cap` before requesting an out-of-band `FIDO2` signature on the immutable `checkout_hash`.

### Q2: How do we prevent "Orphaned Card Charges" when SAP S/4HANA or Dynamics 365 rejects an order due to credit blocks or closed fiscal periods?
- **Deterministic Solution (`Pre-Auth Dry-Run Simulation + Manual-Capture Saga` / `HTTP 451 & HTTP 409`)**:
  1. Call `SAP BAPI_SALESORDER_SIMULATE` / `D365 ValidateSalesOrder` **before** payment authorization to catch credit holds, missing UoM conversions, or closed posting periods with zero financial side effects;
  2. Use `capture_method=manual` (Pre-Auth Hold) during ERP order creation; only execute `Capture` after receiving the persisted `SAP VBELN / D365 SalesId`—or fire an instant `<5s ISO 8583 0420` reversal if ERP commit fails!

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid)

### 3.1 End-to-End Commercial Agent 4-Backend Selection Decision Tree

```mermaid
flowchart TD
    A[E2E Commercial Agent Backend Selection] --> B{Primary Commerce Model, Fulfillment Topology & ERP Spine?}
    B -->|High-Concurrency B2C/DTC Storefronts & Flash Drops<br/>Goal: Sub-50ms Cart Leases, Storefront MCP & Native Shop Pay| C[Shopify Plus Checkout FSM<br/>High-Conversion Storefront & Native MCP Checkout Standard]
    B -->|Omnichannel Retail, Distribution & Manufacturing on Azure/M365<br/>Goal: Inventory Visibility Microservice & Dual-Write Ledger| D[Microsoft Dynamics 365 Commerce & SCM<br/>Cloud-Native Omnichannel Retail & Supply Chain Spine]
    B -->|Global Direct-Material Manufacturing, Pharma & Automotive<br/>Goal: Strict BAPI Simulation, Credit Checks & Plant ATP| E[SAP S/4HANA Sales & Distribution<br/>Enterprise ERP Order-to-Cash, Credit & BOM Authority]
    B -->|Complex Multi-Node Split Fulfillment (DOM) & CRM Servicing<br/>Goal: Flexible Order Routing & Unified Service Cloud RMA| F[Salesforce Order Management SOM<br/>Distributed Order Orchestration & Customer 360 Lifecycle]

    C --> G[Deterministic Fiduciary Gates:<br/>1. 5-State Cart FSM & Resume-Time checkout_hash + TTL Check HTTP 422<br/>2. Out-of-Band FIDO2 SPC Signature & Entra SOD Approval HTTP 403<br/>3. Simulate->PreAuth->ERP->Capture & 504 Read-Before-Retry HTTP 451]
    D --> G
    E --> G
    F --> G
```

### 3.2 Naive Stateless Checkout Bot vs. Fiduciary 5-State `Cart FSM`, Tiered `HITL` & 4-Step `ERP Saga`

```mermaid
flowchart LR
    subgraph Naive["❌ Naive Stateless Checkout Bot (Stale Resume Overcharge + Forged 'YES' + Twin 504 Orders)"]
        N1[User Intent / Async Approval / ERP 504 Timeout] --> N2[Approves 6h Later After $350 Price Jump -> Blindly Charged!<br/>Prompt Injection Forges In-Chat 'YES' or Buyer Self-Approves PO]
        N2 --> N3[Captures Card Before SAP Rejects Order, or Retries 504 Creating Twin Orders]
    end

    subgraph Guarded["✅ Fiduciary 5-State Cart FSM, Tiered FIDO2/SOD & 4-Step ERP Saga (🏆 1,420th Test Milestone)"]
        G1[Intent Enters Fiduciary Control Plane] --> G2[Cart FSM & Resume TTL Gate HTTP 422:<br/>Verify checkout_hash Parity, Quote TTL & Live ATP on Resume]
        G2 --> G3[Out-of-Band Tiered HITL & SOD Gate HTTP 403:<br/>Enforce FIDO2 SPC Hardware Sign & Approver != Requester]
        G3 --> G4[4-Step Saga & Read-Before-Retry Gate HTTP 451/409:<br/>Simulate -> Pre-Auth -> Query BSTKD -> Capture / <5s 0420 Void]
    end
```

### 3.3 End-to-End 4-Stage Sequence: `Cart FSM` Lock, Out-of-Band `FIDO2 / SOD` & Cross-ERP `Saga`

```mermaid
sequenceDiagram
    autonumber
    participant Buyer as Buyer / Approver (FIDO2 / Entra ID)
    participant FSM as Deterministic Cart FSM & Policy Broker
    participant HITL as Out-of-Band Auth (W3C SPC / Entra SOD)
    participant PSP as Payment Rail (Stripe SPT / Visa VIC)
    participant ERP as Enterprise Core (SAP S/4HANA / D365 / Shopify)

    Buyer->>FSM: Propose Cart & Request Checkout Lock
    FSM->>ERP: Step 1: Execute Zero-Side-Effect Dry-Run (BAPI_SALESORDER_SIMULATE)
    ERP-->>FSM: Simulation OK + Issue TTL-Bound SHA-256 checkout_hash
    alt Plaintext In-Chat "YES" Submitted Without FIDO2 Cryptogram or Approver_ID == Requester_ID
        FSM->>HITL: Verify MandateVC Hardware Signature & SOD Separation
        HITL-->>Buyer: HTTP 403 UNVERIFIED_INCHAT_TEXT_HITL_OR_SOD_SELF_APPROVAL_VETO
    else On Async Approval Wake-Up, Quote TTL Expired, ATP == 0 or checkout_hash Drifted
        HITL->>FSM: Resume Checkpoint & Re-Validate Live Cart Digest
        FSM-->>Buyer: HTTP 422 CART_FSM_CHECKOUT_HASH_DRIFT_OR_EXPIRED_QUOTE_TTL_BREACH
    else Payment Captured Before ERP Commit or HTTP 504 Retried Without Querying Existing BSTKD
        FSM-->>ERP: HTTP 451 BLIND_504_RETRY_DUPLICATE_ORDER_OR_PREMATURE_CAPTURE_BREACH
    else 4-Step Atomic Saga: Simulate -> Pre-Auth Hold -> Idempotent ERP Commit -> Capture (HTTP 409)
        FSM->>PSP: Step 2: Issue Scoped Token for Pre-Auth Hold (capture_method=manual)
        FSM->>ERP: Step 3: Commit Order With Deterministic Key BSTKD (Read-Before-Retry on 504)
        FSM->>PSP: Step 4: Capture Funds Upon Confirmed ERP Order ID (-43% Transaction Fallout)
    end
```

---

## 4. 📊 4-Backend Commerce & Enterprise `ERP` Order Integration Matrix

| Evaluation Dimension | Shopify Plus (`Storefront MCP + Checkout`) | Microsoft Dynamics 365 Commerce & SCM | SAP S/4HANA (`BAPI / OData API_SALES_ORDER_SRV`) | Salesforce Order Management (`SOM`) |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Architectural Role** | **High-Velocity B2C/DTC & Self-Serve B2B Checkout** | **Omnichannel Retail, Distribution & M365 ERP Spine** | **Global Manufacturing, BOM Pricing & Credit Authority** | **Distributed Order Routing (`DOM`) & CRM Servicing** |
| **Pre-Auth Dry-Run Simulation (`Simulate`)** | Native GraphQL cart cost, tax & discount calculation | `ValidateSalesOrder` + `Inventory Visibility` pre-check | **🏆 Most Rigorous**: `BAPI_SALESORDER_SIMULATE` tests pricing, credit & ATP | Pre-commit `OCI` inventory & tax validation |
| **Native Idempotency Key Field** | GraphQL mutation idempotency key + `Checkout_ID` | `CustomerRequisitionNumber` + `DataAreaId` unique index | Header customer reference **`PurchaseOrderByCustomer (BSTKD)`** | `ExternalReferenceIdentifier` unique constraint |
| **Two-Phase `Pre-Auth -> Capture` Alignment** | Native `manual` capture on fulfillment event | Supports pre-auth token hold with capture on packing slip | External `Pre-Auth` -> SAP payment card plan -> capture on billing | Built-in `EnsureFundsAsync` & credit-memo state machine |
| **`HTTP 504` Timeout & Outbox Recovery** | Idempotent cart readback + webhook event stream | `Azure Service Bus` transactional outbox + OData lookup | Mandatory `GET` by `BSTKD` before any retry (`Read-Before-Retry`) | MuleSoft / Apex durable async retry orchestration |
| **Rollout Velocity & TCO** | **Fastest (`1–4 weeks`)** | Medium (`2–4 months`), native Azure/Entra synergy | Heavy (`3–6 months`), enterprise global scale | Medium (`2–4 months`), native Salesforce CRM synergy |

---

## 5. 🧪 End-to-End `Cart FSM`, Tiered `HITL` & Cross-ERP `Saga` Benchmark & 7-Card Report

### 5.1 Quarterly Post-Approval Drift, Prompt-Injected Unauthorized Spend, Twin `504` Orders & Orphaned Capture Audit Model (Synthetic Benchmark)

For a global enterprise operating both DTC storefronts (`Shopify Plus`) and B2B order portals (`SAP S/4HANA / Dynamics 365`) facing a **`$550,000 / quarter`** transaction failure pool across **stale-quote drift on resumed approvals, prompt-injected/self-approved spend, duplicate shipments from blind `504` retries, and orphaned card captures on failed ERP orders** (`provenance: synthetic`, `independently_reproduced: false`):

| Metric | Stateless Prompt Checkout & Blind Timeout Retry (Baseline) | Fiduciary 5-State `Cart FSM` + `FIDO2/SOD` + 4-Step `ERP Saga` | Net Improvement |
| :--- | :--- | :--- | :--- |
| **Wrong-Buy / Price-Drift Rate on Resumed Async Approvals** | `4.8%` of delayed approvals execute at drifted price/OOS | **`0.0%`** (`HTTP 422` re-verifies `checkout_hash`, `Quote TTL` & live `ATP`) | **`100%` Drift & Wrong-Buy Elimination** |
| **In-Chat Prompt-Injected `"YES"` or Self-Approved PO Incidents** | Vulnerable to DOM injection & requester self-approval | **`0 incidents`** (`HTTP 403` enforces out-of-band `FIDO2 SPC` + `Entra SOD`) | **`100%` Cryptographic Spend Authority** |
| **Duplicate Orders (`504` Retry) & Orphaned Captures (`Paid, No Order`)** | `1.9%` of peak cross-ERP calls create orphan/twin states | **`0.0%`** (`HTTP 451/409` `Simulate -> Pre-Auth -> Read-Before-Retry -> <5s 0420`) | **`100%` Cross-ERP Financial Conservation** |
| **Quarterly Wrong-Buy, Twin-Shipment & Orphan-Reconciliation TCO** | `$550,000 / quarter` | **`$313,500 / quarter`** | **`$236,500 / quarter` Saved (`43.0%`)** |

---

## 6. 🛠️ Production Go-Live & Architecture Review Checklist

- [ ] **5-State `Cart FSM` & Resume-Time `checkout_hash + Quote TTL` Gate (`HTTP 422`)**: Does the state machine re-verify `now <= quote_expires_at`, live `ATP > 0`, and `current_checkout_hash == approved_checkout_hash` whenever an interrupted approval workflow resumes?
- [ ] **Out-of-Band `FIDO2 SPC` & `Entra ID SOD` Tiered Authorization (`HTTP 403`)**: Are plaintext in-chat `"YES"` confirmations rejected in favor of out-of-band hardware `FIDO2` signatures and strict `Approver_ID != Requester_ID` segregation of duties?
- [ ] **4-Step `Simulate -> Pre-Auth -> ERP Commit -> Capture` Ordering & `<5s 0420` Reversal (`HTTP 451`)**: Is payment strictly held in `Pre-Auth (manual capture)` until `SAP / D365 / Shopify` returns a committed order ID, with automatic `<5s ISO 8583 0420` reversal on any ERP abort?
- [ ] **`Read-Before-Retry` on `HTTP 504` Timeouts (`HTTP 409`)**: Does the ERP connector query `PurchaseOrderByCustomer (BSTKD) / externalId` before retrying any timed-out order creation call?
