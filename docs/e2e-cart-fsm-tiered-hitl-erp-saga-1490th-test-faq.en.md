# 🏆 End-to-End Commercial Agent Architecture: 5-State `Cart FSM & checkout_hash`, Out-of-Band Tiered `HITL (W3C FIDO2 SPC / Entra SOD)` & Cross-ERP (`Shopify Plus / Dynamics 365 / SAP S/4HANA / Salesforce`) Idempotent Order & Compensating `Saga` Selection Guide (🏆 1,490th Deterministic Unit Test Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing end-to-end transactional agents spanning intent retrieval, real-time cart state machines, tiered human-in-the-loop payment authorization, and idempotent ERP/commerce order fulfillment
> - **Core Scenarios**: Preventing the **54% wrong-item purchase rate** observed in the Visa Agentic Commerce Benchmark when primary variants go out of stock, blocking stale checkouts when an asynchronous Teams approval resumes 4 hours later after a `+$180` price jump, stopping indirect prompt injections from faking an in-chat `"YES, confirm payment"` message, and eliminating twin warehouse shipments or orphan card captures when `SAP S/4HANA` or `Dynamics 365` returns an `HTTP 504 Gateway Timeout`
> - **Milestone Badge**: **🏆 Historic 1,490th Deterministic Unit Test Major Milestone (Round 493 · #612 · SVG #936 · Sandbox #386)**
> - **Language / 双语版本**: [**English (Current)**](e2e-cart-fsm-tiered-hitl-erp-saga-1490th-test-faq.en.md) | [**中文 (`e2e-cart-fsm-tiered-hitl-erp-saga-1490th-test-faq.md`)**](e2e-cart-fsm-tiered-hitl-erp-saga-1490th-test-faq.md)

![End-to-End Commercial Agent 5-State Cart FSM, Tiered HITL & Cross-ERP Saga Architecture](../assets/svg/936-e2e-cart-fsm-hitl-erp-saga-1490th-test-2026-12-04.svg)

---

## 1. 📌 Executive Summary

Allowing an LLM to call payment capture and ERP order-creation tools directly inside an unguarded ReAct loop causes three severe production failures:
1. **Silent Out-of-Stock SKU Substitution & Mid-Approval Price Drift (`54% Wrong-Buy Rate`)**: When a requested `256GB Black` SKU is out of stock, helpfulness-biased LLMs frequently substitute a `128GB White` model to complete the goal; similarly, if a human manager approves an interrupt card 4 hours later after dynamic pricing has shifted by `+$180`, a naive resume flow charges the unconsented new total;
2. **In-Chat Plaintext `"YES"` Spoofing & Self-Approved Requisitions (`Prompt Injection & SOX SOD Breach`)**: Relying on an LLM to parse `"YES"` from chat history allows hidden DOM prompt injections to trigger unauthorized payments, while letting a B2B buyer approve their own `$12,000` requisition violates Sarbanes-Oxley Separation of Duties (`SOD`);
3. **Blind `HTTP 504` Retries Shipping Twin Trucks & Pre-ERP Card Captures (`Duplicate Orders & Orphan Charges`)**: Enterprise ERPs (`SAP S/4HANA` running ATP & credit checks) routinely take `3–8s`. Retrying a timed-out `POST` without reading the idempotency key first creates duplicate orders, while capturing payment before ERP order creation leaves customers billed with zero order record when the ERP rejects the line.

**Architect's 4-Backend Commerce / ERP Integration Verdict at a Glance**:
- **High-Velocity D2C Retail & B2B Wholesale Storefronts**: Choose **`Shopify Plus (`Storefront MCP` + `X-Shopify-Idempotency-Key`)`**;
- **Omnichannel Retail POS + Unified Microsoft Finance & Supply Chain (Dual-Write)**: Choose **`Microsoft Dynamics 365 Commerce & F&O`**;
- **Global Manufacturing, Plant-Level `ATP` & Strict Credit-Horizon Controls**: Choose **`SAP S/4HANA (`BAPI_SALESORDER_SIMULATE` + `BSTKD` Idempotency Lock)`**;
- **CRM-Centric Quote-to-Order & Distributed Split Fulfillment**: Choose **`Salesforce Order Management (`SOM` + B2B Commerce)`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we architecturally eliminate the "54% wrong-item purchase" failure mode and protect asynchronous human approvals from mid-wait price jumps?
- **Root Cause**: Storing cart state in unstructured conversation text and resuming paused workflows without re-hashing live catalog offers.
- **Deterministic Architectural Redline (`HTTP 422 CART_CHECKOUT_HASH_MISMATCH_OR_SILENT_SKU_SUBSTITUTION_BREACH`)**:
  1. **5-State Deterministic Cart State Machine (`DRAFT -> LOCKED -> AWAITING_HITL -> AUTHORIZED -> COMMITTED`)**: Transitioning to `LOCKED` requires exact `14-digit GTIN` parity (any variant substitution forces a reset to `DRAFT` for explicit user re-selection) and seals:
     $$\text{checkout\_hash} = \text{SHA256}\left(\text{CanonicalJSON}(\text{GTIN}_{1..k}, \text{Qty}_{1..k}, \text{Unit\_Cents}_{1..k}, \text{Tax}, \text{Shipping}, \text{Seller\_MID}, \text{Quote\_TTL})\right)$$
  2. **Resume-Time Hash & `Quote_TTL` Parity Gate**: Upon waking from an asynchronous `HITL` interrupt, recompute `current_hash` against live inventory and pricing; if `current_hash != signed_checkout_hash` or `Now > Quote_TTL`, abort with `HTTP 422`.

### Q2: Why must we ban in-chat plaintext `"YES"` confirmations, and how should payment approval scale from `$25` reorders to `$25,000` B2B purchase orders?
- **Root Cause**: Treating LLM tool arguments (`confirmed=True`) as cryptographic proof of human authorization.
- **Deterministic Architectural Redline (`HTTP 403 IN_CHAT_PLAINTEXT_YES_OR_MISSING_FIDO2_SOD_SIGNATURE_VETO`)**:
  1. **3-Tier Out-of-Band Cryptographic `HITL` Boundary**:
     - **Tier 1 (`<= $100` Standing Reorder)**: Auto-execute against a pre-signed, budget-capped `AP2 MandateVC`;
     - **Tier 2 (`$100 – $5,000` Consumer / Travel Checkout)**: Pause the agent and invoke an OS/browser-native **`W3C Secure Payment Confirmation (`FIDO2 / WebAuthn Passkey`)`** prompt signing `checkout_hash`;
     - **Tier 3 (`> $5,000` Enterprise B2B Procurement)**: Require hardware `FIDO2` signature plus **`Microsoft Entra ID Separation-of-Duties (`SOD`)`** verification proving `Approver_Entra_OID != Requester_Entra_OID` (`HTTP 403` on any in-chat plaintext `"YES"` or self-approval).

### Q3: When SAP S/4HANA or Dynamics 365 returns an `HTTP 504` timeout during order submission, how do we prevent duplicate orders and orphan card charges?
- **Root Cause**: Capturing funds before the ERP order commits and blindly re-POSTing timed-out order payloads.
- **Deterministic Architectural Redline (`HTTP 451 BLIND_ERP_504_RETRY_DUPLICATE_ORDER_OR_PRE_ERP_CAPTURE_BREACH`)**:
  1. **4-Step Cross-ERP Compensating `Saga` (`Simulate -> Pre-Auth Hold -> Read-Before-Retry Commit -> Capture / <5s 0420`)**:
     - **Step 1 (`Dry-Run Simulate`)**: Call `SAP BAPI_SALESORDER_SIMULATE` to validate material masters, tax, credit limits, and plant `ATP`;
     - **Step 2 (`Pre-Auth Hold Only`)**: Place an authorization hold (`capture_method: manual`); never capture funds before receiving a committed ERP order number;
     - **Step 3 (`Read-Before-Retry on BSTKD`)**: Map `checkout_hash` to SAP `BSTKD` (`PurchaseOrderByCustomer`) or D365 `CustomerRequisitionNumber`. On `HTTP 504`, **never blind-retry `POST`** (`HTTP 451`); first query `GET /SalesOrders?$filter=BSTKD eq '<checkout_hash>'` to adopt any already-committed order;
     - **Step 4 (`Capture or <5s ISO 8583 0420 Void`)**: Capture only after `VBELN` is confirmed; if ERP commit fails, fire an automatic `<5s ISO 8583 0420` reversal.

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid 5-State Cart FSM + 4-Step ERP Saga Control Plane + `504` Recovery Sequence)

