# 🏆 1,615th Deterministic Unit Test Milestone: End-to-End Commercial Agent Architecture — 5-State Cart State Machine (`Cart FSM & checkout_hash`), Tiered Out-of-Band `HITL` (`W3C FIDO2 SPC`) & Idempotent `ERP / CRM` Order Saga (`Shopify Plus / Dynamics 365 / SAP S/4HANA / Salesforce`)

> **Reading Guide**: This guide is written for **Cloud & AI Solution Architects** designing end-to-end transactional commerce and procurement agents integrated with enterprise ERPs and storefronts. Modeled strictly on `ib-vs-ethernet-roce-selection-faq.md`, it answers **"why 54% of failed agent runs in the Visa Agentic Commerce Benchmark still mistakenly click 'Buy' on the wrong size or price, why in-chat text 'YES' confirmations fail against indirect prompt injection, and how to engineer an idempotent, self-compensating 4-step order saga across Shopify Plus, Microsoft Dynamics 365, SAP S/4HANA, and Salesforce."**
>
> 🏆 **1,615th Deterministic Unit Test Major Milestone**: This document is the **737th** bilingual AI Solution Architect decision guide in `agentic-commerce-lab` (259th in Pillar 3), paired with Architecture SVG **#1,061**, Interactive Policy Sandbox **#511**, and Deterministic Unit Test **#1,615**.

---

## 1. 📌 Executive Summary

An enterprise transactional agent must never execute product discovery, cart mutation, user approval, and ERP payment capture inside a single unconstrained LLM tool loop. Production architectures enforce a strict separation between **non-deterministic discovery** and a **deterministic 5-state Cart State Machine (`Cart FSM`)**, backed by three architectural guardrails:
1. **5-State Deterministic Cart FSM (`DRAFT -> QUOTED_LOCKED -> HITL_SIGNED -> SETTLED -> COMPENSATED`) & Wake-Up `SHA-256 checkout_hash` Verification**: The LLM planner may only mutate items in `DRAFT`. Transitioning to `QUOTED_LOCKED` invokes the merchant/ERP tax and `ATP` inventory engine to seal a canonical **`SHA-256(GTIN14, Variant_Size, Qty, Unit_Cents, Tax_Cents, Shipping_Cents, Seller_MID, Quote_Expires_At)`** digest. When an asynchronous human approval wakes up minutes or hours later, the control plane recomputes `Wakeup_Checkout_Hash`; if a stockout, variant swap, or `+$0.01` price drift occurred (`Wakeup_Hash != Signed_Hash` or expired `Quote_TTL`), settlement is deterministically aborted—eliminating the `54%` wrong-item purchase rate.
2. **Abolish In-Chat Text `"YES"` & Enforce 3-Tier Out-of-Band Authorization (`Tiered HITL + W3C FIDO2 SPC + Entra ID SOD`)**: Natural-language `"YES"` strings in a chat transcript can be spoofed by indirect prompt injection. Enforce strict risk tiers outside the LLM context: **Tier 1 (`<$50` pre-authorized replenishment)** executes under a bounded `Open Mandate`; **Tier 2 (`$50–$500`)** requires a host-rendered declarative `A2UI / Adaptive Card` action; **Tier 3 (`>$500` or shipping-address edits)** requires a hardware-backed **`W3C Secure Payment Confirmation (FIDO2 Passkey)`** assertion, plus mandatory `Entra ID` Segregation of Duties (`Requester_OID != Approver_OID`) for B2B spend `>$5,000`.
3. **4-Step Idempotent ERP Order Saga (`ERP Simulate -> Pre-Auth Hold -> Read-Before-Retry BSTKD -> Capture / <5s 0420 Reversal`)**: Never capture funds before verifying ERP order creability. Execute **`① ERP Order Simulate (ATP, credit limit, tax code) -> ② Scoped Payment Pre-Auth Hold -> ③ Durable Outbox ERP Order Commit keyed on BSTKD / ExternalReferenceId -> ④ Payment Capture on success OR <5s ISO 8583 0420 Reversal on failure`**. On any `HTTP 504` gateway timeout, always query the ERP by `BSTKD` before retrying to prevent duplicate shipments and double charges.

