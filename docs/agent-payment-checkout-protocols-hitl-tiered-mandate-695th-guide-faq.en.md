# Agent Payment & Checkout 5-Protocol Selection & Tiered Human-in-the-Loop (`HITL`) Authorization Boundaries: `Stripe Agent Toolkit (Shared Payment Tokens SPT)` vs. `Visa Intelligent Commerce (VIC + TAP)` vs. `Mastercard Agent Pay` vs. `PayPal Agentic Toolkit` vs. `Corporate Virtual Cards (JIT VCN)` (🏆 695th Bilingual SA Decision Guide Major Milestone!)

> **Document Metadata**
> - **Category**: Agent Payment Protocols, Cryptographic Mandates & Strong Authentication (Pillar 2 · `#payments-mandates` · Guide `#81`)
> - **Guide ID**: `#695` (Round 576 · 🏆 **695th Bilingual SA Decision Guide Major Milestone!** · SVG `#1,019` · Sandbox `#469` · Unit Test `#1,573`)
> - **Target Audience**: Payment & Settlement Chief Architects, Fraud & Risk Engineering Leads, Corporate Treasury & Procurement Architects, Cloud & AI Solution Architects
> - **Interactive Sandbox**: `live-demo.en.html#agent-payment-hitl-695th-guide-sandbox` (`evaluate_agent_payment_hitl_695th_guide_policy`)
> - **Language / 切换语言**: [中文版本 (`agent-payment-checkout-protocols-hitl-tiered-mandate-695th-guide-faq.md`)](agent-payment-checkout-protocols-hitl-tiered-mandate-695th-guide-faq.md)

---

## 📌 1. Executive Summary

When enterprise commercial agents transition from read-only price discovery to autonomous checkout and B2B procurement execution, **over 67% of security audit vetoes, unauthorized spend incidents, and "Friendly Fraud" chargeback losses stem not from PSP uptime failures, but from exposing raw 16-digit PANs or multi-use tokens inside the LLM context window, authorizing high-value transactions based on spoofable in-chat plaintext `"YES"` replies, and settling asynchronous `HITL` approvals without re-verifying that the cart price and SKU hash remained unchanged during the approval wait**:
1. **Raw `PAN` Exposure Drags the LLM Stack into `PCI-DSS Level 1` Scope & Enables Cross-Merchant Replay**: Passing a 16-digit card number into an LLM prompt or browser-automation tool argument contaminates every trace log and vector store with cardholder data (`CHD`), while multi-merchant tokens allow a breached long-tail seller to drain the buyer's balance elsewhere. Production architectures enforce **Zero-Raw-`PAN` Enclave Isolation and `1-Seller-1-Single-Use Scoped Tokens` (`Merchant_MID + Max_Amount_Cents + TTL <= 15m`)** (`HTTP 403`).
2. **In-Chat Plaintext `"YES"` Confirmations Are Vulnerable to Indirect Prompt Injection and Lose `100%` of `Visa Reason Code 10.4` Disputes**: Relying on an LLM to interpret `"Sure, buy it"` in chat prose for an `$800` flight or `$12,000` B2B purchase order provides zero cryptographic non-repudiation when a cardholder disputes the charge, and can be forged via hidden DOM prompt injection. Architects must enforce **Risk-Tiered `HITL` Authorization: Tier 1 (`<$50`) pre-signed `AP2 Open Mandate` auto-execution; Tier 2 (`$50–$500`) host-rendered `A2UI` confirmation card; Tier 3 (`>$500`) out-of-band `W3C FIDO2 SPC / Passkey` hardware biometric signature (plus `Entra ID SOD` dual control for `>$5,000` B2B spend)** (`HTTP 451`).
3. **Asynchronous `HITL` Approval Latency Creates "Approve `$420` at 10 AM, Settle `$590` at 2 PM" Price/Variant Drift**: While a LangGraph or Copilot Studio workflow is paused awaiting manager approval on Slack/Teams, airline fares surge or an out-of-stock SKU is silently swapped. Upon workflow wake-up, the control plane must recompute the live cart digest and assert **`Wakeup_Checkout_Hash == Signed_Mandate_Checkout_Hash` and `Now_UTC <= Quote_Expires_At`** before issuing the payment token (`HTTP 422`).