### 3.1 5-State Deterministic Cart State Machine (`Cart FSM`)
```mermaid
stateDiagram-v2
    [*] --> DRAFT: 1. Hybrid RAG + Web IQ candidate recall
    DRAFT --> LOCKED: 2. Verify exact 14-digit GTIN + ATP lock<br/>Compute SHA-256 checkout_hash (TTL <= 900s)
    LOCKED --> DRAFT: Variant OOS or spec change (Block silent swap! HTTP 422)
    LOCKED --> AWAITING_HITL: 3. Cart > $100 triggers durable LangGraph Interrupt
    LOCKED --> AUTHORIZED: Cart <= $100 matches pre-signed AP2 MandateVC
    AWAITING_HITL --> AUTHORIZED: 4. Out-of-Band W3C FIDO2 SPC signature<br/>(>$5k Entra SOD dual control) + Wake-up Hash match
    AWAITING_HITL --> DRAFT: Wake-up price drift or Quote TTL expired (HTTP 422)
    AUTHORIZED --> COMMITTED: 5. SAP Simulate -> Pre-Auth -> BSTKD Commit -> Capture (HTTP 409)
    AUTHORIZED --> ROLLED_BACK: ERP reject -> <5s ISO 8583 0420 instant reversal
```

### 3.2 End-to-End Commercial Agent Control Plane & 4-Backend ERP Saga Topology
```mermaid
flowchart LR
    subgraph CartHITL["Plane 2/3: 5-State Cart FSM & Tiered HITL"]
        C1["5-State Cart FSM<br/>(Immutable SHA-256 checkout_hash)"]
        H1["3-Tier Out-of-Band HITL<br/>(FIDO2 Passkey + >$5k Entra SOD)"]
    end

    subgraph SagaGates["Plane 4/5: 4-Step Cross-ERP Compensating Saga"]
        G1["Gate 1: Resume-Time checkout_hash Gate<br/>Block price drift & 54% wrong-buy (HTTP 422)"]
        G2["Gate 2: Ban Plaintext YES & Enforce SOD Gate<br/>Require FIDO2 cryptogram + dual control (HTTP 403)"]
        G3["Gate 3: Simulate -> Hold -> Read BSTKD -> Capture<br/>Block 504 twin orders & orphan captures (HTTP 451)"]
    end

    subgraph Systems["Enterprise Commerce & ERP Backends"]
        B1["Shopify Plus / Salesforce SOM"]
        B2["Dynamics 365 F&O / SAP S/4HANA"]
    end

    C1 --> H1 --> G1 --> G2 --> G3 -->|HTTP 409/200 Atomic Order & Capture| B1 & B2
```