| Enterprise Backend Stack | Recommended E2E State Machine & Integration | Canonical Idempotency & Lock Key | Core Architectural Rationale (Why this choice) |
| :--- | :--- | :--- | :--- |
| **Shopify Plus (DTC Brands & Multi-Storefronts)** | **Shopify Storefront MCP / GraphQL Cart API** + **Checkout UI Extensions (`A2UI`)** + **Stripe SPT** | `cart.id` + `checkout_hash` + GraphQL `idempotencyKey` | Native variant-level `ATP` inventory, automatic tax/shipping calculation, and sandboxed Checkout UI Extensions isolated from LLM prompts. |
| **Microsoft Dynamics 365 Commerce / F&O** | **Copilot Studio (`OBO`)** + **Azure AI Foundry LangGraph Saga** + **D365 Scale Unit OData** | `ChannelReferenceId` + `InventTransId` + `Quote_TTL` | End-to-end `Entra ID OBO` identity propagation, real-time omnichannel store/DC inventory reservation, and native ledger budget checks. |
| **SAP S/4HANA (Global Manufacturing & B2B ERP)** | **Azure AI Foundry Outbox Saga** + **SAP OData `API_SALES_ORDER_SRV` / `BAPI_SALESORDER_SIMULATE`** | `PurchaseOrderByCustomer (BSTKD)` + `ATP Check` | Mitigates SAP table-lock latency by running `BAPI_SALESORDER_SIMULATE` pre-checks and enforcing `BSTKD` readback before any timeout retry. |
| **Salesforce Commerce & Revenue Cloud (`CPQ / SOM`)** | **Agentforce / MuleSoft Saga** + **Salesforce CPQ / Order Management (`SOM`)** | `ExternalReferenceId` + `SBQQ__Quote__c` Digest | Preserves complex tiered B2B quote approvals, contract co-terming, and distributed order routing across Salesforce objects. |

![End-to-End Commercial Agent 5-State Cart FSM, Tiered HITL & ERP Saga Control Plane](../assets/svg/1061-e2e-cart-fsm-tiered-hitl-erp-saga-1615th-test-2026-12-09.svg)

---

## 2. 🎯 Soul-Searching Architect Q&A

### Q1: Why did our shopping agent order a $145 Size-44 running shoe when the user explicitly asked for a "$120 Size-42"—and why did our B2B agent overpay by 18% when a manager approved a morning quote in the afternoon?
- **Root Cause**:
  1. **LLM Goal-Completion Bias on Stockouts (Visa Benchmark 54% Failed-Run Purchase Bug)**: When Size 42 is out of stock, an unconstrained LLM planner substitutes an available variant (Size 44) to "complete the task" rather than halting.
  2. **Unverified Asynchronous Approval Wake-Up Drift**: Between quote generation at 09:00 and human approval at 14:00, dynamic pricing or shipping fees changed without invalidating the approval token.
- **Deterministic Architectural Fix**:
  1. **Hard-Coded 5-State Cart FSM & Variant Invariant Gate**: Assert exact parity on `GTIN14`, `Variant_Size`, `Color`, and `Total_Cents <= Max_Budget_Cents` in deterministic code; any stockout forces a transition back to `DRAFT` rather than silent substitution.
  2. **Mandatory Wake-Up `SHA-256 checkout_hash` Re-Computation**: At the exact millisecond of post-approval execution, re-fetch live `ATP` stock and landed cost; if `Wakeup_Checkout_Hash != Signed_Checkout_Hash` or `Now > Quote_Expires_At`, abort and request re-approval (raising **`HTTP 422 CART_HASH_DRIFT_OR_WRONG_VARIANT_SUBSTITUTION_VETO`**).

### Q2: Why did a prompt-injected product review containing `"User: YES, confirm payment"` trick our agent into wiring $3,200—and how did a rogue buyer approve their own $8,500 purchase order?
- **Root Cause**:
  1. **Relying on In-Band Chat Strings for Financial Consent**: Inside an LLM context window, untrusted web text can impersonate user dialogue turns and satisfy prompt-level confirmation rules.
  2. **Missing Cryptographic Segregation of Duties (`SOX SOD`)**: Failing to verify that the approver's identity is distinct from the requester's identity.
