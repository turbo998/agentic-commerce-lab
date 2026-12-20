# Commercial agent production access: connectors, checkout and network selection

**Language**: English | [中文](commercial-agent-production-enrollment-release-gates-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round 7  
[Nightly catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Seven cards](../reports/2026-12-20-commerce-selection/launch/index.en.html)  
**Evidence**: Official sources, document observations and `synthetic` launch cases. No live orders, network certification or payment tests.

## ① 📌 Selection conclusions

**Tool discovery, platform sign-in and a test API call do not establish permission for production commerce.** Independently prove caller identity, downstream authority, merchant support, purchase approval, payment-program eligibility and order/money reconciliation.

- **Single-store consumer purchase**: Prefer supported merchant checkout and human payment challenges rather than bypassing requirements for full autonomy.
- **Internal procurement assistance**: Copilot Studio with ERP connectors reuses employee workflows; data access is not payment approval.
- **Complex orchestration**: Foundry with custom code can implement independent business gates; project management or login is not downstream authority.[S1]
- **Network agentic payments**: Assess SPTs, VIC, Agent Pay and corporate card programs by layer. Confirm participants, geography, account and production eligibility before experience or cost.

**Capability/terms watch**: This round seals a narrow initial observation of eight public official documentation sources, completed at **00:44 BJT on December 21, 2026**, with all eight readable. This means **document access**, not eight successful production integrations. Later monitoring is nonblocking input to other independent topics; text changes require review, not automatic release claims.

## ② 🎯 Business and architect Q&A

### Q1: Why can a signed-in agent still lack ERP or payment access?

Foundry defines resource management, runtime endpoint access and downstream tool access as independent boundaries.[S1] Copilot Studio connectors default to user credentials and can use maker-provided credentials, but still require the target service, connection and governance.[S2]

Record **initiator, represented principal, business system, approval and operation ID** per action. Configuring an agent does not grant arbitrary employee contract access. Purchase approval covers a specific version, not generic write permissions.

### Q2: Why do public SDK and MCP tools not enable all card networks immediately?

A toolkit wraps APIs or developer knowledge; it does not supply acquiring, issuing or network participation. PayPal's official toolkit exposes orders, payments, invoices and refunds, but credentials and configuration govern actual actions.[S3]

VIC production onboarding involves approved participation, TAP/VTS/VPP, registry and certification requirements; agent-provider and agent-enabler models differ.[S4] Stripe network agentic tokens are private preview with enrollment, whereas seller-scoped SPTs have their own seller-profile and geographic constraints.[S5][S6]

A Mastercard documentation MCP is not an Agent Pay payment runtime. Keep options with insufficient interface or production-access evidence pending commercial/technical verification; do not invent endpoints, fees or certification dates.

### Q3: What proves launch gates without confusing documents and unit tests with production?

| Evidence layer | Establishes | Does not establish |
|---|---|---|
| Official docs / shift reads | Public description and text fingerprint at a time | Tenant eligibility, merchant support or contract |
| Offline unit / simulation | Local rules, states and errors | Network certification or live fund outcomes |
| Target-account sandbox | Particular test identity and interfaces | All production regions or refund/dispute operations |
| Explicitly authorized production canary | Actual bounded business and payment path | Untested merchants or unlimited autonomy |

Real canary transactions need an authorized approver, explicit merchants, amounts, quantities and stopping conditions. Verify timeouts, declines, partial orders, pending refunds and challenges separately. Receipts reference original order/payment objects; a good chat answer is not payment evidence.

## ③ 🧭 Visual architecture

Missing production access means assistance or handoff, not fabricated success.

```mermaid
flowchart TD
    A["Commercial agent launch"] --> B{"Merchant/downstream supports the action?"}
    B -->|No| C["Advice or human handoff only"]
    B -->|Yes| D{"Buyer and enterprise approval established?"}
    D -->|No| C
    D -->|Yes| E{"Account/region/program production access?"}
    E -->|Unverified| F["Sandbox or commercial review"]
    E -->|Verified| G["Restricted canary + order/money reconciliation"]
```

Tool discovery is not access control.

```mermaid
flowchart LR
    I["Caller identity"] --> A["Agent proposal"]
    A --> D["Downstream authority and merchant capability"]
    D --> Q["Authoritative quote and buyer approval"]
    Q --> E["Enterprise budget and payment eligibility"]
    E --> O["Idempotent order/fund operation"]
    O --> R["Readback, reconciliation and exception ownership"]
    R --> H["Human stop and recovery"]
    S["Document/contract/test evidence"] --> D
    S --> E
    S --> R
```

Review document changes before changing production gates.

```mermaid
sequenceDiagram
    participant Watch as Official-doc observation
    participant SA as Architecture/commercial owner
    participant Policy as Production gate
    participant Runtime as Transaction service
    Watch-->>SA: Readability or text-change evidence
    SA->>SA: Verify terms, account and region
    SA->>Policy: Approve a bounded version/scope
    Policy->>Runtime: Enable approved actions only
    Runtime-->>SA: Real order and money receipts
    alt Unknown or gate failure
        Policy->>Runtime: Stop new transactions, preserve readback/compensation
        Runtime-->>SA: Explicit exception, no false success
    end
```

## ④ 📊 Production-access matrix

| Path | Fit | Integration effort | Production boundary | Ecosystem / eligibility | Fees / API cost |
|---|---|---|---|---|---|
| Merchant-native checkout | Single-store assistance | Relatively lower | Merchant state, buyer approval and challenges | Specific merchant and buyer session | Merchant/PSP agreement, unverified |
| Copilot Studio + ERP | Employee procurement/service | Licensing, connectors and governance | User permissions, approval versions and downstream actions | Target tenant and connector capability | License + runtime + review, `not_measured` |
| Foundry + custom code | Cross-system transaction Saga | Higher; own ledger and operations | Three identity boundaries, fund gates and recovery | Tool/protocol/region-specific verification | Models + tools + operations, `not_measured` |
| Seller-scoped Stripe SPT | Integrated seller payment grant | Seller profile and payment integration | Restricted grant, not unlimited purchase authority | Country, seller and terms [S6] | Contract verification, unmeasured |
| Stripe agentic tokens / VIC | Network agentic credentials | Enrollment/eligibility or direct network integration | Instructions, challenges and lifecycle; revoke is not cancellation of returned credentials | Stripe private preview; separate VIC onboarding [S4][S5] | Commercial verification, unmeasured |
| PayPal Toolkit | Merchant API orchestration | SDK, account and business integration | Least privilege, buyer/enterprise approval and refund readback | Account and original-transaction support | Regional agreement, unverified |

Agent Pay and corporate cards have separate program, merchant and issuer eligibility. Insufficient public evidence remains pending. Include certification, support, operations and exception work—not just SDK code.

## ⑤ 🧪 Launch evidence, cost and seven cards

```text
Production readiness = identity AND downstream authority AND merchant support
                       AND purchase approval AND account/region access
                       AND verifiable order/money receipts
This is a conjunction, not a probability or numerical score
Complete integration TCO = development + access/certification + platform/APIs
                          + review + operations + reconciliation + compensation
Incomplete production evidence or cost ledger: not_measured
```

Repository offline checks passed this night, but **offline success is not production payment eligibility**. Document observations store time, status and normalized fingerprints, not entire vendor documents. They collect no credentials and invoke neither payment nor model APIs.

The [seven cards](../reports/2026-12-20-commerce-selection/launch/index.en.html) and `source-observations.json` distinguish observations, synthetic cases and unmeasured production outcomes. Identical sampled hashes do not prove no intervening change; failed reads remain unknown.

## ⑥ 🛠️ Launch checklist

- [ ] Independently verify management, endpoint and downstream permissions.
- [ ] Separate customer, employee, agent and merchant identities.
- [ ] Confirm action, merchant, region, method and account eligibility.
- [ ] Bind buyer/enterprise approval to quote and requisition versions.
- [ ] Public SDK/MCP access is not production transaction authority.
- [ ] Preview and sandbox are not presented as production validation.
- [ ] Explicitly approve real canary scope and amount limits.
- [ ] Preserve readback and human handling for uncertain/partial/refund/challenge outcomes.
- [ ] Review document changes before modifying production gates.
- [ ] Include operations, reconciliation, support and compensation in TCO.

**Official sources and observation scope**

- [S1 Foundry identity boundaries](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/identity-access-overview).
- [S2 Copilot Studio connectors](https://learn.microsoft.com/en-us/microsoft-copilot-studio/advanced-connectors).
- [S3 Official PayPal Toolkit](https://github.com/paypal/agent-toolkit).
- [S4 Visa VIC onboarding](https://developer.visa.com/docs/visa-intelligent-commerce).
- [S5 Stripe agentic tokens](https://docs.stripe.com/agentic-commerce/concepts/agentic-tokens?locale=en-US).
- [S6 Stripe shared tokens](https://docs.stripe.com/agentic-commerce/concepts/shared-payment-tokens.md?agent-seller=agent&locale=en-US).
- Initial observations also include Web IQ pricing and Stripe retention rules; timestamps are in this round's sealed JSON. Further monitoring does not block this commit.

AI-assisted research; linked vendor material remains under its original terms. Not legal advice, certification or live fund testing.
