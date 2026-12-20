# Cross-category shopping agents: quote integrity and checkout selection FAQ

**Language**: English | [中文](retail-cross-category-quote-integrity-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 1  
**Audience**: Retail Cloud & AI Solution Architect  
**Evidence**: Official documentation and synthetic architecture cases; conversion, payment success and API latency are `not_measured`.  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [7-card readiness report](../reports/2026-12-20-commerce-selection/retail/index.en.html)

## ① 📌 Selection conclusions

**Resolve whether the complete bundle is purchasable and what the final total is before optimizing recommendation language.** Match variants, quantities, fulfillment and return conditions. Vector similarity does not prove compatibility; catalog prices do not establish the final tax-inclusive quote.

- **One Shopify merchant, short path to launch**: Retain merchant checkout. The agent selects and explains products and prefills the purchase; the buyer completes payment approval.
- **Multiple merchants or complex ERP workflows**: Use custom orchestration with separate quotes and order states per merchant. There is no inherently atomic multi-merchant cart.
- **Store staff and internal sales**: Copilot Studio with Dynamics 365 connectors can provide a governed work entry point. Price exceptions, orders and refunds still go through deterministic business services.
- **Approval boundary**: Substitution, a higher total, a changed merchant, fulfillment change or an expired discount invalidates the old approval. Automatic execution conditions come from buyer and merchant policy, not a model confidence threshold.

**Recent capability watch**: Shopify documents that, effective **2026-12-07**, Storefront API `cart.deliveryGroups` can include pickup groups and reflect delivery choices made in checkout.[S2] This is a recently documented capability, not an unverified December 20 announcement. Ship-and-pickup bundles must inspect every delivery group rather than just the first.

## ② 🎯 Business and architect Q&A

### Q1: Why can recommendation clicks improve without improving orders or margin?

Unavailable sizes, incompatible accessories and pickup restrictions can be discovered too late. Apply hard eligibility constraints first: sellable variant, deliverable region and authoritative compatibility evidence. Only then rank by relevance and expected margin. Missing compatibility evidence means “needs confirmation,” not an invented relationship.

Track **recommendation exposure, eligible-bundle exposure, final-quote approval, accepted orders, payment terminal states and contribution after returns** separately. A successful agent response is none of these.

### Q2: How do Cart MCP, Checkout MCP and a browser agent differ?

Cart MCP supports exploratory conversations with estimated totals. Checkout MCP manages a checkout session from a server; `complete_checkout` requires token authentication, and nonterminal states can require a `continue_url` handoff.[S1] Checkout WebMCP operates in the buyer's browser and is not an unconditional substitute for server APIs.

Cart MCP `update_cart` uses **full-replacement PUT semantics**, unlike individual Storefront API mutations. Read and preserve the complete current cart before changing an accessory; omitted fields are removed.[S1] Do not generalize this behavior to every Shopify API.

### Q3: How do we avoid duplicate charging and false success after a timeout?

Persist a purchase intent, quote version, merchant order ID, PSP object ID and operation idempotency key. Reuse the key for the same operation, not for changed parameters. Read the existing result before retrying; an HTTP timeout does not prove failure.

For multiple merchants, promise an **observable, compensatable Saga**, not atomic rollback. An authorization may be voidable; a captured payment needs a refund; a shipped order needs a returns workflow. Compensation can fail or incur fees. Acceptance of a refund request is not terminal refund success.[S4]

## ③ 🧭 Visual architecture

Choose by transaction boundary rather than model brand.

```mermaid
flowchart TD
    A["Cross-category shopping"] --> B{"One Shopify merchant?"}
    B -->|Yes| C{"Server-managed checkout required?"}
    C -->|No| D["Prefill + merchant checkout + buyer approval"]
    C -->|Yes| E["Checkout MCP + authentication + escalation"]
    B -->|No| F["Custom orchestration + merchant quotes + order Saga"]
    F --> G["Reapprove material changes"]
```

The model proposes; the execution service controls authority and credentials.

```mermaid
flowchart LR
    subgraph Proposal["Nondeterministic proposal plane"]
        U["Buyer intent"] --> R["Hybrid retrieval + compatibility evidence"]
        R --> P["Bundle proposal"]
    end
    subgraph Control["Deterministic transaction control plane"]
        Q["Live variant / fulfillment / tax quote"] --> H["Quote-version-bound approval"]
        H --> X["Idempotent operation ledger + Saga"]
    end
    P --> Q
    X --> M["Shopify / ERP orders"]
    X --> V["PSP / merchant checkout"]
    M --> O["Readback + reconciliation + returns"]
    V --> O
```

Material price changes block an old approval.

```mermaid
sequenceDiagram
    actor Buyer
    participant Agent
    participant Gate as Transaction service
    participant Shop as Merchant
    Buyer->>Agent: Bundle requirements and budget
    Agent->>Gate: Structured product proposal
    Gate->>Shop: Read live checkout quote
    Shop-->>Gate: Items, fulfillment, tax and quote version
    Gate-->>Buyer: Final quote and split-order boundaries
    Buyer->>Gate: Approve current quote
    Gate->>Shop: Revalidate and execute the same intent
    alt Material quote change
        Gate-->>Buyer: Invalidate approval and requote
    else Outcome uncertain
        Gate->>Shop: Read existing order or checkout ID
        Gate-->>Buyer: Explicit processing status; no new transaction
    end
```

## ④ 📊 Platform and payment-path matrix

| Path | Best fit | Integration effort | Risk boundary | Ecosystem | Fees / API cost |
|---|---|---|---|---|---|
| Merchant checkout handoff | Single-store launch | Relatively low; catalog and state mapping remain | Merchant UI handles challenges; no card credential in the agent | Separate handoff per merchant | Merchant plan and PSP agreement; amounts unverified |
| Checkout MCP | Server-owned checkout sessions | Medium; authentication and lifecycle handling | Inspect real status and escalate when required | Merchant support and agent identity dependent | Engineering estimate, not a vendor quote |
| Copilot Studio + Dynamics 365 | Staff-assisted orders | Connectors, licensing and environment governance | User credentials by default; connector access is not purchase approval [S3] | Microsoft and supported third-party connectors | License + runtime, `not_measured` |
| Foundry + LangGraph / Semantic Kernel | Multi-merchant custom transactions | Higher; own deployment, state and operations | Independent payment controls and explicit operation approval | Custom ERP / CRM / PSP adapters | Model + retrieval + orchestration + operations, `not_measured` |
| Seller-scoped Stripe SPT | Integrated seller payment grants | Seller profile and payment integration | Bind seller, currency, spending cap and expiry; handle challenges [S5] | Documented countries and seller enrollment, not global acceptance | Verify separately from acquiring fees |

Effort labels describe architecture work, not delivery-time commitments. Shopify Sidekick is merchant assistance, not automatically a cross-merchant consumer payment agent.[S6]

## ⑤ 🧪 Conversion, cost and seven cards

**Measurement status**: No merchant or PSP credentials were used and no commercial A/B trial was run. Conversion lift, duplicate-charge rate, refund success and P95 latency are `not_measured`; historical percentages are not reused.

Preregister buyer/account randomization with price and promotion stratification. Report accepted-order conversion, contribution after returns, escalation rate and complete service cost per valid order. Include stockouts and API errors rather than selecting only successful cases.

```text
Valid-order rate = qualifying accepted orders / eligible experiment sessions
Contribution = sales collections before refunds/fees - actual refund/dispute losses
               - net goods cost - fulfillment - payment fees - agent service cost
Service cost per valid order = all experiment service cost / valid orders
Missing or zero denominator: undefined, not zero
```

Deduplicate refund/dispute losses by money event. If collections are already net of refunds, do not subtract refunds again.

The [seven 4:5 cards](../reports/2026-12-20-commerce-selection/retail/index.en.html) cover architecture, a case, planned acceptance, an authority contract, perturbation plans, unmeasured latency and launch boundaries. **This is not a model benchmark or evidence of production validation.**

## ⑥ 🛠️ Launch review checklist

- [ ] Variants, compatibility, delivery groups and final totals use authoritative merchant data.
- [ ] Full-cart replacement preserves unchanged fields and items.
- [ ] Material quote changes invalidate approval.
- [ ] Challenges and authorization failures have a clear human handoff.
- [ ] Idempotency keys, merchant IDs and PSP objects support readback after timeout.
- [ ] Partial orders, failed compensation and pending refunds never show full success.
- [ ] Evaluate margin after returns rather than clicks alone.
- [ ] Review merchant contracts, geographic eligibility, data minimization and operational ownership.

**Official sources, retrieved December 20/21, 2026 BJT**

- [S1 Shopify: Carts and checkout for agents](https://shopify.dev/docs/agents/carts-and-checkout); update date not independently established.
- [S2 Shopify: Cart delivery groups can include pickup](https://shopify.dev/changelog/posts/cart-delivery-groups-can-include-a-pickup-group); published December 2, effective December 7, 2026.
- [S3 Microsoft: Use Power Platform connectors](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors).
- [S4 Stripe: Refund and cancel payments](https://docs.stripe.com/refunds?locale=en-US).
- [S5 Stripe: Shared payment tokens, agents](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent&locale=en-US).
- [S6 Shopify: Getting started with Sidekick](https://help.shopify.com/en/manual/ai-powered-tools/sidekick/set-up); official indexed excerpt establishes merchant-admin use and inability to talk to customers on the merchant's behalf. Direct fetch returned 403.

AI-assisted research; not legal advice, an availability guarantee or payment certification.
