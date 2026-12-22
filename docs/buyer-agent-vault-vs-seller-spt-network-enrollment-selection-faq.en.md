# Buyer-agent Vault versus seller SPTs: enrollment, purchase authority and servicing ownership

[中文](buyer-agent-vault-vs-seller-spt-network-enrollment-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/buyer-agent-vault/index.en.html)

## ① Summary: buyer-platform provisioning is not seller payment acceptance

**Choose by the role you operate, not by the shared word “token.”** Stripe Vault for agents supports buyer-agent platforms obtaining network-backed payment credentials. Seller shared payment tokens grant a particular seller's Stripe profile scoped payment access. Direct Visa Intelligent Commerce or Mastercard Agent Pay participation is another onboarding and commercial integration choice; it is not automatically conferred by publishing a shopping tool. These paths can participate in one purchase but do not have interchangeable authority, lifecycle or servicing responsibilities. [S1–S5]

Stripe's official Vault announcement is dated **2026-12-18**. The agentic-token documentation says **select users in private preview**; the announcement does not establish when that preview started, a GA date, universal acceptance or a production SLA. Its example uses `2026-12-16.preview`; seller-SPT examples use `2026-09-30.preview`. Confirm the version and features actually enabled for the account. Do not copy the seller-SPT supported-country list onto the Vault preview. Evidence accessed **2026-12-23 BJT**; official primary-source bodies were read in this research.

The **synthetic case** is a retail or business-travel shopping assistant selecting among independent merchants. A merchant may support a seller SPT; another may accept a network-backed agent payment only through an approved checkout integration; a third may require buyer handoff. The agent must not infer acceptance or authority from a card logo. This topic concerns the **buyer-platform/seller role boundary and network enrollment**, not referral-fee invoicing, recurring-payment cadence or cryptographic internals. No credentials were collected and no payment operation was executed.

This is an original architecture-readiness study, not a measured model/commercial benchmark: `provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain explicit `null`.

## ② Q1 / Q2 / Q3: establish role, acceptance and lifecycle before choosing a route

### Q1: what does Vault add if seller SPTs already exist?

Seller SPTs grant access to **a seller's Stripe profile**, subject to currency, amount and expiry limits. The seller can use the permitted Stripe flow or, when configured and contractually permitted, a third-party processor route. Stripe documents one-time resolution for that seller route. Payment processing, reporting and refunds follow the resulting payment integration. A tool accepting an SPT is not a new merchant-acquiring agreement. [S3]

Vault's agentic tokens are bound to **the agent platform**, not an individual merchant. Stripe documents enrolling the platform with each network and obtaining network token requestor IDs on its behalf. The buyer's approved purchase has seller and spending details; platform binding does not mean unrestricted cross-merchant spending. Current documentation supports Visa and Mastercard cards, with access limited to the private preview. Other networks mentioned as future additions are not current supported capabilities. [S1][S2]

This is not “one SPT works everywhere.” Similar object names conceal different recipient roles. Persist `integration_route` and `role_owner` with every purchase rather than dispatching by token-string shape. Use official providers/libraries for payment implementation; keep payment credentials outside model context, chat history and general telemetry.

### Q2: does using Vault remove network onboarding or guarantee checkout completion?

**It changes who performs the network integration; it does not eliminate prerequisites.** Stripe says it enrolls the platform and provisions network requestor IDs. Confirm private-preview admission, legal terms, supported funding source, buyer geography, merchant/acquirer acceptance and the exact checkout integration. The buyer may still need hosted identity verification. Returning to the application from that flow is not proof of success; retrieve current provider state before continuing. [S2]

Direct Visa/Mastercard programs have their own enrollment, product and partner requirements. Compare those with Stripe-mediated access using an explicit responsibility matrix, not a claim that one route is cheaper or more widely accepted. This study does not establish direct-program approval for any hypothetical platform or an issuer/acquirer coverage percentage. The Mastercard primary announcement is dated **2025**, not a new December 2026 launch. [S4][S5]

The deterministic control plane should bind approval to seller, order/quote version, amount, currency, expiry and permitted action. Reprice shipping/tax or a changed seller before executing. A provider budget ceiling is a technical limit, not permission to spend the entire remaining amount or substitute another merchant.

### Q3: can revocation, reservation or payment submission be treated as settlement?

**No.** For Vault's issued-token flow, the documented provider status describes credential availability. It does not prove that the merchant captured a payment, accepted an order or issued a travel ticket. The documentation allows multiple resolutions within the approved mandate's remaining reserved amount; that differs from one-time seller-SPT resolution. Do not reuse the retry/lifecycle rules of one route for the other. [S2][S3]

Revoking the Vault SPT stops **future resolution**, not credentials already returned or the underlying agentic token. A user pressing “cancel” therefore requires an order/payment reconciliation workflow. Stop new submissions, inspect the existing merchant order and PSP transaction, and use the original owner's cancellation/refund process where appropriate. Do not promise that revocation canceled a merchant purchase. [S2]

Maintain separate states for `approval`, `credential_availability`, `payment`, `merchant_order` and `servicing`. On timeout, resolve the existing attempt through references and status queries; do not immediately mint a new purchase identity or send a second route. Seller-SPT Stripe processing has documented PaymentMethod-style reporting/refunds; equivalent Vault-specific dispute allocation, refund ownership, fees and liability were **not fully established** by the sources read. Name an operational owner and obtain written contractual answers before launch.

## ③ Three diagrams: role decision, end-to-end architecture and purchase authorization

These are logical responsibility boxes, not invented vendor icons. The text explains every branch without depending on color.

### Route decision tree

The platform role and actual merchant acceptance determine the path; unresolved prerequisites require handoff.

```mermaid
flowchart TD
    A["Synthetic shopping proposal"] --> B{"Which role do we operate?"}
    B -->|Seller integration| C["Check seller-scoped SPT eligibility and profile"]
    B -->|Buyer-agent platform| D{"Approved Vault preview or direct network enrollment?"}
    D -->|No or unknown| H["Buyer handoff; no autonomous payment"]
    D -->|Yes| E{"Merchant checkout accepts this exact route?"}
    E -->|No or unknown| H
    E -->|Yes| F["Validate buyer approval, quote, seller and limits"]
    C --> F
    F --> G{"Provider readiness and business authority current?"}
    G -->|No or changed| H
    G -->|Yes| I["One authorized attempt; reconcile payment and order"]
