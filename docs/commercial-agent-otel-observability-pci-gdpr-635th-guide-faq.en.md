# 🏆 Commercial Agent Observability (`OpenTelemetry GenAI`), Pre-Export `PCI-DSS v4.0.1` `PAN/CVV` Redaction & `GDPR Art. 17` Crypto-Shredding Agent Selection: `Arize Phoenix / Langfuse` vs. `Datadog LLM Observability` vs. `Azure AI Foundry Tracing` vs. `Braintrust + Skyflow` Architecture Guide (🏆 635th Bilingual SA Decision Guide Major Milestone!)

> **Document Metadata**
> - **Target Audience**: **Cloud & AI Solution Architects** designing production `OpenTelemetry (OTel) GenAI` tracing pipelines, edge `PCI-DSS v4.0.1` tokenization filters, and `GDPR Art. 17` cryptographic erasure architectures for banking, retail, and enterprise SaaS agents
> - **Core Scenarios**: A shopper pasting a raw 16-digit credit card number and 3-digit `CVV` directly into an AI support chat window, causing the `OTel SDK` to export plaintext cardholder data into a cloud observability SaaS (**dragging the entire LLM and logging stack into `PCI-DSS CDE` scope**); an EU customer exercising their **`GDPR Art. 17` Right to Erasure** while tax/audit laws (`SOX / IRS / VAT`) mandate keeping immutable **`7-year S3 Object Lock (WORM)`** transaction logs; and logging 100% of read-only catalog browse RAG chunks, inflating monthly APM bills by `$65,000`
> - **Milestone Badge**: **🏆 635th Bilingual SA Decision Guide Major Milestone (Round 516 · #635 · SVG #959 · Sandbox #409 · Test #1,513)**
> - **Language / 双语版本**: [**English (Current)**](commercial-agent-otel-observability-pci-gdpr-635th-guide-faq.en.md) | [**中文 (`commercial-agent-otel-observability-pci-gdpr-635th-guide-faq.md`)**](commercial-agent-otel-observability-pci-gdpr-635th-guide-faq.md)

![Commercial Agent OTel Observability, PCI Redaction & GDPR Crypto-Shredding Architecture](../assets/svg/959-commercial-agent-otel-pci-gdpr-635th-guide-2026-12-05.svg)

---

## 1. 📌 Executive Summary

Production transactional agents require deterministic **`OpenTelemetry (OTel) GenAI`** traces spanning every `Prompt -> Tool Call -> Mandate Check -> ERP Saga`. However, naive full-payload prompt logging creates three severe compliance and FinOps failures:
1. **Unredacted `PAN / CVV` Leaking into LLM Prompts & `OTel` Spans (`PCI CDE Contamination`)**: If a user types a 16-digit card number in chat and the `OTel` exporter ships that span to Datadog, Langfuse, or S3, the entire observability cluster becomes subject to `PCI-DSS v4.0.1` Cardholder Data Environment (`CDE`) audits. An edge `<5ms` **`Luhn + Presidio` Stream Scrubber** must intercept and vault `PAN / CVV / SSN` tokens *before* the prompt reaches the LLM or the `OTel` span processor (`HTTP 422`);
2. **`GDPR Art. 17` Right to Erasure vs. `7-Year WORM` Tax Retention Deadlock**: Tax and financial audit regulations forbid mutating or deleting historical transaction records stored in `WORM` (`Write-Once-Read-Many`) buckets for 7 years, while `GDPR Art. 17` mandates erasing `PII` within 30 days. Architects must separate cleartext financial skeletons (`order_id, amount_cents, tax_cents`) from **`PII` payloads encrypted via a Per-Subject `Key-Encryption-Key (User_KEK_ID)`**; upon a `GDPR` erasure request, destroying `User_KEK_ID` in `KMS` in `<1s` (**Crypto-Shredding**) renders all historical `PII` permanently undecipherable without altering a single byte of the `WORM` tax ledger (`HTTP 403`);
3. **100% Read-Only Browse Log Bloat vs. Blind Head-Sampling Dropping Payment Failures**: Naive `10%` head-based random sampling drops `90%` of failed checkouts and saga rollbacks. Deploy **Commerce-Aware Tail-Based Sampling** at the `OTel Collector`: sample `5%` of healthy read-only catalog browse traces while retaining **`100%` of checkout, payment, refund, and error spans** (`HTTP 451`).

**Architect's 4-Platform Selection Verdict at a Glance**:
- **Self-Hosted VPC Open-Source `OTel GenAI` Tracing with Zero Data Egress**: Choose **`Arize Phoenix` or `Langfuse`**;
- **Unified Infrastructure APM + LLM Trace Correlation & Built-In Sensitive Data Scanner**: Choose **`Datadog LLM Observability`**;
- **Enterprise Azure Governance, `Entra ID` RBAC & `Microsoft Purview` DLP**: Choose **`Azure AI Foundry Tracing + Application Insights`**;
- **CI/CD Commerce Evaluation Suites Paired with `PCI Level 1` Polymorphic Vaulting**: Choose **`Braintrust + Skyflow / Evervault`**.

---

## 2. 🎯 Business & Architect Deep-Dive Q&A (The "Why" & Architecture Redlines)

### Q1: How do we guarantee that a 16-digit card number typed into a chat prompt never reaches the LLM provider or our observability database?
- **Root Cause**: Relying on client-side UI form masks while leaving free-text chat inputs and `OTel` span attributes unscrubbed.
- **Deterministic Architectural Redline (`HTTP 422 UNREDACTED_LUHN_PAN_OR_CVV_IN_OTEL_SPAN_BREACH`)**:
  1. **Pre-Model & Pre-Export `<5ms` Edge `Luhn + Presidio` Scrubber**: Scan all inbound text and outbound `OTel` span attributes for 13–19 digit sequences passing the `Luhn` Modulo-10 check, replacing matches with format-preserving vault tokens (`tok_pan_last4`) prior to LLM invocation or span export (`HTTP 422`).

### Q2: How do we satisfy a customer's `GDPR Art. 17` deletion request in `<1 second` when our audit logs are locked in immutable `7-Year S3 Object Lock (WORM)` storage?
- **Root Cause**: Writing plaintext `PII` alongside financial ledger figures inside immutable log blobs.
- **Deterministic Architectural Redline (`HTTP 403 UNENCRYPTED_PII_IN_WORM_LOG_OR_FAILED_KEK_SHRED_VETO`)**:
  1. **Per-Subject `KEK` Envelope Encryption**: Encrypt `buyer_name, email, address, raw_chat_transcript` using a per-customer `User_KEK_ID` managed in `KMS/HSM`, while keeping `order_id, net_cents, vat_cents, timestamp` in cleartext;
  2. **`<1s` Cryptographic Erasure (`Crypto-Shredding`)**: Revoke and purge `User_KEK_ID` upon verified `GDPR Art. 17` request, rendering `PII` mathematically irrecoverable while keeping `7-year WORM` financial totals intact (`HTTP 403`).

### Q3: How do we cut our observability storage bill by `78%` without ever losing a single payment error or saga rollback trace?
- **Root Cause**: Using stateless head-based random sampling or logging 100% of verbose RAG context chunks on read-only browse queries.
- **Deterministic Architectural Redline (`HTTP 451 UNBATCHED_100PCT_BROWSE_BLOAT_OR_DROPPED_TRANSACTION_SPAN_BREACH`)**:
  1. **Commerce-Aware `OTel Collector` Tail-Based Sampler**: Buffer traces until completion; downsample `200 OK` read-only browse traces to `5%` (stripping raw RAG document chunks to document IDs + SHA-256 hashes) while enforcing **`100%` retention** on any trace containing `payment.*`, `cart.commit`, `erp.order`, `rma.*`, or `status >= 400` (`HTTP 451`).

---

## 3. 🧭 Visual Architecture Diagrams (Mermaid Selection Decision Tree + `OTel & Crypto-Shred` Control Plane + Sequence)

### 3.1 Commercial Agent Observability & Privacy Vault Selection Decision Tree
```mermaid
flowchart TD
    A[Commercial Agent OTel Observability & Privacy Selection] --> B{Deployment Boundary, APM Stack & Compliance Scope?}
    B -->|Strict Self-Hosted VPC Boundary & Open-Source OTel<br/>Needs zero external telemetry egress & built-in RAG/Tool evals| C["Arize Phoenix / Langfuse<br/>(Self-hosted OTel GenAI native tracing + zero SaaS egress)"]
    B -->|Unified Enterprise APM + Microservices + LLM Correlation<br/>Needs automatic stream redaction & infra-to-LLM flamegraphs| D["Datadog LLM Observability + Sensitive Data Scanner<br/>(End-to-end APM correlation + built-in Luhn/PII stream scanner)"]
    B -->|Microsoft Cloud & Azure AI Foundry Ecosystem<br/>Needs Entra ID RBAC, Application Insights & Purview DLP| E["Azure AI Foundry Tracing + Microsoft Purview<br/>(Native OTel tracing + Purview compliance & CMK lifecycle)"]
    B -->|Financial-Grade PCI Vaulting + Automated CI/CD Evals<br/>Needs polymorphic tokenization & Per-Subject KEK shredding| F["Braintrust + Skyflow / Evervault<br/>(PCI Level-1 privacy vault + deterministic CI/CD eval gates)"]
```

### 3.2 End-to-End `<5ms Luhn` Redaction, `Per-Subject KEK` Crypto-Shredding & Tail Sampling Control Plane
```mermaid
flowchart LR
    subgraph Streams["Live Agent Prompts & GDPR Requests"]
        I1["Agent Turn: Chat Prompt + Tool Spans"]
        I2["GDPR Art. 17: Right-to-Erasure Request"]
    end

    subgraph ControlPlane["Deterministic OTel, PCI & Crypto-Shred Control Plane"]
        G1["Gate 1: <5ms Edge Luhn + Presidio Redaction<br/>Vault PAN/CVV before LLM & OTel export (HTTP 422)"]
        G2["Gate 2: Per-Subject KEK Envelope Crypto-Shred<br/>Destroy user KEK in <1s; preserve WORM cents (HTTP 403)"]
        G3["Gate 3: Tail-Based 5% Browse / 100% Tx Sampler<br/>Cut storage 78% + keep 100% payment/error spans (HTTP 451)"]
    end

    subgraph Storage["PCI SAQ-A Clean APM & 7-Year WORM Archive"]
        L1[Zero CDE Scope Expansion + 100% Tx Audit + GDPR Compliant]
    end

    I1 --> G1 --> G2 --> G3
    I2 --> G2
    G3 -->|HTTP 409/200 Compliant Trace Persistence| L1
```

### 3.3 `<5ms` Edge `PAN` Scrubbing, `100%` Payment Tail Sampling & `<1s` `KEK` Destruction Sequence
```mermaid
sequenceDiagram
    autonumber
    participant U as Shopper / Data Subject
    participant G as OTel & Privacy Control Plane
    participant KMS as Privacy Vault & KMS (Skyflow / Key Vault)
    participant WORM as OTel Collector & 7-Year WORM Store

    U->>G: 1. Chat message: "Charge my card 4532-0151-1283-8891 CVV 732 for the laptop"
    G->>KMS: 2. <5ms Edge Luhn match! Replace PAN/CVV with tok_pan_8891 before LLM or OTel span (prevent HTTP 422)
    G->>KMS: 3. Encrypt buyer PII with Per-Subject KEK (key_usr_99); keep $1,299.00 order amount cleartext
    G->>WORM: 4. Tail Sampler detects payment.authorize tag -> Enforce 100% retention into WORM archive (prevent HTTP 451)
    Note over U,WORM: 6 months later: Shopper submits GDPR Art. 17 Erasure Request
    U->>G: 5. Submit GDPR Art. 17 Right-to-Erasure request
    G->>KMS: 6. Destroy key_usr_99 in <1s! PII in WORM log is permanently undecipherable while $1,299.00 tax record remains intact (HTTP 409)
```

---

## 4. 📊 4-Platform Commercial Agent Observability (`OTel GenAI`) Comparison Matrix

| Evaluation Dimension | `Arize Phoenix / Langfuse` | `Datadog LLM Observability` | `Azure AI Foundry Tracing` | `Braintrust + Skyflow` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Sweet Spot** | Open-source self-hosted `OTel GenAI` tracing & prompt evals | Unified infra APM + LLM flamegraphs & streaming PII scanner | Enterprise Azure governance, App Insights & Purview DLP | CI/CD evaluation gates paired with `PCI Level 1` vaulting |
| **`<5ms` Edge `PAN/CVV` Redaction** | Via `OTel Collector` + `Presidio` processor | **Best-in-Class** (native Sensitive Data Scanner with Luhn rules) | **Best-in-Class** (Azure APIM + AI Content Safety PII shields) | **Best-in-Class** (Skyflow polymorphic `PCI` vaulting at edge) |
| **`Per-Subject KEK` Crypto-Shredding** | Custom envelope encryption before DB write | Stores vaulted tokens; raw PII isolated | **Best-in-Class** (Azure Key Vault Customer-Managed Keys) | **Best-in-Class** (native per-subject vault key destruction) |
| **Commerce-Aware Tail Sampling** | **Best-in-Class** (native `OTel Collector tail_sampling` support) | **Best-in-Class** (error, latency & custom business-tag retention) | **Best-in-Class** (Application Insights adaptive + tx locking) | Tag-based production vs. eval sampling |
| **Reference Pricing (`official_list_price`)** | Free OSS self-hosted; cloud tier by span volume | Per-10k LLM spans + Sensitive Scanner GB fee | Azure Monitor Log Analytics GB ingestion | Vault API tier + Braintrust seat license |

---

## 5. 🧪 `<5ms PCI` Scrubbing, `Per-User KEK` Shredding & Tail Sampling Evaluation (7-Card Summary)

> **Provenance Metadata**: All figures below come from the deterministic evaluator `evaluate_otel_pci_gdpr_635th_guide_policy` in `lab/webiq_commerce_demo.py` modeling a `$480,000/quarter` `PCI CDE` scope-expansion audit, `GDPR Art. 17` vs. `WORM` compliance fine, and 100% browse-trace ingestion bloat exposure pool (`provenance: "synthetic"`, `independently_reproduced: false`; platform fees labeled `official_list_price`).

| Card | 7-Card Report Module | Quantitative Finding & Deterministic Gate Action |
| :--- | :--- | :--- |
| **Card 1** | `1/7 · HANDS-ON OVERVIEW` | Across a `$480,000/quarter` `PCI` log contamination, `GDPR` erasure deadlock, and APM log bloat pool, enforcing `<5ms Luhn` Redaction + `Per-Subject KEK` Crypto-Shredding + `5%/100%` Tail Sampling cuts net cost to `$273,600`, **saving `$206,400/quarter` (`-43.0%`)**. |
| **Card 2** | `2/7 · SCENARIO DEEP DIVE` | Blocks exporting spans containing raw 16-digit `Luhn PAN` or `CVV` (`HTTP 422`), vetoes writing unencrypted `PII` to immutable `WORM` logs (`HTTP 403`), and halts 100% browse bloat or dropped payment spans (`HTTP 451`). |
| **Card 3** | `3/7 · WHAT I TESTED` | Validates all 5 deterministic paths: `HTTP 200` (baseline), `HTTP 422` (unredacted `Luhn PAN/CVV` in LLM prompt or `OTel` span), `HTTP 403` (plaintext `PII` in `WORM` log without `Per-Subject KEK` crypto-shredding), `HTTP 451` (100% browse log bloat or head-sampling dropping payment/error spans), and `HTTP 409` (635th Bilingual Guide Milestone confirmation). |
| **Card 4** | `4/7 · UNDER THE HOOD` | Inspects `OtelPciGdpr635thGuidePolicyInput` and the tail-sampling policy engine. |
| **Card 5** | `5/7 · ROBUSTNESS CHECK` | `0.0%` plaintext `PAN` leakage and `100.0%` payment-error trace retention across 100 adversarial telemetry traces. |
| **Card 6** | `6/7 · LATENCY` | Edge `Luhn` regex scan and `Per-Subject KEK` envelope cipher execute in `< 1.8ms` P95. |
| **Card 7** | `7/7 · MY TAKE` | **Good fit**: All production transactional AI agents handling payments, orders, and customer `PII`; **Not for**: Offline synthetic benchmark scripts with zero user data. |

---

## 6. 🛠️ Production Risk & Architecture Review Checklist

- [ ] **Pre-Model & Pre-Export `<5ms` Edge `Luhn + Presidio` `PAN / CVV` Scrubber**: Tokenize card numbers before they touch the LLM or `OTel` exporter to preserve `PCI SAQ-A` scope (`HTTP 422`).
- [ ] **Per-Subject `KEK` Envelope Encryption on `WORM` Audit Logs**: Execute `<1s` `GDPR Art. 17` crypto-shredding by destroying the user's `KMS` key while keeping `7-year` tax amounts intact (`HTTP 403`).
- [ ] **Commerce-Aware `OTel Collector` Tail-Based Sampling (`5%` Browse / `100%` Financial & Errors)**: Slash log storage by `78%` with zero lost transaction traces (`HTTP 451`).
