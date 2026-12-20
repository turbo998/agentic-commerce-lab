# B2B RFQ: selection from supplier evidence to budget authority

**Language**: English | [中文](b2b-rfq-evidence-budget-authority-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 2  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/procurement/index.en.html)  
**Evidence**: Official sources and `synthetic` procurement cases. Savings, approval efficiency and production payment outcomes are `not_measured`.

## ① 📌 Selection conclusions

**Supplier comparison is an information decision; purchase approval is an enterprise authority decision; payment is fund execution.** Do not collapse them into one model tool call. The lowest quote does not imply an approved budget.

- **Existing Dynamics 365 or SAP procurement**: Keep requisition, approval and PO lifecycles. The agent supplies evidence and recommendations rather than a shadow approval ledger.[S1][S2]
- **Long-tail online purchases under an approved budget**: Virtual cards can add card-level controls, but require separate enterprise budget reservations, supplier identity checks and reconciliation.
- **Integrated Stripe sellers**: Evaluate seller-scoped SPTs. SPTs, network agentic tokens, Visa VIC and Mastercard Agent Pay are not mutually exclusive products at one layer.
- **Preliminary contract review**: Return source location, original text, risk category and recommendations. Material liability, indemnity, data-processing and renewal clauses require legal review; never claim completed legal approval.

**Capability watch**: Stripe's retrieved agentic-token documentation contains a `2026-12-16.preview` API example. SPT amount reservations can support multiple resolves with single-use cryptograms, but the capability remains **private preview**. Revoking the SPT does not revoke credentials already returned.[S3] An example API version is not a publication date or proof of general availability.

## ② 🎯 Business and architect Q&A

### Q1: Why not order immediately from the lowest-price supplier?

Normalize specifications, volume tiers, taxes, shipping, currency, delivery, warranty, payment terms and quote expiry. Compare **comparable total cost**, not the smallest extracted number. Missing fields make a quote incomparable, not zero-cost.

Persist supplier legal identity, document version, validity and original evidence. Public websites support sourcing; formal quotes, contracts and governed supplier records support approval. Bank-account changes require an independent verification channel, not email content or an LLM summary.

### Q2: How do Copilot Studio, custom code and SAP-native sourcing differ?

Copilot Studio suits internal RFQ assistance, evidence collection and existing approval entry points. Connectors use user credentials by default, but verify actual permissions and actions.[S6] Dynamics 365 supports whole-requisition or line-level reviews; all line reviews must finish before overall approval.[S1]

SAP Business Network quote automation supports configurable routing, bid-return scope and auto-award options.[S2] Procurement policy determines whether auto-award is appropriate; this study does **not** assert that SAP always requires manual approval. SAP evidence here is an official indexed excerpt; the direct page returned an application shell. Verify the tenant and documentation version before launch.

Foundry with LangGraph or Semantic Kernel suits cross-system normalization and compensation. The team owns identity adaptation, durable state and operations. Foundry management permission, runtime endpoint access and downstream tool authority are separate boundaries.[S7]

### Q3: Why is a virtual card not an atomic enterprise budget ledger?

Stripe Issuing documents best-effort spend aggregation with delays of up to 30 seconds; later fees can also exceed a spending limit.[S4] Network spend statistics cannot enforce atomic balances across concurrent procurement agents.

Atomically reserve against a **budget account and approved purchase version** in the enterprise service. Reassess changed amounts, FX and validity. An unknown authorization retains its reservation until readback; capture and verified cancellation events drive settlement or release. Keep an exception reconciliation queue.

Stripe documents a two-second real-time authorization response window with a configured timeout outcome.[S5] Use approved facts and deterministic rules on that path, **not a live LLM contract review**. Explicitly configure the timeout policy.

## ③ 🧭 Visual architecture

Select according to existing enterprise approval authority.

```mermaid
flowchart TD
    A["Procurement agent"] --> B{"ERP procurement approval exists?"}
    B -->|Yes| C["Reuse requisition / approval / PO; add evidence"]
    B -->|No| D{"Budget and payment ownership defined?"}
    D -->|No| E["Sourcing advice only; no payment"]
    D -->|Yes| F["Governed budget reservation and supplier checks"]
    F --> G{"Supplier payment method"}
    G -->|Invoice terms| H["ERP accounts payable"]
    G -->|Card| I["Virtual card or integrated restricted payment"]
```

Separate evidence, enterprise budget control and payment tools.

```mermaid
flowchart LR
    R["Public sourcing + formal RFQ"] --> A["Comparable cost and clause review"]
    A --> E["Supplier master + legal/procurement approval"]
    E --> B["Atomic budget reservation"]
    B --> P["Version-bound purchase instruction"]
    P --> O["ERP PO / merchant order"]
    P --> C["Restricted credential / corporate card"]
    O --> L["Order-authorization-capture-invoice reconciliation"]
    C --> L
    L --> X["Void / refund / human exception queue"]
```

An unknown outcome does not restore available budget.

```mermaid
sequenceDiagram
    actor Approver
    participant Agent as RFQ agent
    participant ERP
    participant Budget
    participant Pay as Payment execution
    Agent->>ERP: Quote evidence and requisition
    ERP-->>Approver: Comparable terms, currency and supplier
    Approver->>ERP: Approve a specific requisition version
    ERP->>Budget: Atomically reserve approved budget
    Budget->>Pay: Restricted execution instruction
    Pay-->>Budget: Known result or outcome_unknown
    alt Unknown result
        Budget->>Pay: Read and reconcile original transaction ID
        Note over Budget: Do not release reservation early
    else Verified cancellation
        Pay->>Budget: Verifiable cancellation event
        Budget->>Budget: Release according to ledger rules
    end
```