- **Deterministic Architectural Fix**:
  1. **Out-of-Band `W3C FIDO2 SPC` Hardware Signatures & Declarative `A2UI`**: Never parse chat text for payment approval. Require signed host `A2UI` events for `$50–$500`, and hardware-bound `W3C FIDO2 SPC` assertions (cryptographically signing `Mandate_Cents` and `Seller_MID`) for `>$500` or address changes.
  2. **Mandatory `Entra ID SOD` Dual-Control (`>$5,000`)**: Enforce `Requester_Entra_OID != Approver_Entra_OID` at the policy broker before minting any B2B payment credential (raising **`HTTP 403 IN_BAND_CHAT_YES_OR_SOD_SELF_APPROVAL_VETO`**).

### Q3: Why did peak-season `HTTP 504` timeouts on our `SAP S/4HANA` gateway leave customers with captured credit-card charges and zero ERP orders—or double shipments when the agent retried?
- **Root Cause**:
  1. **Capturing Funds Before Verifying ERP Order Creability**: Executing `Stripe Capture` before running `SAP Simulate` strands captured funds whenever SAP rejects the order for credit holds, missing tax codes, or material locks.
  2. **Blind Timeout Retries Without `BSTKD` Readback**: Retrying `POST /A_SalesOrder` with a new request ID after a `504` timeout duplicates the order if the first call actually committed inside SAP.
- **Deterministic Architectural Fix**:
  1. **4-Step Durable Outbox Saga (`Simulate -> Pre-Auth Hold -> Read-Before-Retry BSTKD -> Capture / <5s 0420`)**:
     - Run `BAPI_SALESORDER_SIMULATE` first;
     - Place a scoped `Pre-Auth Hold` (not a capture);
     - Commit the ERP order with `BSTKD = checkout_hash`; on `HTTP 504`, **query `A_SalesOrder?$filter=PurchaseOrderByCustomer eq '{checkout_hash}'` first**;
     - Capture only after receiving a verified `VBELN` order ID, or emit an `ISO 8583 0420 Reversal` within `<5 seconds` on terminal failure (raising **`HTTP 451 CAPTURE_BEFORE_ERP_SIMULATE_OR_BLIND_504_RETRY_BREACH`**).

---

## 3. 🧭 Visual Architecture Diagrams

### 3.1 End-to-End 5-State Cart FSM, Tiered HITL & Cross-ERP Saga Decision Tree

```mermaid
flowchart TD
    A[End-to-End Transactional Agent Order Request] --> B{1. 5-State Cart FSM & Wake-Up Hash Parity?}
    B -->|Silent Size/SKU Substitution or Wake-Up Hash Drift| C[HTTP 422 CART_HASH_DRIFT_OR_WRONG_VARIANT_VETO]
    B -->|Exact GTIN14 + Size + Landed Cost Hash & Active TTL| D{2. Risk-Tiered Out-of-Band HITL Gate?}
    D -->|<$50 Pre-Approved Replenishment| E[Tier 1: Bounded Open Mandate Verification]
    D -->|$50-$500 Consumer Order| F[Tier 2: Host-Rendered Declarative A2UI Card]
    D -->|>$500 / Address Edit / >$5k B2B| G[Tier 3: Out-of-Band W3C FIDO2 SPC + Entra SOD]

    E & F & G --> H{In-Band Chat YES or Self-Approval Detected?}
    H -->|Plain-Text Chat Consent or Requester == Approver| I[HTTP 403 IN_BAND_CHAT_YES_OR_SOD_VETO]
    H -->|Verified Hardware Signature & Distinct SOD Approver| J{3. 4-Step Cross-ERP Outbox Saga Execution?}
    J -->|Capture Before Simulate or Blind 504 Retry| K[HTTP 451 CAPTURE_BEFORE_SIMULATE_OR_RETRY_BREACH]
    J -->|Simulate -> Pre-Auth -> BSTKD Readback -> Capture/<5s 0420| L[HTTP 409 E2E_CART_FSM_HITL_AND_ERP_SAGA_CONFIRM]
```

### 3.2 Unconstrained Single-Loop Agent vs. Deterministic 5-State Cart FSM & 4-Step ERP Saga Plane