```

### End-to-end architecture

The payment data plane is isolated from model memory. One route is selected per authorized attempt; the parallel boxes are alternatives, not duplicate submissions.

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Buyer"] --> A["Agent: compare and propose"]
        A --> P["Identity, policy, quote and approval"]
        M["Merchant capability registry"] --> P
    end
    subgraph DP["Payment and order data plane"]
        P --> J["Attempt ledger and outbox"]
        J --> R["Deterministic route adapter"]
        R --> V["Approved Vault agent integration"]
        R --> S["Seller-scoped SPT integration"]
        R --> N["Approved direct network integration"]
        V --> C["Merchant checkout and payment owner"]
        S --> C
        N --> C
        C --> E["Status events and query reconciliation"]
        E --> J
        E --> O["Order, fulfillment and servicing ledger"]
    end
    O --> H["Human exceptions and buyer status"]
    H --> U
```

### Authorization and order sequence

Hosted buyer verification remains with the provider. A successful provider readiness check precedes, but does not replace, merchant-order evidence.

```mermaid
sequenceDiagram
    participant B as Buyer
    participant A as Agent
    participant P as Policy and approval service
    participant V as Approved payment provider
    participant M as Merchant checkout
    participant L as Attempt and servicing ledger
    A->>P: Seller, current quote and proposed action
    P-->>B: Explain route, total, expiry and cancellation limits
    B->>P: Approve exact purchase scope
    P->>L: Persist approved scope and unique attempt
    P->>V: Request authorized provider workflow
    opt Provider requires hosted verification
        V-->>B: Official verification flow
        B->>V: Complete verification
        P->>V: Retrieve current readiness state
    end
    alt Current approval and provider readiness confirmed
        P->>M: Submit once through approved adapter
        M-->>L: Payment reference and order state
        L->>M: Reconcile unknown or later outcomes
        L-->>B: Distinct payment, order and servicing status
    else Readiness unknown or quote changed
        P-->>B: Pause and request review or handoff
    end
```

## ④ Comparison matrix: select a responsibility model, not an acceptance claim

| Route | Fit | Integration | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Vault for agents | Buyer-agent platform building its own payment experience | Stripe private-preview account, profile, network enrollment through Stripe, approved API version | Visa/Mastercard support as documented; buyer verification, acceptance and servicing contract need confirmation | Platform-bound credential provisioning; merchant still owns its order/payment acceptance | Preview/processing/network/operations terms to verify; no universal numeric fee established |
| Seller SPT with Stripe processing | Seller already integrating agent-originated purchases with Stripe | Seller profile, scoped grant and PaymentIntent-based acceptance | Seller/country eligibility; limits and expiry; payment status not order completion | Seller-scoped grant; resulting PaymentMethod reporting/refund behavior | Merchant agreement plus any separately contracted referral fees; no automatic equivalence with Vault pricing |
| Seller SPT with third-party processor | Seller with a configured, approved external processor integration | One-time seller resolution, provider configuration, PCI responsibilities and payment reporting | Consumed/unknown resolution must not trigger blind retries; external processing/refund ownership | Credential delivery and processing are separate responsibilities | Processor, configuration, compliance and reconciliation costs |
| Direct Visa/Mastercard program integration | Platform with network relationships and operational capacity | Program-specific onboarding, approved partners and acceptance integration | Enrollment, issuer/acquirer coverage, geography and liability cannot be assumed | Network participation is not a merchant checkout/cart standard | Negotiated program/partner terms and internal engineering/operations |
| Buyer checkout handoff | No approved automated route, changed approval or unresolved servicing | Merchant's supported checkout with buyer confirmation | More user steps; retain order correlation and avoid duplicate payment | Explicitly stops agent payment authority; not a failed safety mechanism | Existing checkout costs plus support/abandonment measurement, currently unmeasured |