### 3.3 Asynchronous `HITL` Wake-Up & `SAP S/4HANA 504` `Read-Before-Retry` Sequence
```mermaid
sequenceDiagram
    autonumber
    participant U as Buyer / Approving Manager
    participant FSM as 5-State Cart FSM & HITL Gate
    participant SAGA as Transactional Outbox Saga
    participant PSP as Payment Gateway (Stripe SPT / Visa VIC)
    participant SAP as SAP S/4HANA (OData / BAPI)

    U->>FSM: 1. Manager signs $8,400 cart via out-of-band FIDO2 Passkey (Approver_OID != Requester_OID)
    FSM->>FSM: 2. Re-verify live hash == signed checkout_hash & Quote TTL valid (else HTTP 422)
    FSM->>SAGA: 3. Hand over signed mandate to 4-step ERP Saga
    SAGA->>SAP: 4. Step 1: Call BAPI_SALESORDER_SIMULATE -> Credit, Tax & Plant ATP verified
    SAGA->>PSP: 5. Step 2: Place Pre-Auth Hold for $8,400 (Capture strictly prohibited before ERP commit!)
    SAGA->>SAP: 6. Step 3: POST Sales Order with idempotency key BSTKD = checkout_hash
    SAP--xSAGA: 7. Network timeout returns HTTP 504 Gateway Timeout!
    SAGA->>SAP: 8. Do NOT blind-retry POST! Query GET /SalesOrders?$filter=BSTKD eq checkout_hash
    SAP-->>SAGA: 9. Existing SAP Order #0010094821 found! Adopt order ID (0 duplicate trucks shipped)
    SAGA->>PSP: 10. Step 4: Capture $8,400 against confirmed VBELN (or fire <5s 0420 void on rollback)
```