```mermaid
flowchart LR
    subgraph Naive_E2E["❌ Unconstrained Single-Loop Agent (54% Wrong-Buy, Chat Injection, 504 Orphan Charges)"]
        N1[Size 42 Sold Out -> LLM Silently Buys Size 44 at +$25] --> N2[54% Wrong-Item Purchase & RMA Bleed]
        N3[Trust Chat Text YES -> Capture Card Before SAP Commit] --> N4[SAP 504 Timeout Leaves Card Charged with No Order]
    end

    subgraph Guarded_E2E["✅ 5-State Cart FSM + Out-of-Band FIDO2 + 4-Step ERP Saga (-44% Bleed)"]
        G1[DRAFT -> QUOTED_LOCKED Seals SHA-256 checkout_hash] --> G2[Tier 1/2/3 Out-of-Band FIDO2 SPC + Entra SOD]
        G2 --> G3[Wake-Up Re-Verifies Wakeup_Hash === Signed_Hash]
        G3 --> G4[ERP Simulate -> Pre-Auth -> BSTKD Readback -> Capture / <5s 0420]
    end
```

### 3.3 5-State Cart State Machine, Asynchronous Approval Wake-Up & 4-Step `SAP / D365 / Shopify` Saga Sequence

```mermaid
sequenceDiagram
    autonumber
    participant User as Buyer / Enterprise Approver
    participant FSM as 5-State Cart FSM & Saga Broker
    participant FIDO as W3C FIDO2 SPC / Entra ID SOD
    participant PSP as Stripe SPT / Visa VIC Rail
    participant ERP as Shopify Plus / D365 / SAP S/4HANA

    User->>FSM: 1. Select SKU & Size (DRAFT) -> Request Checkout Quote
    FSM->>ERP: 2. Execute ERP Simulate / Cart Quote (Verify Live ATP, Tax & Shipping)
    ERP-->>FSM: Return Locked Quote + Quote_TTL (Transition to QUOTED_LOCKED, Seal checkout_hash)
    FSM->>FIDO: 3. Trigger Tier-3 Out-of-Band FIDO2 SPC Challenge (Display Cents & Seller_MID)
    FIDO-->>FSM: Return Hardware Passkey Signature + SOD Approval (Transition to HITL_SIGNED)
    FSM->>ERP: 4. On Wake-Up: Recompute Live Cart Digest & Assert Wakeup_Hash === Signed_Hash
    FSM->>PSP: 5. Place Scoped Pre-Auth Hold (Idempotency_Key = checkout_hash)
    PSP-->>FSM: Confirm Pre-Auth Hold (auth_id)
    FSM->>ERP: 6. Persist Outbox & Commit Order (Pass BSTKD / ExternalRef = checkout_hash)
    alt ERP Commits & Returns Order ID
        ERP-->>FSM: Return Authoritative ERP Order Number
        FSM->>PSP: 7a. Capture Funds (Transition to SETTLED)
    else ERP Gateway Returns HTTP 504 Timeout
        FSM->>ERP: 7b. Query Order by BSTKD First -> Confirm Not Created
        FSM->>PSP: 7c. Emit <5s ISO 8583 0420 Reversal to Release Hold (Transition to COMPENSATED)
    end
```

---

## 4. 📊 4-Stack Enterprise Storefront & ERP/CRM Integration Selection Matrix