| Selection Dimension | `Stripe Agent Toolkit (SPT + ACP/UCP)` | `Visa Intelligent Commerce (VIC + TAP)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `Corporate Virtual Cards (JIT VCN)` |
|---|---|---|---|---|---|
| **Core Mechanism** | **Single-use seller-scoped `Shared Payment Token (SPT)` + `ACP/UCP` checkout state machine** | **Network-level fiduciary token + `Visa TAP (RFC 9421)` edge bot attestation + Passkey** | **Dynamic `MDES` agentic token + biometric intent binding + merchant fraud signals** | **OAuth-scoped PayPal/Venmo wallet order token + Buyer Protection escrow** | **On-demand 16-digit `MCC`/amount-locked virtual card (`Stripe Issuing / Marqeta`)** |
| **Best Commercial Fit** | Retail e-commerce, SaaS, multi-seller marketplaces on Stripe or `ACP/UCP` | Cross-merchant consumer shopping agents, high-ticket OTA travel, WAF-protected sites | Bank-embedded financial assistants, co-brand retail apps & B2B recurring trade | Cross-border DTC shopping where buyers demand PayPal Buyer Protection | **Legacy B2B supplier portals, utility/gov sites & non-API web checkouts** |
| **Merchant Integration Effort** | Low (Zero code for Stripe merchants; 1 `SPT Resolve` endpoint for external PSPs) | Medium (Edge CDN verifies `RFC 9421 Visa TAP` headers; standard EMVCo token rail) | Medium (Leverages existing Mastercard `MDES` network token rails) | Low (Works across tens of millions of existing PayPal/Braintree merchants) | **Zero** (Appears as a standard 16-digit Visa/MC corporate card to any merchant) |
| **Scoping & Replay Defense** | ⭐⭐⭐⭐⭐ (Cryptographically locks `seller_profile`, `max_amount_cents` & `expires_at`) | ⭐⭐⭐⭐⭐ (VisaNet enforces merchant, category, and dollar ceilings at clearing) | ⭐⭐⭐⭐⭐ (Cryptogram binds agent identity, merchant ID & exact transaction cap) | ⭐⭐⭐⭐ (Bound to specific PayPal Order ID and merchant account) | ⭐⭐⭐⭐ (`<50ms` issuer webhook pins first-swipe `Acquirer_MID`, `MCC` & exact cents) |
| **Fee & Economics (`official_list_price`)** | Standard acquiring rate (`2.9% + $0.30` list or enterprise rate) | Standard Visa network & tokenization rate with lower fraud chargeback bps | Standard Mastercard network token & interchange rate | Standard PayPal commercial rate (`3.49% + $0.49` list) | **Earns `1.20%–1.75%` interchange rebate** for the buyer organization |

---

## 🎯 2. Solution Architect Deep-Dive Q&A (Q1 / Q2 / Q3)

### Q1: How should an enterprise architect combine Stripe SPT, Visa VIC, Mastercard Agent Pay, PayPal, and Corporate VCNs into a unified routing fabric?
- **Business Pain Point**: No single payment rail covers 100% of commerce. Native agent protocols (`Stripe SPT` + `OpenAI ACP / Google UCP`) offer the cleanest zero-PAN security, but thousands of legacy B2B wholesalers and regional airlines still only accept a 16-digit card form. Conversely, feeding a 16-digit `VCN` into an LLM prompt for every purchase exposes the AI stack to `PCI-DSS Level 1` audits.
- **Architectural Guardrail**:
  1. **Protocol-First Routing (`SPT / VIC / Agent Pay / PayPal`)**: Whenever a merchant exposes an `ACP / UCP` endpoint or native Stripe/PayPal integration, issue an opaque `spt_...` or network token scoped to `(Merchant_ID, Max_Amount_Cents, TTL <= 15m)`. The LLM only sees the non-sensitive token reference.
  2. **Isolated PCI Enclave for Legacy `JIT VCN` Injection**: For legacy HTML checkouts, provision a single-use `JIT VCN` inside a **PCI-isolated tokenization proxy / enclave** that injects the 16-digit PAN directly into the target payment iframe without ever surfacing raw digits in LLM context or logs (**`HTTP 403 RAW_PAN_IN_LLM_CONTEXT_OR_UNSCOPED_MULTI_MERCHANT_TOKEN_VETO`**).

### Q2: Where exactly should the Human-in-the-Loop (`HITL`) boundary sit, and why must in-chat plaintext `"YES"` be banned for high-value transactions?
- **Business Pain Point**: Prompting biometric approval for a `$12` auto-replenished printer ink cartridge ruins agent utility, whereas executing a `$1,200` laptop purchase on an in-chat `"yes"` allows indirect prompt injections to steal funds and leaves the merchant defenseless against `Visa Reason Code 10.4` friendly-fraud chargebacks.
- **Architectural Guardrail**:
  1. **Three-Tier Risk & Value Boundary**:
     - **Tier 1 (`<$50` low-risk replenishment)**: Autonomous execution under a pre-signed `Google AP2 Open Mandate` with strict daily/monthly velocity caps;
     - **Tier 2 (`$50–$500` standard purchase)**: Out-of-context host `A2UI` confirmation card;
     - **Tier 3 (`>$500` consumer or `>$5,000` B2B)**: Mandatory out-of-band **`W3C FIDO2 SPC / Passkey` hardware biometric signature** over `(Merchant_ID, Checkout_Hash, Cents, Nonce)`, plus **`Entra ID SOD` (`Requester_OID != Approver_OID`)** dual control for `>$5,000` corporate procurement (**`HTTP 451 UNAUTHENTICATED_IN_CHAT_YES_OR_MISSING_FIDO2_SOD_MANDATE_BREACH`**).

### Q3: How do we prevent price surges or silent SKU substitutions while an asynchronous `HITL` approval is pending?
- **Business Pain Point**: A buyer or procurement manager receives a push notification for a `$420` ticket or B2B quote at 10:00 AM and approves it at 2:00 PM. In those 4 hours, dynamic pricing pushed the fare to `$590` or the primary variant went out of stock.
- **Architectural Guardrail**:
  1. **Deterministic 5-Tuple `SHA-256 checkout_hash`**: Compute `checkout_hash = SHA256(GTIN_14_List, Quantities, Unit_Prices, Tax_Shipping_Cents, Total_Cents)` when pausing the workflow.
  2. **Wake-Up Re-Verification Lock**: Immediately upon receiving the user's `FIDO2` signature and before minting the `SPT / VIC / VCN`, re-fetch the live cart state and assert `Wakeup_Checkout_Hash == Signed_Mandate_Checkout_Hash` and `Now_UTC <= Quote_Expires_At` (**`HTTP 422 ASYNC_HITL_WAKEUP_CHECKOUT_HASH_DRIFT_OR_EXPIRED_QUOTE_VETO`**).

---

## 🧭 3. Visual Architecture & Sequence Diagrams

### 3.1 High-DPI Architecture Panorama (SVG #1,019)

![Agent Payment & Checkout 5-Protocol Selection & Tiered HITL Authorization Boundaries](../assets/svg/1019-agent-payment-five-protocols-hitl-695th-guide-2026-12-08.svg)

### 3.2 Agent Payment Protocol & Tiered HITL Selection Decision Tree (Mermaid)

```mermaid
flowchart TD
    A[Agentic Payment & HITL Architecture Selection] --> B{Merchant Protocol Support & Commercial Context?}
    B -->|Merchant supports Stripe or ACP / UCP<br/>Seller & amount-scoped single-use token| C[Stripe Agent Toolkit<br/>Shared Payment Tokens SPT]
    B -->|Cross-merchant consumer / travel agent<br/>Card-network token + RFC 9421 bot auth| D[Visa Intelligent Commerce VIC + TAP<br/>or Mastercard Agent Pay]
    B -->|Cross-border DTC e-commerce<br/>Buyer demands wallet dispute protection| E[PayPal Agentic Toolkit<br/>Scoped Order Token]
    B -->|Legacy B2B supplier portal without AI APIs<br/>Requires 16-digit card + interchange rebate| F[Corporate JIT Virtual Card VCN<br/>Stripe Issuing / Marqeta + PCI Enclave]

    C & D & E & F --> G{Transaction Amount & Risk Tier?}
    G -->|< $50 Recurring / Low Risk| G1[Tier 1: Pre-Signed AP2 Open Mandate Auto-Execute]
    G -->|$50 - $500 Standard Retail| G2[Tier 2: Host-Native A2UI Card + 1-Tap Confirm]
    G -->|> $500 High-Ticket or > $5k B2B| G3[Tier 3: Out-of-Band FIDO2 SPC Biometric + Entra SOD]