## ④ 📊 Platform and payment matrix

| Option | Fit / layer | Integration effort | Risk controls and limits | Ecosystem / access | Fees / API cost |
|---|---|---|---|---|---|
| Dynamics 365 / SAP procurement | Requisition, sourcing, approval and PO | Reuse existing governance; customization remains | Enterprise signing authority and supplier master; tenant-specific | ERP and supplier networks | Licenses and project agreement, amounts unverified |
| Copilot Studio + connectors | Internal RFQ and approval assistance | Relatively lower; connectors and policies | Connector access does not authorize payment | Microsoft and supported third parties | License + flow runtime, `not_measured` |
| Foundry + custom code | Complex cross-ERP orchestration | Higher; own adapters and operations | Custom atomic budget and Saga, not an automatic platform guarantee | ERP / CRM / PSP adapters | Models + tools + operations, `not_measured` |
| Seller-scoped Stripe SPT | Restricted grant to an integrated seller | Seller profile and payment integration | Seller, currency, cap and expiry; payment-state handling remains | Documented countries and seller enrollment | Verify acquiring and service terms separately |
| Visa VIC | Network agentic credentials and instructions | Registration, certificates and certification for direct access | Network controls do not replace PO approval | Production VIC/TAP/VTS/VPP onboarding [S8] | No verified quote; not assumed free |
| Mastercard Agent Pay | Network trusted-agent payment | Partner and network onboarding | Public positioning: registered agents and network tokens | Indexed official product evidence only; full page returned 403 | Unverified, no inferred fee |
| PayPal Agent Toolkit | Wrapper around PayPal API tools | SDK and merchant API integration | Order/pay/refund tools are not budget approval; expose least privilege | Official toolkit includes orders, invoices and refunds [S9] | Account and regional agreement, unverified |
| Corporate budget virtual card | Issuer-side card controls | Card program, funding and authorization service | Card limits are not atomic budgets; merchant-ID controls may be preview [S4] | Issuer, merchant and geographic coverage require confirmation | Program, FX and operations, unverified |

These are **different layers** and can be combined. ERP governs purchasing authority; a toolkit adapts APIs; SPT grants restricted access; VIC and Agent Pay provide network capabilities; virtual cards add issuer controls.

## ⑤ 🧪 Cost and seven cards

```text
Comparable purchase cost = goods/services + tax + logistics + FX + funding cost
Complete agent cost = models + search + documents + integration + review + operations
Net procurement benefit = comparable control cost - comparable treatment cost
                          - incremental agent cost
No formal quotes or experiment denominator: not_measured, no savings percentage
```

Measure evidence collection, review waiting, budget reservation, execution and exceptions separately. Generating an RFQ is not completing procurement. Randomize by requisition, fix comparable specifications and supplier cohorts, and retain cancelled bids, payment failures and escalations.

The [seven-card report](../reports/2026-12-20-commerce-selection/procurement/index.en.html) preserves unknown outcomes and defines planned acceptance and perturbations. Vendor response windows are **documented constraints**, not locally measured end-to-end latency.

## ⑥ 🛠️ Launch checklist

- [ ] Compare specifications, quantities, delivered total, currency and validity.
- [ ] Never default incomparable terms to zero or approval.
- [ ] Material clauses retain original citations and legal signoff.
- [ ] Independently verify supplier bank-account changes.
- [ ] Bind approval to a requisition version and legal entity.
- [ ] Atomically reserve budget in the enterprise ledger.
- [ ] Unknown authorization retains its reservation until readback.
- [ ] No LLM waiting on the issuer authorization path; explicitly configure timeouts.
- [ ] SPT revoke is not mistaken for revoking returned credentials.
- [ ] Confirm production access, geography, fees and reconciliation ownership.

**Official sources, retrieved December 20, 2026 BJT**

- [S1 Dynamics 365 requisition workflow](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-requisitions-workflow); updated November 12, 2026.
- [S2 SAP Business Network quote automation](https://help.sap.com/docs/sap-business-network-for-procurement/quote-automation-configuration-and-integration-guide/about-configuring-quote-automation-in-sap-business-network); official indexed excerpt only; direct page body unavailable.
- [S3 Stripe agentic tokens](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens?locale=en-US); private preview; example version is not a release date.
- [S4 Stripe Issuing spending controls](https://docs.stripe.com/issuing/controls/spending-controls?locale=en-US).
- [S5 Stripe real-time authorizations](https://docs.stripe.com/issuing/controls/real-time-authorizations?locale=en-US).
- [S6 Copilot Studio connectors](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors).
- [S7 Foundry identity boundaries](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/identity-access-overview).
- [S8 Visa Intelligent Commerce onboarding](https://developer.visa.com/docs/visa-intelligent-commerce).
- [S9 Official PayPal Agent Toolkit](https://github.com/paypal/agent-toolkit).
- [Official Mastercard Agent Pay product page](https://www.mastercard.com/us/en/business/artificial-intelligence/mastercard-agent-pay.html); direct fetch returned 403; only indexed product claims used.

AI-assisted research; not legal advice, vendor certification or live payment validation.