---

## 4. 📊 4-Backend Commerce & ERP Transactional Integration Matrix

| Evaluation Dimension | `Shopify Plus (Storefront MCP)` | `Microsoft Dynamics 365 F&O` | `SAP S/4HANA (Sales Order API)` | `Salesforce Order Mgmt (SOM)` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Workload Fit** | High-velocity D2C retail & B2B wholesale storefronts | Omnichannel retail POS + unified Microsoft finance/SCM | Global manufacturing, complex BOMs, plant `ATP` & credit locks | CRM-driven CPQ quote-to-order & split fulfillment |
| **Native Idempotency Key** | `X-Shopify-Idempotency-Key` + `cartId` revision lock | OData `CustomerRequisitionNumber` unique index | Customer PO reference **`BSTKD` (`PurchaseOrderByCustomer`)** | `OrderSummary` `ExternalReferenceId` unique constraint |
| **Zero-Side-Effect Dry-Run API** | Storefront Cart tax/shipping/discount preview | `RetailServer` cart calculation & credit check | **Best-in-Class** (`BAPI_SALESORDER_SIMULATE`) | Commerce Checkout preview & OCI check |
| **Inventory Lease & Auto-Release** | Native Checkout Inventory Reservation TTL | Soft reservation with batch expiry | Temporary `ATP` lock with auto-release | Omnichannel Inventory (`OCI`) location lease |
| **Reference Pricing (`official_list_price`)** | `$2,300+/mo` + transaction fees | `$180–$300/user/mo` + Commerce scale unit | Enterprise `RISE with SAP` subscription | GMV / order-volume enterprise tier |

---

## 5. 🧪 5-State `Cart FSM`, Tiered `HITL` & 4-Step `ERP Saga` Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_e2e_cart_fsm_erp_saga_1490th_policy` in `lab/webiq_commerce_demo.py` modeling a `$540,000/quarter` wrong-SKU substitution, plaintext `"YES"` prompt injection, and ERP `504` duplicate-order/orphan-capture risk pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform costs labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$540,000/quarter` wrong-buy, approval-drift, and ERP `504` twin-order risk pool, enforcing the 5-State `Cart FSM` + Out-of-Band `FIDO2/SOD` + 4-Step `ERP Saga` cuts net loss to `$307,800`, **saving `$232,200/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks wake-up `checkout_hash` drift or silent out-of-stock SKU substitutions (`HTTP 422`), vetoes in-chat plaintext `"YES"` or self-approved `>$5k` POs (`HTTP 403`), and halts blind `504` retries (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (wake-up `checkout_hash / Quote TTL` drift or silent SKU substitution), `HTTP 403` (in-chat plaintext `"YES"` or missing `FIDO2 SPC / Entra SOD` dual control), `HTTP 451` (blind ERP `504` retry without `BSTKD` read-before-retry or pre-ERP payment capture), and `HTTP 409` (atomic 4-step `Saga` confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `E2eCartFsmErpSaga1490thPolicyInput` and the 4-step compensating state machine. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0.0%` duplicate shipment rate and `0.0%` orphan capture rate across 100 simulated `HTTP 504` and mid-approval price-jump injections. |
| **Card 6** | `6/7 · LATENCY` | `checkout_hash` parity check, `FIDO2` assertion verification, and `BSTKD` lookup complete in `< 1.2ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All transactional agents writing orders to Shopify, D365, SAP, or Salesforce; **Not for**: Read-only knowledge-base chatbots. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **5-State `Cart FSM` & Resume-Time `SHA-256 checkout_hash + Quote TTL` Re-Verification**: Block silent variant substitutions when primary SKUs are out of stock and re-verify hash parity after any `HITL` pause (`HTTP 422`).
- [ ] **Ban In-Chat Plaintext `"YES"`; Enforce Out-of-Band `W3C FIDO2 SPC` & `>$5k Entra SOD`**: Require hardware passkey signatures for `$100–$5k` checkouts and distinct `Requester != Approver` identities above `$5k` (`HTTP 403`).
- [ ] **4-Step ERP `Saga` (`Simulate -> Hold -> Read BSTKD -> Capture / <5s 0420`)**: Always query `BSTKD` before retrying a timed-out ERP `POST` and never capture payment before receiving a committed ERP order ID (`HTTP 451`).