MCP/A2A can expose application capabilities but do not grant network enrollment, buyer payment authority or merchant acceptance. No cheapest/fastest/widest-coverage winner is established here.

## ⑤ Cost and benefit: isolate official terms from synthetic budgeting

The [seven-card report](../reports/2026-12-22-commerce-selection/buyer-agent-vault/index.en.html) is synthetic architecture review. `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`; robustness cases are proposed, not executed.

- `C_route = F_contract + C_enrollment + C_integration_amortized + Σ(N_operation_i × p_operation_i) + C_compliance + C_support + C_reconciliation`. Budget counts are synthetic assumptions, not traffic observations. Distinguish provisioning, queries, merchant payment processing and servicing operations; one purchase is not necessarily one billable call.
- `C_portfolio = Σ(C_enabled_route) + C_routing_governance + C_cross_route_exception`. Two supported routes add operational complexity; they do not justify submitting both for the same purchase.
- `Expected_net_value = Verified_incremental_contribution + Verified_avoided_work - Incremental_route_cost - Verified_loss`. Do not insert vendor-wide uplift claims as locally measured conversion or payment-success improvements. The Vault announcement includes promotional aggregate figures that this study does not reproduce or adopt.
- `O_unresolved = O_previous + New_approved_obligations - Confirmed_satisfied_or_canceled_obligations`. Revoking future credential access does not reduce a merchant obligation without order/payment evidence.
- Track `T_buyer_review`, `T_provider_readiness`, `T_merchant_response` and `T_reconciled_order` separately. No production timing, SLA or acceptance rate was measured.

**Official price lists:** no numeric Vault/private-preview or direct-network price was verified. Obtain written entity-, region-, route- and volume-specific terms. Any official merchant-processing list price must be labeled separately from Vault enrollment/service terms and synthetic usage. A missing fee is **unknown, not zero**.

## ⑥ Launch checklist and official sources

- [ ] Confirm buyer-platform versus seller role and record the precise route.
- [ ] Verify private-preview admission and enabled API version; do not claim GA.
- [ ] Confirm Stripe-mediated or direct network enrollment and named responsibilities.
- [ ] Validate funding source, brand, geography and merchant/acquirer acceptance separately.
- [ ] Bind approval to seller, quote version, total, currency, permitted action and expiry.
- [ ] Preserve hosted verification and re-read current provider status after redirect.
- [ ] Keep credentials out of prompts, transcripts, screenshots and general telemetry.
- [ ] Enforce unique attempts, outbox recovery and status queries for unknown outcomes.
- [ ] Apply route-specific lifecycle rules; do not transfer seller one-time resolution semantics to Vault.
- [ ] Explain that revocation does not cancel already issued credentials or merchant orders.
- [ ] Assign cancellation, refund, dispute, reporting and customer-support ownership in writing.
- [ ] Plan sandbox cases for changed totals, expiry, verification, duplicate events, revocation after submission and merchant timeout.
- [ ] Distinguish official fees, negotiated terms and synthetic usage; keep all unmeasured KPIs null.
- [ ] Obtain architecture, compliance and commercial review before any production enablement.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Stripe Vault announcement, dated 2026-12-18](https://stripe.com/gb/blog/introducing-stripe-vault): announcement, agent integration and processor flexibility; not preview-start or universal-availability proof.
- **S2** [Stripe agentic tokens](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens): private preview, platform/network enrollment, buyer approval, readiness and revocation boundary. Rolling documentation; account-enabled preview version controls.
- **S3** [Stripe shared payment tokens, seller view](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=seller): seller profile, region list, one-time external resolution and processing/reporting behavior.
- **S4** [Visa Intelligent Commerce getting started](https://developer.visa.com/docs/visa-intelligent-commerce/docs-getting-started): direct program onboarding context; not evidence of this platform's admission.
- **S5** [Mastercard Agent Pay official 2025 announcement](https://investor.mastercard.com/investor-news/investor-news-details/2025/Mastercard-Unveils-Agent-Pay-Pioneering-Agentic-Payments-Technology-to-Power-Commerce-in-the-Age-of-AI/default.aspx): program positioning and partner context, not a December 2026 launch or universal contract.

AI-assisted original synthesis. No bulk source copying, private customer data or credential operations. Human review remains required for product, legal and commercial commitments.