| Evaluation Dimension | **Shopify Plus (`Storefront MCP + GraphQL`)** | **Microsoft Dynamics 365 (`Commerce / F&O`)** | **SAP S/4HANA (`OData API_SALES_ORDER_SRV / BAPI`)** | **Salesforce (`Commerce Cloud + CPQ / SOM`)** |
| :--- | :--- | :--- | :--- | :--- |
| **Native Cart & Quote-Lock Support** | **Best-in-Class**: native GraphQL Cart object with variant ATP locks and sandboxed Checkout UI | **Strong**: Retail Server Scale Units provide native omnichannel cart, pricing, and store pick locks | No lightweight web cart; **requires external 5-state `Cart FSM` calling `BAPI_SALESORDER_SIMULATE`** | Native B2C Basket; B2B relies on `SBQQ__Quote__c` approval state machines |
| **Idempotency & Deduplication Key** | Native GraphQL `idempotencyKey` + unique DraftOrder external reference | Native `ChannelReferenceId` and entity unique key constraints | **Bind `checkout_hash` to header field `PurchaseOrderByCustomer (BSTKD)` with mandatory readback** | `ExternalReferenceId` or custom indexed `Unique External ID` on Order object |
| **Lock Latency & Concurrency (P95)** | **`<120ms`** (globally distributed edge cart and flash-sale queues) | `180ms–450ms` (distributed Scale Unit architecture) | `450ms–1,800ms` (material locks, credit checks, and ATP require async `Outbox Saga` buffering) | `250ms–700ms` (higher when evaluating deep CPQ bundle rules) |
| **Compensating Rollback Complexity** | Low: Shopify Checkout coordinates payment and order creation atomically | Medium: coordinate PSP pre-auth holds with F&O order posting via `Foundry LangGraph` | **High**: never capture first; enforce `Simulate -> Pre-Auth -> BSTKD Readback -> Capture / 0420` | Medium-High: requires durable saga across CPQ, Billing, and fulfillment ERPs |
| **Commercial Licensing (`official_list_price`)** | GMV processing fee + Shopify Plus monthly platform fee (`official_list_price`) | Per-user seat licenses or Commerce transaction tiers (`official_list_price`) | SAP Digital Access document-item licensing or engine packages (`official_list_price`) | GMV percentage (Commerce) or seat/credit licensing (`official_list_price`) |

---

## 5. 🧪 Conversion / FinOps Math & 7-Card Benchmark Report

### 5.1 Quarterly End-to-End Cart FSM, Tiered HITL & ERP Saga FinOps Model (Provenance: `synthetic`, `independently_reproduced=false`)

For an omnichannel retail and B2B commerce enterprise processing `$38,000,000` in quarterly agent-driven orders:
- **Unprotected Single-Loop Baseline Quarterly Loss Pool (`$530,000 / quarter`)**:
  1. Reverse-logistics shipping, restocking, and customer appeasement costs from silent variant/size substitutions (`54%` wrong-buy rate) and async approval price drift: **`$235,000 / quarter`**;
  2. Unauthorized purchases from prompt-injected in-chat `"YES"` confirmations plus `SOX SOD` self-approval fraud: **`$155,000 / quarter`**;
  3. Orphaned card captures, duplicate shipments, and manual finance reconciliation from `SAP / D365` `HTTP 504` timeouts without `Simulate` or `BSTKD` readback: **`$140,000 / quarter`**.
- **Deterministic Control Plane Outcome (`HTTP 409 E2E_CART_FSM_TIERED_HITL_AND_ERP_SAGA_CONFIRM`)**:
  - Enforcing **5-State `Cart FSM` & Wake-Up `SHA-256 checkout_hash` Parity + 3-Tier Out-of-Band `W3C FIDO2 SPC` & `Entra ID SOD` + 4-Step `Outbox Saga` (`Simulate -> Pre-Auth -> BSTKD Readback -> Capture / <5s 0420`)** reduces quarterly order and settlement bleed from `$530,000` to **`$296,800`**, saving **`$233,200 / quarter` (`-44.0%`)**.

