# 🏆 Historic 650th Bilingual SA Decision Guide Milestone: End-to-End Commercial Agent Architecture — 5-State `Cart FSM & checkout_hash`, Out-of-Band Tiered `HITL (W3C FIDO2 SPC)` & Cross-ERP (`Shopify Plus` vs. `Dynamics 365` vs. `SAP S/4HANA` vs. `Salesforce`) Idempotent Order & Compensating `Saga` Guide (🏆 Historic 650th Bilingual Guide Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing end-to-end transactional commercial agents—spanning intent discovery, real-time price/stock locking, tiered human approval, and idempotent ERP order settlement
> - **Core Scenario**: Industry benchmarks (such as the Visa Agentic Commerce Benchmark) show that unguarded LLM shopping agents exhibit up to a **`54%` wrong-purchase rate** when a target size stocks out or a flash sale expires—silently substituting `Size L` for `Size M` or checking out at a `$250` higher price; a procurement director approves a pending requisition 4 hours later after the supplier quote has already expired; an indirect prompt injection fabricates a chat message saying `"YES, approve $18,000 wire"` inside the conversation history; and when `SAP S/4HANA BAPI_SALESORDER_CREATEFROMDAT2` hits a `5-second` gateway timeout, a naive retry loop blindly sends a second `POST`, dispatching two trucks of inventory and double-charging the buyer's card
> - **Milestone Badge**: **🏆 Historic 650th Bilingual SA Decision Guide Major Milestone (Round 531 · #650 · SVG #974 · Sandbox #424 · Test #1,528)**
> - **Bilingual Edition**: [**English (Current)**](e2e-cart-fsm-tiered-hitl-erp-saga-650th-guide-faq.en.md) | [**中文版 (`e2e-cart-fsm-tiered-hitl-erp-saga-650th-guide-faq.md`)**](e2e-cart-fsm-tiered-hitl-erp-saga-650th-guide-faq.md)

![End-to-End Commercial Agent 5-State Cart FSM, Tiered HITL & Cross-ERP Saga Architecture](../assets/svg/974-e2e-cart-fsm-tiered-hitl-erp-saga-650th-guide-2026-12-06.svg)

---

## 1. 📌 Executive Summary

For enterprises and consumers to trust an AI agent with real purchasing authority, the architecture must deterministically guarantee **zero wrong-variant substitutions, zero wait-state price surprises, zero spoofed chat approvals, and zero duplicate ERP orders or orphan card charges**. Solution Architects must surround the non-deterministic LLM planner with a deterministic 3-layer transactional spine:
1. **5-State Cart State Machine (`DISCOVERY -> VALIDATED_QUOTE -> AWAITING_HITL -> AUTHORIZED_HOLD -> SETTLED_OR_COMPENSATED`) + Wake-Up `SHA-256 checkout_hash` Re-Verification**: Strictly forbid the LLM from substituting an out-of-stock size or SKU (`0%` silent substitution vs. the `54%` unguarded failure rate)! Upon entering `VALIDATED_QUOTE`, compute an immutable **`SHA-256 checkout_hash`** over **`(14-Digit GTIN, Variant_Size, Quantity, Net_Price_Cents, Tax_Cents, Shipping_Cents, Seller_MID, Quote_TTL)`**; when an asynchronous `AWAITING_HITL` workflow resumes hours later upon human approval, recompute the live cart hash before touching payment rails—aborting immediately if price drifted by `$0.01`, stock dropped to zero, or `Quote_TTL` expired (blocking violations with `HTTP 422`);
2. **Total Ban on In-Chat Plaintext `"YES"` Approvals: Tiered Out-of-Band `W3C FIDO2 SPC` Hardware Signing & `>$5,000 Entra ID SOD` Dual Control**: Plaintext chat confirmations can be forged by indirect prompt injection; enforce a 3-tier authorization boundary: **Tier 1 (`<= $200` within pre-signed policy)** executes via `CIT-to-MIT` scoped token; **Tier 2 (`$200–$5,000`)** requires an out-of-band host surface (`A2UI / Teams Adaptive Card`) signed by a hardware **`W3C FIDO2 Secure Payment Confirmation (Passkey)`** assertion bound to `checkout_hash`; **Tier 3 (`> $5,000` B2B spend)** additionally enforces Segregation of Duties (**`Entra ID Approver_OID != Requester_OID`**, blocking violations with `HTTP 403`);
3. **4-Step Cross-ERP Compensating `Saga` (`Simulate -> Pre-Auth Hold -> Read-Before-Retry BSTKD -> Capture / <5s 0420`)**: Never capture funds before confirming ERP order creation, and never blindly re-`POST` after an `HTTP 504` timeout! Execute: **① ERP Order Simulation (`SAP BAPI_SALESORDER_SIMULATE`) to verify live `ATP` and credit limit → ② Payment `Pre-Auth Hold` → ③ Idempotent ERP Order Creation carrying `Idempotency_Key = SHA256(Session_ID + Cart_Version)` in `VBAK-BSTKD` (on `HTTP 504`, query `BSTKD` first—reusing the existing order if present, or firing an `<5s ISO 8583 0420` payment reversal if failed) → ④ Final Payment `Capture` only after receiving the committed ERP order ID** (blocking violations with `HTTP 451`).

**Architect's 4-Backend Commerce & ERP Transaction Spine Selection Summary**:
- **High-velocity D2C retail & agile B2B wholesale requiring sub-second inventory holds & turnkey MCP primitives**: Choose **`Shopify Plus + Storefront / Checkout MCP`**;
- **Omnichannel retail + finance/supply-chain unification with native `M365 Teams` approval cards**: Choose **`Microsoft Dynamics 365 Commerce & F&O (Dual-Write)`**;
- **Global manufacturing, multi-plant `aATP` scheduling & strict credit management**: Choose **`SAP S/4HANA + Azure AI Foundry LangGraph Saga`**;
- **Complex B2B subscriptions, multi-year `CPQ` ramp deals & asset lifecycle management**: Choose **`Salesforce Revenue Cloud + MuleSoft Transactional Outbox`**.

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: A buyer selects a `$1,299` laptop at 10:00 AM and routes it for manager approval; when the manager clicks "Approve" at 03:00 PM, the flash sale has ended (`$1,499`) or the `16GB` model is out of stock—how do we stop the agent from silently buying the wrong spec or overpaying?
- **Root Cause**: The workflow treated the 10:00 AM quote as still valid at 03:00 PM without re-verifying live price, stock, or `checkout_hash` upon wake-up.
- **Deterministic Architectural Redline (`HTTP 422 CHECKOUT_HASH_MISMATCH_OR_QUOTE_TTL_EXPIRED_AT_RESUME`)**:
  1. **Wake-Up `SHA-256 checkout_hash` & `Quote_TTL` Re-Verification**: Re-verify `Live_Checkout_Hash == Signed_Mandate_Hash` and `Now <= Quote_TTL` at the exact millisecond `AWAITING_HITL` resumes (`HTTP 422`).

### Q2: Why is asking the user to type `"YES, confirm purchase"` in the chat window a critical security vulnerability?
- **Root Cause**: Indirect prompt injection inside scraped product descriptions or emails can inject a synthetic `user: "YES, confirm purchase"` turn into the conversation context.
- **Deterministic Architectural Redline (`HTTP 403 IN_CHAT_PLAINTEXT_YES_OR_ENTRA_SOD_SELF_APPROVAL_VETO`)**:
  1. **Out-of-Band `W3C FIDO2 SPC` & `>$5k Entra SOD`**: Require a hardware-backed `FIDO2` signature over `checkout_hash` for `>$200` and `Approver_OID != Buyer_OID` for `>$5,000` (`HTTP 403`).

### Q3: When `SAP BAPI_SALESORDER_CREATEFROMDAT2` timed out at 5 seconds (`HTTP 504`), our retry policy sent the request twice—creating duplicate orders and shipping two trucks of goods. How do we make ERP order creation 100% idempotent?
- **Root Cause**: `HTTP 504` means unknown commit outcome; retrying a non-idempotent `POST` without reading the customer PO reference (`VBAK-BSTKD`) creates duplicate ERP documents.
- **Deterministic Architectural Redline (`HTTP 451 BLIND_ERP_POST_RETRY_WITHOUT_BSTKD_READ_OR_MISSING_SUB5S_0420`)**:
  1. **Mandatory `BSTKD` Read-Before-Retry & `<5s 0420` Saga Rollback**: Always query `VBAK-BSTKD == Idempotency_Key` before retrying after a `504`, and fire an `<5s ISO 8583 0420` pre-auth reversal if ERP order creation permanently aborts (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Decision Tree + 5-State `Cart FSM & Saga` + Sequence)

### 3.1 4-Backend Commerce & ERP Transaction Spine Selection Decision Tree
```mermaid
flowchart TD
    A[End-to-End Commercial Agent Backend & ERP Selection] --> B{Core Business Model, Inventory Complexity & ERP Stack?}
    B -->|High-Velocity D2C Storefront & Agile B2B Wholesale<br/>Requires sub-second cart locks & native Checkout MCP| C["Shopify Plus + Storefront / Checkout MCP<br/>(Native Cart Token + Atomic Inventory Lease)"]
    B -->|Omnichannel Retail + Unified Finance & Supply Chain<br/>Standardized on M365 Teams HITL & Entra ID| D["Microsoft Dynamics 365 Commerce & F&O<br/>(Dual-Write Sync + Native Entra SOD Approvals)"]
    B -->|Global Manufacturing, Multi-Plant ATP & Credit Control<br/>Requires BAPI 504 anti-duplication & durable Sagas| E["SAP S/4HANA + Azure AI Foundry LangGraph<br/>(BAPI_SALESORDER_SIMULATE + BSTKD Lock + Outbox Saga)"]
    B -->|Complex B2B Subscriptions & Multi-Year CPQ Ramp Deals<br/>Requires CRM Quote-to-Cash asset lifecycle sync| F["Salesforce Revenue Cloud + MuleSoft<br/>(Quote-to-Cash State Machine + Transactional Outbox)"]
```

### 3.2 End-to-End 5-State `Cart FSM`, Out-of-Band `FIDO2 HITL` & 4-Step `ERP Saga` Architecture
```mermaid
flowchart LR
    subgraph States["5-State Cart State Machine (Cart FSM)"]
        S1["1. DISCOVERY -> 2. VALIDATED_QUOTE (Pin checkout_hash)"]
        S2["3. AWAITING_HITL -> 4. AUTHORIZED_HOLD -> 5. SETTLED"]
    end

    subgraph ControlPlane["Deterministic Cart FSM & Cross-ERP Saga Control Plane"]
        G1["Gate 1: Wake-Up checkout_hash & TTL Gate<br/>Block wait-state price jump & 54% wrong-buy (HTTP 422)"]
        G2["Gate 2: Out-of-Band FIDO2 SPC & >$5k SOD Gate<br/>Ban in-chat YES + enforce dual control (HTTP 403)"]
        G3["Gate 3: BSTKD Read-Before-Retry & <5s 0420 Gate<br/>Prevent SAP 504 twin orders & orphan holds (HTTP 451)"]
    end

    subgraph ERPOutcome["100% Order-Payment Conservation"]
        E1[0 Wrong-Spec Buys + 0 Twin Orders/Double Charges + -44% Loss]
    end

    S1 --> G1
    S2 --> G2 --> G3
    G1 & G3 -->|HTTP 409/200 Historic 650th-Guide Seal| E1
```

### 3.3 Wake-Up `checkout_hash` Verification, Out-of-Band `FIDO2` Signing & 4-Step `SAP + Stripe` Saga Sequence
```mermaid
sequenceDiagram
    autonumber
    participant BUY as Buyer / Approver (FIDO2 Passkey)
    participant FSM as 5-State Cart FSM & LangGraph Saga
    participant PSP as Payment Gateway (Stripe SPT / Visa VIC)
    participant SAP as Enterprise ERP (SAP S/4HANA)

    BUY->>FSM: 1. Build VALIDATED_QUOTE and lock SHA-256 checkout_hash + Quote_TTL
    Note over BUY,FSM: 2. AWAITING_HITL: Approver signs checkout_hash via Out-of-Band FIDO2 SPC + Entra SOD (anti-HTTP 403)
    FSM->>FSM: 3. On wake-up, recompute live checkout_hash & verify TTL + exact variant ATP (anti-HTTP 422)
    FSM->>SAP: 4. Saga Step 1: Call BAPI_SALESORDER_SIMULATE to verify ATP & credit limit
    FSM->>PSP: 5. Saga Step 2: Place Pre-Auth Hold (do not capture yet)
    FSM->>SAP: 6. Saga Step 3: Write order with Idempotency_Key in VBAK-BSTKD (read BSTKD on 504; fire <5s 0420 on abort; anti-HTTP 451)
    FSM->>PSP: 7. Saga Step 4: Execute final Capture only after receiving committed SAP VBELN (HTTP 409)
```

---

## 4. 📊 4-Backend Commerce & ERP Transaction Spine Comparison Matrix

| Evaluation Dimension | `Shopify Plus + Storefront MCP` | `Dynamics 365 Commerce & F&O` | `SAP S/4HANA + Foundry LangGraph` | `Salesforce Revenue Cloud + MuleSoft` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Commercial Sweet Spot** | High-velocity D2C retail, flash drops & agile B2B wholesale | Omnichannel store/web retail & M365 enterprise procurement | Global manufacturing, multi-plant `aATP` & credit control | Complex B2B `CPQ` ramp deals & subscription billing |
| **Quote Lock & Inventory Reservation** | **Best-in-Class** (native Cart/Checkout tokens & edge inventory leases) | **Very Strong** (`Inventory Visibility` microservice sub-second holds) | Strong (requires pre-flight `BAPI_SALESORDER_SIMULATE` / `aATP`) | Strong on contract pricing; physical stock delegates to ERP |
| **Timeout Idempotency (`Anti-Duplicate`)** | **Native** (GraphQL mutation idempotency keys & Checkout IDs) | **Very Strong** (Dataverse / F&O Dual-Write transaction tokens) | Enforced via unique index on `VBAK-BSTKD` + read-before-retry | Enforced via MuleSoft Object Store idempotency keys |
| **Tiered `HITL` & `SOD` Governance** | Optimized for consumer `FIDO2 / Shop Pay` confirmation | **Best-in-Class** (native `Entra ID`, Teams cards & finance `SOD`) | Strong (pairs SAP GRC with external Foundry `FIDO2` gate) | **Very Strong** (native Advanced Approvals deal-desk chains) |
| **Official Reference Pricing (`official_list_price`)** | `$2,300+/month` platform fee + processing MDR | Per-user seat license (`$180–$210/user/mo`) + Azure compute | SAP core license + Digital Access doc tier + Foundry compute | Revenue Cloud seat license + MuleSoft vCore subscription |

---

## 5. 🧪 5-State `Cart FSM`, `FIDO2 HITL` & 4-Step `ERP Saga` Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_e2e_cart_saga_650th_guide_policy` in `lab/webiq_commerce_demo.py` (modeling a `$520,000/quarter` exposure pool across wrong-variant/stale-quote purchases, spoofed in-chat approvals, and `ERP 504` duplicate shipments / orphan charges; `provenance: "synthetic"`, `independently_reproduced: false`; platform pricing labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$520,000` quarterly wrong-buy return, spoofed approval, and `ERP 504` duplicate-shipment pool, enabling the 5-State `Cart FSM` + 4-Step `ERP Saga` reduces net cost to `$291,200`, **saving `$228,800/quarter` (`-44.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks wake-up `checkout_hash` drift or silent variant substitution (`HTTP 422`), vetoes in-chat plaintext `"YES"` or `>$5k` self-approval (`HTTP 403`), and halts blind `ERP 504` retries or missing `<5s 0420` reversals (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (wake-up `checkout_hash` mismatch, expired `Quote_TTL`, or silent SKU substitution), `HTTP 403` (in-chat plaintext `"YES"` without `FIDO2 SPC` or `>$5k Entra SOD` breach), `HTTP 451` (blind `ERP POST` retry without reading `BSTKD` or missing `<5s 0420` reversal), and `HTTP 409` (Historic 650th Bilingual SA Guide milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `E2eCartSaga650thGuidePolicyInput` contract and 4-step `Saga` coordinator. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 delayed-approval price jumps, injected chat `"YES"` spoofs, and simulated `SAP 504` timeouts, wrong-variant purchases and duplicate orders remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | `SHA-256 checkout_hash` recomputation, `FIDO2` assertion verification, and `BSTKD` idempotency check execute in P95 `< 0.7ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: Every transactional retail, OTA, and B2B procurement agent executing real payments and ERP orders; **Not for**: Read-only FAQ chatbots. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Enforce the 5-State `Cart FSM` and recompute `SHA-256 checkout_hash` + `Quote_TTL` upon `HITL` wake-up**: Forbid silent out-of-stock variant substitution and eliminate the `54%` wrong-buy rate (preventing `HTTP 422`).
- [ ] **Ban in-chat plaintext `"YES"` approvals; require Out-of-Band `W3C FIDO2 SPC` hardware signatures (`>$200`) and `Entra ID SOD` dual control (`>$5,000`)**: Immunize checkout against prompt-injected confirmations (preventing `HTTP 403`).
- [ ] **Execute the 4-Step Cross-ERP `Saga` (`Simulate -> Pre-Auth -> Read BSTKD Before Retry -> Capture / <5s 0420 Reversal`)**: Eliminate `HTTP 504` twin shipments and orphan card charges (preventing `HTTP 451`).