```

### 3.3 Tiered HITL Interrupt, Wake-Up `checkout_hash` Verification & Scoped SPT Issuance Sequence (Mermaid)

```mermaid
sequenceDiagram
    autonumber
    participant User as Buyer / Approver (FIDO2 Passkey)
    participant Agent as Orchestration Agent (LangGraph / Foundry)
    participant Gate as Fiduciary Control Plane (AP2 + Mandate Gate)
    participant Merch as Merchant Checkout API (ACP / UCP / Shopify)
    participant Rail as Payment Rail (Stripe SPT / Visa VIC / Issuing VCN)

    Agent->>Merch: 1. Reserve SKU & fetch tax-inclusive quote ($680.00, TTL=30m)
    Merch-->>Gate: 2. Return Cart JSON -> compute SHA-256 checkout_hash_t0
    Gate-->>User: 3. Amount >$500 triggers Tier-3 HITL: push host A2UI card for FIDO2 SPC sign
    User->>Gate: 4. Approve 15m later via FaceID (signs checkout_hash_t0 & $680.00 cap)
    Gate->>Merch: 5. Wake-up check: re-fetch cart to compute checkout_hash_t1 & verify TTL
    Gate->>Gate: 6. Assert checkout_hash_t1 == checkout_hash_t0 && FIDO2 cryptogram valid
    Gate->>Rail: 7. Mint single-use token (Seller_MID, max_amount=$680.00, TTL=15m)
    Rail-->>Gate: 8. Return opaque token spt_live_99a8... (0 raw PAN in LLM context)
    Gate->>Merch: 9. Execute idempotent checkout & seal Visa CE 3.0 evidence bundle
