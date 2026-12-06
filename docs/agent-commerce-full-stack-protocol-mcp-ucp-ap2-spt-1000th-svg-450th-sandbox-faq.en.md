# 🏆 Enterprise Agentic Commerce Full-Stack Protocol Architecture & Selection Guide: Tool & Catalog Layer (`Anthropic MCP` + `Google UCP / OpenAI ACP`) × Intent & Mandate Layer (`Google AP2` + `Visa TAP RFC 9421`) × Scoped Settlement Layer (`Stripe SPT` / `Visa VIC` / `Mastercard Agent Pay` / `x402`) (🏆 Historic 1,000th Architecture SVG & 450th Interactive Policy Sandbox Dual Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Chief Architects & Cloud/AI Solution Architects** designing end-to-end Enterprise Agentic Commerce reference architectures and reconciling the 2025–2026 protocol landscape across retail, B2B procurement, OTA travel, SaaS, and financial services
> - **Core Scenario**: Faced with a rapidly expanding alphabet soup of agentic standards (`Anthropic MCP`, `Google A2A`, `Google UCP`, `OpenAI/Stripe ACP`, `Google AP2`, `Visa TAP / Cloudflare Web Bot Auth`, `Stripe SPT`, `Visa Intelligent Commerce VIC`, `Mastercard Agent Pay`, `x402`, `Stripe MPP Tempo`), engineering teams routinely fall into three architectural traps: (1) **Treating `MCP` as a payment protocol**—passing raw PANs or unsigned checkout commands inside `MCP` tool arguments without `RFC 9421 Visa TAP` edge signatures (getting blocked by merchant `WAFs` or exploited by spoofed scrapers); (2) **Minting `Stripe SPT / Visa VIC` tokens directly from an LLM prompt without a `Google AP2` Mandate**—allowing a hidden `0px` DOM prompt injection to trick the model into minting a valid `$800` payment token for an attacker's SKU; and (3) **Settlement rail mismatch & broken dispute lineage**—routing `$0.02` real-time grounding API calls over `$0.30`-fixed-fee card rails, or failing to cryptographically chain the 4 protocol layers into a verifiable **`Visa Compelling Evidence 3.0 (CE 3.0)`** representment bundle
> - **Milestone Badge**: **🏆 Historic 1,000th Architecture SVG & 450th Interactive Policy Sandbox Dual Major Milestone (Round 557 · #676 · Test #1,554 · Pillar 1 #62)**
> - **Bilingual Edition**: [**English (Current)**](agent-commerce-full-stack-protocol-mcp-ucp-ap2-spt-1000th-svg-450th-sandbox-faq.en.md) | [**中文版 (`agent-commerce-full-stack-protocol-mcp-ucp-ap2-spt-1000th-svg-450th-sandbox-faq.md`)**](agent-commerce-full-stack-protocol-mcp-ucp-ap2-spt-1000th-svg-450th-sandbox-faq.md)

![Enterprise Agentic Commerce Full-Stack Protocol Architecture (Historic 1,000th SVG Milestone)](../assets/svg/1000-agent-commerce-protocol-stack-mcp-ucp-ap2-spt-1000th-svg-450th-sandbox-2026-12-07.svg)

---

## 1. 📌 Executive Summary

Marking the repository's **Historic 1,000th Architecture SVG and 450th Interactive Policy Sandbox**, this keystone guide provides the definitive **4-Layer Enterprise Agentic Commerce Protocol Reference Architecture**. No single protocol solves agentic commerce alone; production systems must compose **four orthogonal protocol layers linked by an unbroken chain of cryptographic digests**:
1. **Layer 1 (Edge Bot Identity: `Visa TAP / Cloudflare Web Bot Auth`) + Layer 2 (Tool & Commerce Session: `Anthropic MCP + Google UCP / OpenAI ACP + Microsoft Web IQ`)**:
   - **Layer 1 (`IETF RFC 9421 HTTP Message Signatures` / `Visa Trusted Agent Protocol TAP`)** answers *"Is this HTTP request from a legitimate, attested AI agent rather than a scalper bot?"* using `Ed25519` signatures and `<=300s` replay nonces;
   - **Layer 2 (`Anthropic MCP` + `Google UCP / OpenAI ACP` + `Microsoft Web IQ`)** answers *"What are the exact live product specs, inventory availability, tax/shipping breakdowns, and canonical cart hash?"*—where `MCP` provides the universal tool transport (the "USB-C cable") and `UCP / ACP` provides the deterministic commerce state machine (`checkout_hash`), grounded by live `Web IQ /v3/browse` price checks (blocking unsigned or ungrounded cart requests with `HTTP 422`);
2. **Layer 3 (Fiduciary Intent & Mandate Layer: `Google AP2 SD-JWT+kb + W3C FIDO2 SPC`)**:
   - Why do you need **`Google AP2 (Agent Payments Protocol)`** if you already have `MCP` and `Stripe SPT`? Because `MCP` is just a transport pipe and `SPT` is just a funded payment credential—neither proves that **the human buyer or corporate policy engine authorized this exact cart**! Evaluated inside a **Deterministic Fiduciary Control Plane outside the LLM prompt loop**, **Layer 3 (`Google AP2` + `AP2 §7.4 Circuit Breaker`)** cryptographically verifies that the buyer-signed `SD-JWT+kb` mandate (and hardware `FIDO2 SPC` assertion on high-value spend) matches the exact Layer-2 cart digest (**`AP2.checkout_hash == UCP.checkout_hash` and `Cart_Total <= Mandate_Ceiling`**) *before* any payment token can be minted (blocking prompt-injected spend with `HTTP 403`);
3. **Layer 4 (Scoped Multi-Rail Settlement & `Visa CE 3.0` Lineage: `Stripe SPT` / `Visa VIC` / `Mastercard Agent Pay` / `JIT VCN` / `x402`)**:
   - Once Layer 3 validates the `AP2` mandate, the control plane routes value transfer to the optimal scoped payment rail without ever exposing a raw `PAN` to the LLM: (a) **`Stripe SPT`** for native retail/ACP merchants (`1-Seller + Exact-Cents + 15m TTL`); (b) **`Visa VIC / Mastercard Agent Pay`** (`EMVCo` network tokens + dynamic `DTVV` cryptograms with issuer liability shift) for broad card-accepting merchants; (c) **`Single-Use JIT Corporate VCNs`** (`Ramp / Brex / Stripe Issuing`) for legacy B2B `ISO 8583` suppliers; and (d) **`HTTP 402 (x402 EIP-3009 / Stripe MPP Tempo)`** for sub-`$5.00` high-frequency machine API calls; finally, it seals all four layer digests (`TAP_Sig + UCP_Cart_Hash + AP2_Mandate_JWT + Rail_Auth_ID`) into an immutable **`Visa CE 3.0` dispute evidence bundle** (blocking rail mismatches or broken audit trails with `HTTP 451`).

---

## 2. 🎯 Business & Architect Critical Q&A (The "Why" & Architecture Redlines)

### Q1: Are `Anthropic MCP`, `Google UCP`, `OpenAI ACP`, `Google AP2`, and `Stripe SPT` competing standards—and why can't we just give an `MCP` server a corporate credit card to buy supplies?
- **Root Cause**: Confusing **transport (`MCP`)**, **cart schema (`UCP/ACP`)**, **buyer mandate (`AP2`)**, and **payment token (`SPT`)** layers. Giving an LLM raw card access over `MCP` exposes the enterprise to prompt-injected fund drainage and immediate `WAF` blocks when outbound requests lack `RFC 9421 Visa TAP` signatures.
- **Deterministic Architectural Redline (`HTTP 422 UNSIGNED_RFC9421_TAP_OR_UNGROUNDED_UCP_ACP_CART_SCHEMA_BREACH`)**:
  1. **`RFC 9421 TAP` Edge Signature & `UCP/ACP` Cart Digest Lock**: Reject any outbound or inbound commerce tool call lacking a verified `RFC 9421` signature or a `Web IQ`-grounded `UCP/ACP` `checkout_hash` (`HTTP 422`).

### Q2: If `Stripe SPT` and `Visa VIC` already scope a token to a single merchant and dollar cap, why is a `Google AP2` Mandate (`SD-JWT+kb`) still mandatory before token issuance?
- **Root Cause**: `SPT / VIC` prevents a *merchant* from overcharging after the token is issued, but it cannot stop a *prompt-injected LLM* from requesting a brand-new token for the wrong product or attacker-controlled merchant! Only `Google AP2` binds the token minting request to the buyer's signed `checkout_hash`.
- **Deterministic Architectural Redline (`HTTP 403 UNBOUND_AP2_MANDATE_DIGEST_BEFORE_SPT_VIC_TOKEN_ISSUANCE_VETO`)**:
  1. **Pre-Issuance `AP2.checkout_hash == UCP.checkout_hash` Verification**: Veto any `SPT / VIC / VCN` token minting request whose `UCP/ACP` cart digest is not backed by a cryptographically verified `Google AP2` mandate (`HTTP 403`).

### Q3: Why did our autonomous research agent rack up `$300` in card processing fees to buy `$20` of real-time market data—and how do we prove to Visa that a `$1,500` agentic purchase wasn't "unauthorized AI rogue spend"?
- **Root Cause**: Routing sub-`$5.00` machine micropayments over `$0.30`-fixed-fee card rails instead of `HTTP 402 (x402 / MPP Tempo)`, and failing to chain L1–L4 cryptographic digests into a `Visa CE 3.0` evidence package.
- **Deterministic Architectural Redline (`HTTP 451 SUB5_CARD_RAIL_MISMATCH_OR_MISSING_4LAYER_CE30_EVIDENCE_BUNDLE`)**:
  1. **4-Rail Settlement Router & Cross-Layer `Visa CE 3.0` Seal**: Block sub-`$5` machine calls on card rails and require every settlement to persist the chained 4-layer (`TAP + UCP + AP2 + Rail`) cryptographic receipt (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Protocol Stack Tree + 4-Layer Control Plane + Sequence)

### 3.1 4-Layer Enterprise Agentic Commerce Protocol Decision Tree
```mermaid
flowchart TD
    A[Enterprise Agentic Commerce Full-Stack Protocol Architecture] --> B{Which Architectural Layer Is Being Designed?}
    B -->|Layer 1: Edge Bot Attestation & WAF Traversal<br/>Proves trusted agent identity to merchant edge proxies| C["Visa TAP / Cloudflare Web Bot Auth<br/>(IETF RFC 9421 Ed25519 HTTP Signatures + 300s Nonce)"]
    B -->|Layer 2: Tool Transport, Catalog Discovery & Cart State<br/>Replaces brittle DOM scraping with deterministic cart schemas| D["Anthropic MCP + Google UCP / OpenAI ACP + Web IQ<br/>(MCP Tool Transport + UCP/ACP Checkout State Machine)"]
    B -->|Layer 3: Fiduciary Buyer Mandate & Prompt-Injection Isolation<br/>Binds human/policy approval to exact cart digest outside LLM| E["Google AP2 (SD-JWT+kb) + W3C FIDO2 SPC<br/>(Cryptographic checkout_hash Binding + AP2 §7.4 Breaker)"]
    B -->|Layer 4: Scoped Value Transfer & Multi-Rail Clearing<br/>Matches payment rail to ticket size & merchant capability| F["Stripe SPT / Visa VIC / Mastercard / JIT VCN / x402<br/>(SPT for Retail · VIC/MC for Card Rails · VCN for B2B · x402 <$5)"]
```

### 3.2 End-to-End 4-Layer Protocol Composition & Hash-Chaining Control Plane
```mermaid
flowchart LR
    subgraph Layer1_2["L1 Edge Identity (TAP) & L2 Cart Schema (MCP + UCP/ACP)"]
        L1["L1: RFC 9421 Visa TAP Signed HTTP Request"]
        L2["L2: Web IQ Grounding + UCP/ACP checkout_hash"]
    end

    subgraph Layer3["L3 Fiduciary Mandate Plane (Google AP2 + FIDO2 SPC)"]
        L3A["Gate 1 & 2: Verify TAP Sig & AP2 SD-JWT Binding<br/>Enforce AP2.checkout_hash == UCP.checkout_hash (HTTP 422/403)"]
        L3B["AP2 §7.4 Breaker: Block DOM Injection & Price Drift"]
    end

    subgraph Layer4["L4 Scoped Settlement & CE 3.0 Seal (SPT/VIC/VCN/x402)"]
        L4A["Gate 3: Retail->SPT | Network->VIC | B2B->VCN | <$5->x402<br/>Seal 4-Layer Visa CE 3.0 Evidence Bundle (HTTP 451)"]
        L4B["🏆 Historic 1,000th SVG & 450th Sandbox Achieved (-44% Loss)"]
    end

    L1 --> L2 --> L3A --> L3B --> L4A --> L4B
```

### 3.3 `TAP` Edge Attestation, `MCP/UCP` Cart Lock, `AP2` Mandate Verification & `SPT/x402` Settlement Sequence
```mermaid
sequenceDiagram
    autonumber
    participant USR as Buyer / Corporate Approver (FIDO2 Passkey)
    participant AGT as Commerce Agent (MCP + Microsoft Web IQ)
    participant CTL as 4-Layer Fiduciary Control Plane (AP2 + Rail Router)
    participant MRC as Merchant UCP/ACP Endpoint & Payment Rail

    AGT->>MRC: 1. [L1+L2] Send RFC 9421 Visa TAP-signed MCP call to lock UCP/ACP cart quote (anti-HTTP 422)
    MRC-->>AGT: 2. Return authoritative tax/shipping-inclusive checkout_hash = "sha256:9f8a..."
    USR->>CTL: 3. [L3] Sign Google AP2 Cart Mandate (SD-JWT+kb + FIDO2 SPC) bound to checkout_hash
    CTL->>CTL: 4. Verify AP2.checkout_hash == UCP.checkout_hash & budget ceiling outside LLM loop (anti-HTTP 403)
    CTL->>MRC: 5. [L4] Mint scoped Stripe SPT (or route <$5 to x402) & seal 4-layer Visa CE 3.0 bundle (HTTP 409)
```

---

## 4. 📊 4-Layer Enterprise Agentic Commerce Protocol Comparison Matrix

| Protocol Layer & Standards | Core Engineering Problem Solved | Cryptographic & Wire Primitives | Failure Mode if Omitted | Recommended Production Pairing |
| :--- | :--- | :--- | :--- | :--- |
| **L1 Edge Identity**: `Visa TAP` / `Cloudflare Web Bot Auth` | Distinguishes trusted transactional agents from malicious scrapers at the CDN/WAF edge | `IETF RFC 9421 HTTP Message Signatures` (`Ed25519`, `300s` window, single-use `nonce`) | Legitimate agent blocked with `HTTP 403` by WAF, or spoofed bots scalp inventory | Mandatory on all external merchant HTTP/MCP calls |
| **L2 Tool & Cart Session**: `Anthropic MCP` + `Google UCP` / `OpenAI ACP` + `Web IQ` | Replaces fragile DOM scraping with structured catalog, tax, shipping & cart state machines | `JSON-RPC 2.0 (MCP)` + `UCP / ACP Checkout JSON` + `RFC 9530 Digest` | Checkout breaks on UI redesigns or commits orders on stale search-cache prices | `MCP` transport + `UCP/ACP` cart schema + `Web IQ /v3/browse` |
| **L3 Fiduciary Mandate**: `Google AP2` + `W3C FIDO2 SPC` | Proves non-repudiable human/policy authorization of the exact cart outside the LLM prompt loop | `W3C Verifiable Credentials`, `SD-JWT+kb` & `WebAuthn Level 3 SPC` | Hidden DOM prompt injection tricks LLM into buying unauthorized items or draining funds | Mandatory gate prior to minting any L4 payment credential |
| **L4 Scoped Settlement**: `Stripe SPT` / `Visa VIC` / `Mastercard` / `JIT VCN` / `x402` | Executes merchant-locked, exact-cent value transfer without exposing raw `PANs` | `Stripe SPT`, `EMVCo Token + DTVV`, `ISO 8583 JIT VCN`, `EIP-3009 USDC` | Raw `PAN` leaks, cross-merchant token theft, or `$0.30` card fee on `$0.02` API calls | `SPT` (ACP), `VIC/MC` (Card rails), `JIT VCN` (B2B), `x402/MPP` (`<$5`) |

---

## 5. 🧪 Full-Stack 4-Layer Protocol Composition (`TAP + UCP + AP2 + SPT/x402`) Evaluation (7-Card Summary)

> **Provenance Metadata**: Metrics below are produced by the deterministic evaluator `evaluate_protocol_stack_1000th_svg_policy` in `lab/webiq_commerce_demo.py` (modeling a `$600,000/quarter` exposure pool across unsigned `WAF` blocks / stale cart price drift, unbound LLM payment-token minting via DOM prompt injection, and sub-`$5` card-rail fee bleed / un-chained `Visa CE 3.0` chargeback losses; `provenance: "synthetic"`, `independently_reproduced: false`; rail fees labeled `official_list_price`).

| Card ID | 7-Card Module | Key Quantitative Finding & Deterministic Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$600,000` quarterly protocol-conflation fraud, `WAF` block, micropayment fee bleed, and chargeback exposure pool, enabling the 4-Layer Orthogonal Protocol Stack reduces net cost to `$336,000`, **saving `$264,000/quarter` (`-44.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks unsigned `TAP` or ungrounded `UCP/ACP` cart calls (`HTTP 422`), vetoes minting `SPT/VIC` tokens without a matching `AP2 checkout_hash` (`HTTP 403`), and halts sub-`$5` card routing or missing 4-layer `CE 3.0` bundles (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (missing `RFC 9421 Visa TAP` edge signature or ungrounded `UCP/ACP` cart schema), `HTTP 403` (minting an `SPT / VIC` payment token without verifying `AP2.checkout_hash == UCP.checkout_hash`), `HTTP 451` (routing sub-`$5.00` machine API calls to card rails or omitting the chained 4-layer `Visa CE 3.0` evidence bundle), and `HTTP 409` (🏆 Historic 1,000th Architecture SVG & 450th Interactive Policy Sandbox dual major milestone confirmation!). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Displays the `ProtocolStack1000thSvgPolicyInput` contract and 4-layer hash verifier. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | Across 100 replay attacks, DOM price injections, cross-merchant token swaps, and friendly-fraud disputes, unauthorized spend and broken dispute proofs remain `0.0%`. |
| **Card 6** | `6/7 · LATENCY` | `Ed25519 TAP` verification, `UCP ↔ AP2` digest check, and 4-rail routing execute in P95 `< 1.8ms`. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All enterprise Agentic Commerce architectures; **Not for**: Offline non-transactional text summarization. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Layers 1 & 2 (`Visa TAP` + `MCP / UCP / ACP` + `Web IQ`)**: Sign all outbound agent requests with `IETF RFC 9421 (Visa TAP)` and lock a live `Web IQ`-grounded `UCP/ACP` `checkout_hash` (preventing `HTTP 422`).
- [ ] **Layer 3 (`Google AP2` + `FIDO2 SPC`)**: Verify `AP2.checkout_hash == UCP.checkout_hash` inside a deterministic fiduciary control plane outside the LLM prompt loop before minting any payment token (preventing `HTTP 403`).
- [ ] **Layer 4 (`Stripe SPT / VIC / JIT VCN / x402` + `Visa CE 3.0`)**: Route sub-`$5` calls to `x402/MPP`, retail to `SPT/VIC`, and B2B to `JIT VCN`, sealing all 4 layer digests into an immutable `Visa CE 3.0` dispute bundle (preventing `HTTP 451`).