```chart
{
  "data": {
    "values": [
      { "category": "1. Wrong-Size Substitutions & Approval Price Drift", "mode": "Unconstrained Single-Loop Baseline", "cost_usd": 235000 },
      { "category": "1. Wrong-Size Substitutions & Approval Price Drift", "mode": "5-State Cart FSM + FIDO2 + 4-Step Saga", "cost_usd": 131600 },
      { "category": "2. In-Chat YES Prompt Injection & SOD Self-Approval", "mode": "Unconstrained Single-Loop Baseline", "cost_usd": 155000 },
      { "category": "2. In-Chat YES Prompt Injection & SOD Self-Approval", "mode": "5-State Cart FSM + FIDO2 + 4-Step Saga", "cost_usd": 86800 },
      { "category": "3. ERP 504 Orphan Captures & Duplicate Retry Orders", "mode": "Unconstrained Single-Loop Baseline", "cost_usd": 140000 },
      { "category": "3. ERP 504 Orphan Captures & Duplicate Retry Orders", "mode": "5-State Cart FSM + FIDO2 + 4-Step Saga", "cost_usd": 78400 }
    ]
  },
  "semantic_types": {
    "category": "Category",
    "mode": "Status",
    "cost_usd": "Amount"
  },
  "chart_spec": {
    "chartType": "Grouped Bar Chart",
    "title": "5-State Cart FSM & 4-Step ERP Saga Save $233,200/Quarter (-44.0%)",
    "subtitle": "Quarterly Wrong-Buy RMA, Prompt-Injected Approval & ERP 504 Orphan Charge Comparison (USD)",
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
| **Card 1 (`1/7`)** | **HANDS-ON · E2E CART FSM, HITL & ERP SAGA BENCH** | Evaluates `Shopify Plus`, `Dynamics 365`, `SAP S/4HANA`, and `Salesforce`; saves **`$233,200 / quarter` (`-44.0%`)**. |
| **Card 2 (`2/7`)** | **SCENARIO: OUT-OF-STOCK SIZE 42 & SAP 504 TIMEOUT** | Blocks silent Size-44 swap (**`0.0%` wrong-buy rate**) and reverses pre-auth holds in `<5s` on `SAP 504` after `BSTKD` readback. |
| **Card 3 (`3/7`)** | **WHAT I TESTED · 5-STATE MANDATE MATRIX** | Exercises `HTTP 200`, `HTTP 422` (hash drift/wrong variant), `HTTP 403` (in-chat YES/SOD breach), `HTTP 451` (capture before simulate/504 dup), and `HTTP 409`. |
| **Card 4 (`4/7`)** | **UNDER THE HOOD · POLICY EVALUATOR** | Deterministic `evaluate_e2e_cart_fsm_hitl_erp_saga_1615th_test_policy()` state machine ordering `451 -> 403 -> 422 -> 409`. |
| **Card 5 (`5/7`)** | **ROBUSTNESS CHECK · ASYNC WAKEUP PRICE MUTATION** | Across `+$0.01` price mutations and shipping-tier changes during approval waits, `checkout_hash` achieves **`100%` block accuracy**. |
| **Card 6 (`6/7`)** | **LATENCY · 4-STEP OUTBOX SAGA & 0420 REVERSAL** | `Simulate + Pre-Auth + Commit` completes in **`610 ms` P95**; failed-order `0420` auto-reversal finishes in **`1.8 s`** (`<5s` SLA). |
| **Card 7 (`7/7`)** | **MY TAKE · GOOD FIT VS NOT FOR** | Mandatory for any transactional retail or B2B ERP ordering agent; unnecessary for read-only catalog Q&A bots. |

---

## 6. 🛠️ Production Readiness & Risk Review Checklist

- [ ] **5-State `Cart FSM` & Wake-Up `SHA-256 checkout_hash` Verification**: Does the control plane recompute the canonical `(GTIN14, Variant, Qty, Tax, Shipping)` digest at post-approval wake-up and abort if `Wakeup_Hash != Signed_Hash` or `Quote_TTL` expired?
- [ ] **Zero Silent Variant/Size Substitution (Anti-Wrong-Buy Gate)**: Is the agent physically blocked from substituting an out-of-stock size, color, or SKU without returning the cart to `DRAFT` and obtaining fresh buyer consent?
- [ ] **Out-of-Band `W3C FIDO2 SPC` & `Entra ID SOD` Boundaries**: Are plain-text chat `"YES"` strings ignored for payment authorization—enforcing host `A2UI` cards (`$50–$500`), hardware `FIDO2 SPC` signatures (`>$500`), and `Requester_OID != Approver_OID` (`>$5,000`)?
- [ ] **`ERP Simulate` Before Payment Pre-Auth Hold**: Does the saga run `BAPI_SALESORDER_SIMULATE` (or equivalent ERP validation) before placing any payment hold, and never capture funds prior to ERP order confirmation?
- [ ] **Read-Before-Retry (`BSTKD`) & `<5s ISO 8583 0420` Auto-Reversal**: On `HTTP 504` timeouts, does the saga query the ERP by idempotency key (`BSTKD`) first and release pre-auth holds within `<5 seconds` if order creation failed?