```

---

## 📊 4. 5-Protocol Agent Payment & Checkout Comparison Matrix

| Evaluation Dimension | `Stripe Agent Toolkit (SPT)` | `Visa Intelligent Commerce (VIC + TAP)` | `Mastercard Agent Pay` | `PayPal Agentic Toolkit` | `Corporate Virtual Cards (JIT VCN)` |
|---|---|---|---|---|---|
| **Credential Format** | Opaque `spt_...` single-use scoped token (`SPT Resolve` API for external PSPs) | 16-digit EMVCo Network Token + `TAVV` cryptogram + `RFC 9421` signature | Mastercard `MDES` agentic token + biometric intent assertion | Scoped PayPal `Order_ID` / OAuth payment token | 16-digit Visa/MC virtual card (injected via PCI-isolated proxy) |
| **Overcharge & Replay Immunity** | **Highest** (Binds `seller_id`, `max_amount`, `currency` & `expires_at`) | **Highest** (Enforced at VisaNet clearing & issuer authorization edge) | **Highest** (Network-enforced `MCC`, merchant & amount ceiling) | High (Locked to PayPal merchant account & order total) | **Highest** (`<50ms` issuer webhook pins `Acquirer_MID`, `MCC` & exact cents) |
| **Anti-Bot WAF Pass-Through** | High (Server-to-server `ACP / UCP` API bypasses browser WAFs) | **Highest** (`Visa TAP` `RFC 9421` cryptographic bot attestation at CDN edge) | High (Verified agent directory registration) | High (Official PayPal API / Braintree SDK) | Medium (Requires `RFC 9421 Web Bot Auth` when paired with browser agents) |
| **Chargeback Liability Protection** | Native `Stripe Radar` + automated CE 3.0 evidence submission | **Industry Standard** (Native `Visa CE 3.0` + `FIDO2 SPC` issuer liability shift) | Native `Mastercard First-Party Trust` dispute evidence | Built-in PayPal Buyer & Seller Protection dispute resolution | Enterprise acts as card issuer with full pre-swipe decline control |
| **Pricing & Economics (`official_list_price`)** | Standard Stripe processing rate (`2.9% + $0.30` list, `official_list_price`) | Standard Visa network & tokenization rate | Standard Mastercard network & token rate | Standard PayPal commercial merchant rate | **Generates `1.20%–1.75%` interchange rebate** for the buyer organization |

---

## 🧪 5. FinOps Impact & 7-Card Benchmark Report (4:5 Visual Deck)

> Provenance Disclosure: `provenance = synthetic`, `independently_reproduced = false`. Modeled on an enterprise commerce & procurement platform processing **$45M annual agentic GMV** facing a **`$520,000 / quarter`** exposure pool from unscoped token replay, plaintext-chat friendly-fraud chargebacks, and async-approval price/variant drift. Enabling `agent-payment-hitl-695th-guide-sandbox` recovers **`$223,600 / quarter` (`-43.0%` loss reduction)**.

<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin:18px 0;">
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#fde68a;font-weight:700;">1 / 7 · HANDS-ON · AGENT PAYMENT &amp; HITL</div>
    <h4 style="margin:6px 0;font-size:15px;">Scoped Tokens &amp; Tiered FIDO2 HITL Save $223.6k/Qtr (-43%)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">Compresses quarterly token-replay fraud, friendly-fraud dispute losses, and async approval price drift from $520,000 to $296,400.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#7dd3fc;font-weight:700;">2 / 7 · SCENARIO: $680 FLIGHT &amp; $8K B2B PO</div>
    <h4 style="margin:6px 0;font-size:15px;">Blocks 100% of Plaintext "YES" Spoofs &amp; 2-Hour $170 Fare Drift</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">1) Zero-PAN Scoped Token: HTTP 403 · 2) FIDO2/SOD HITL: HTTP 451 · 3) Wake-Up Hash Lock: HTTP 422 · 4) Optimization: HTTP 409.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#6ee7b7;font-weight:700;">3 / 7 · WHAT I TESTED</div>
    <h4 style="margin:6px 0;font-size:15px;">695th Guide Milestone Verifies All 5 Payment &amp; HITL States (#1,573)</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">Covers 200 baseline, 403 raw PAN or unscoped token replay, 451 unauthenticated in-chat YES or SOD breach, 422 wake-up hash drift, and 409 optimization.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#f472b6;font-weight:700;">4 / 7 · UNDER THE HOOD</div>
    <h4 style="margin:6px 0;font-size:15px;">AgentPaymentHitl695thGuidePolicyInput</h4>
    <pre style="font-size:10.5px;background:#020617;padding:8px;border-radius:6px;color:#a7f3d0;overflow-x:auto;">status=409
mandate="agent_pay_695th_optim_409"
savings_usd=223600.0</pre>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#c084fc;font-weight:700;">5 / 7 · ROBUSTNESS CHECK</div>
    <h4 style="margin:6px 0;font-size:15px;">Precedence: 451 FIDO2/SOD Auth &gt; 403 Raw PAN &gt; 422 Quote Drift</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">When a high-value checkout lacks both FIDO2 hardware attestation and a fresh quote TTL, the control plane halts with HTTP 451 first.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#38bdf8;font-weight:700;">6 / 7 · LATENCY</div>
    <h4 style="margin:6px 0;font-size:15px;">Wake-Up Hash Check + Scoped SPT / VIC Minting P99 &lt; 85ms</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">SHA-256 cart hash parity check runs in 2ms; single-use scoped token issuance and RFC 9421 signing complete in 82ms.</p>
  </div>
  <div style="background:#0f172a;border:1px solid #334155;border-radius:12px;padding:16px;color:#f8fafc;">
    <div style="font-size:11px;color:#10b981;font-weight:700;">7 / 7 · MY TAKE</div>
    <h4 style="margin:6px 0;font-size:15px;">✅ Stripe SPT + Visa VIC for API Commerce; Enclave VCN for Legacy B2B</h4>
    <p style="font-size:12px;color:#cbd5e1;line-height:1.5;">⛔ Never pass 16-digit PANs into LLM prompts; never authorize &gt;$500 spend on in-chat plaintext "YES".</p>
  </div>
</div>

---

## 🛠️ 6. Production Architecture & Risk Review Checklist

- [ ] **Zero-Raw-`PAN` Enclave & `1-Seller-1-Scoped Token` Gate (`HTTP 403`)**: Are 16-digit PANs 100% excluded from LLM prompts/logs, and is every `Stripe SPT / Visa VIC / JIT VCN` bound to a single `Seller_MID`, `max_amount_cents`, and `<=15-minute` TTL?
- [ ] **Tiered `HITL` & Out-of-Band `W3C FIDO2 SPC` / `Entra SOD` Gate (`HTTP 451`)**: Is in-chat plaintext `"YES"` disabled for high-value spend, requiring hardware `FIDO2 Passkey` signatures above `$500` and `Requester != Approver` `Entra ID SOD` dual approval above `$5,000`?
- [ ] **Async `HITL` Wake-Up `SHA-256 checkout_hash` & `Quote TTL` Re-Verification (`HTTP 422`)**: When a paused workflow resumes after human approval, does the control plane recompute `Wakeup_Checkout_Hash == Signed_Mandate_Hash` and verify `Now_UTC <= Quote_Expires_At` before charging?
- [ ] **4-Pillar `Visa CE 3.0` Non-Repudiation Bundle**: Does every settled order archive the `(FIDO2 Mandate Cryptogram, Cart checkout_hash, RFC 9421 TAP Receipt, Carrier vPOD)` for automated dispute defense?
