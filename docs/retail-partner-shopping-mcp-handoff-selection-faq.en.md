# Amazon × Instinct: selecting shopping discovery, checkout handoff and delegated spending

**Language**: English | [中文](retail-partner-shopping-mcp-handoff-selection-faq.md)  
**Shift**: December 21, 2026 · Round 24 · **Same-day capability watch**  
[H5](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/index.en.html)

## ① 📌 Conclusions

**The December 21 launch connects assistants for discovery and onward Amazon shopping; MCP access does not grant universal unattended purchasing.** The official HTML has `article:published_time=2026-12-21T13:30:16.021Z`, 21:30 BJT. Body and metadata were read early December 22 BJT.[S1]

| Path | Verified capability | Do not infer |
|---|---|---|
| Amazon × Instinct | US iMessage/RCS discovery without Amazon linking, then Amazon research/account checkout | Universal public Shopping MCP onboarding or Instinct purchase authority |
| Merchant OpenAI plugin | Structured product/cart/supported checkout, otherwise continue_url | Universal schemas or every offer checkoutable |
| Shop spend permission | Approved client, Shop approval and get_account active for covered Shopify checkouts | Pending as approval, all external stores, ignored escalation |

Separate tools, admission, account/scope, purchase and original receipts. No actual shopping/linking/authorization; popularity, conversion, latency and fees unmeasured.

## ② 🎯 Q&A

### Q1: Does discovery without linking authorize Instinct to charge Amazon purchases?

No. The announcement describes discovery without setup/linking and continuation in the Amazon app/site for research and purchases within a logged-in Amazon account. The announced experience is for US Instinct users on iMessage/RCS.[S1]

“Agent-to-agent conversation” describes collaboration, not verified implementation of the separately named A2A standard. Shopping MCP is named, but public developer endpoints/admission/pricing are not established by this announcement.

Instinct's broader website says it checks before purchases; other payment capabilities do not extend this Amazon partnership's scope.[S2] Changing recommended items alone does not prove a real Amazon order or reserved stock.

### Q2: Why merchant MCP instead of page automation? Does a server deliver all commerce steps?

OpenAI's current headless-plugin guide uses MCP plus skills, with structured tools avoiding page layout dependencies. The merchant owns price, availability, transaction state and confirmation. Guest product/cart access differs from protected checkout and server authentication.[S3]

Example tool names/schemas are not a universal standard. Stock, local delivery and integration checkout eligibility differ. Unsupported steps need a real continue_url. Plugins are not automatically faster; measure the entire flow.[S3]

Partner discovery, merchant transaction tools and funding authorization are separate. The following diagrams are reference architecture, **not Amazon-disclosed internals or schemas**.

### Q3: Does a Shop permission link authorize every future purchase, including Amazon?

No. create_spend_permission proposes pending terms/continue_url, not payment or confirmed validation/storage. Approved clients need capability and sign-in; the shopper approves in Shop, then get_account must show active.[S4]

Coverage is for Shopify complete_checkout, not external-store spend requests, which require separate per-request approval. Setup follows explicit advance-approval requests or an accepted once-only offer after a finished purchase; never make it a prerequisite while shopping/checking out.

Subsequent checkouts still match merchant/items/quantities/currency/total/intent. Use reviewer=agent for genuinely covered prior approval without redundant confirmation; human only after actual final-total review. requires_escalation means hand off the returned URL, not split purchases, switch cards or retry around it.[S4]

## ③ 🧭 Architecture

Distinguish discovery, current purchasing and explicitly requested future authority.

```mermaid
flowchart TD
    A["Cross-assistant shopping"] --> B{"Goal and verified capability"}
    B --> D["Announced Amazon/Instinct discovery"]
    D --> H["Amazon current offer/account/final checkout"]
    B --> T["Merchant-owned MCP transaction tools"]
    T --> C{"Supported and approved checkout?"}
    C -->|Yes| O["Original order/payment outcome"]
    C -->|No/unknown| H2["Real continuation handoff"]
    B --> F["Explicit future-authority request"]
    F --> P["Separate Shop terms/approval/active check"]
    P --> S["Covered subsequent Shopify checkout only"]
```

Preferences are not funding authority; recommendations are not orders.

```mermaid
flowchart LR
    User["Needs/minimal preferences"] --> Assistant["Personal/enterprise assistant"]
    Assistant --> Discovery["Admitted catalog/partner MCP/own tools"]
    Discovery --> Candidate["Current candidates/source/market"]
    Candidate --> Handoff["Merchant account/app/web checkout"]
    Candidate --> Own["Supported merchant transaction tools"]
    Own --> Gate["Current offer/scope/intent/actual approval"]
    Permission["Separately approved active scope"] --> Gate
    Gate --> Result["Original order/funds authority"]
    Handoff --> Result
    Result --> Reconcile["Reconcile outcomes, not clicks"]
```

The verified Amazon announcement retains customer completion on Amazon.

```mermaid
sequenceDiagram
    participant User
    participant Instinct
    participant Shopping
    participant Amazon
    User->>Instinct: Product needs/preferences
    Instinct->>Shopping: Scoped partner recommendation collaboration
    Shopping-->>Instinct: Amazon recommendations
    Instinct-->>User: Continue-shopping link
    User->>Amazon: Review product/account in original app/site
    Amazon-->>User: Current availability/final purchase steps
    User->>Amazon: Complete in logged-in account
    Amazon-->>User: Original order outcome
    Note over Instinct,Amazon: Do not infer public API or delegated charging
```

## ④ 📊 Platform, contract and authority selection

| Path | Fit | Integration/ecosystem | Boundary | Cost |
|---|---|---|---|---|
| Amazon × Instinct | Existing US Instinct discovery | Announced partner/iMessage/RCS/Amazon | Unlinked discovery not spending authority; public API unverified | Partner/API fees unverified, not assumed free |
| Merchant plugin | Merchant-owned catalog/cart/backend | MCP/skills/merchant schema/auth/admission | Separate guest/protected actions; supported checkout/handoff | Backend/auth/models/operations/payment contract |
| Approved Shop client | Explicit future delegated purchases | Sign-in/capability/approved terms/active/checkout | Covered Shopify scope/intent/amount/card/store only | Integration/payment/reconciliation/support, unmeasured |
| Web handoff | No admitted API or native steps needed | Original URL/account/page | No fabricated cookies/authority; recheck current offer | Browsing/models/maintenance/handoff drop-off |

MCP is not a universal approval/payment protocol or fee schedule. Collaboration wording, merchant schemas and provider permissions are separate layers.

## ⑤ 🧪 Measurement, TCO and seven cards

```text
Plan:unlinked discovery/unsupported market/external store/guest sign-in
     /pending versus active/uncovered scope/escalation/unknown order
TCO=admission/partnership+catalog/tools/auth+models/messages
   +live offers/checkout+payments/attribution/reconciliation+support
Separate:recommendations→valid handoff→original checkout→orders/net revenue
Actual conversion/partner-payment fees/p95/popularity:not_measured
```

This is a vendor announcement, not independently reproduced shopping. Catalog size is not our dataset. Compare fixed markets/offers/channels/final steps; tool-call counts are not completion rates.

[H5](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/partner-shopping-bridge/index.en.html) are synthetic readiness. Shop creation can be refused even when get_account reads succeed; do not display full connection from read access.[S4]

## ⑥ 🛠️ Launch checklist

- [ ] Preserve announcement date/US iMessage-RCS scope.
- [ ] Separate unlinked discovery from original-account checkout.
- [ ] Do not label collaboration wording verified A2A protocol.
- [ ] Mark public API/admission/pricing unknown when not documented.
- [ ] Recheck actual variant/offer/delivery/current total.
- [ ] Separate guest access/server auth/protected actions.
- [ ] Return real supported checkout/handoff results.
- [ ] Check Shop write capability separately from reads.
- [ ] Recheck active status after pending/link/verbal approval.
- [ ] Do not gate current checkout on future permissions or repeat offers.
- [ ] Do not expand currency/period/store/card/limits without Shop approval.
- [ ] Preserve actual intent/reviewer across updates.
- [ ] Escalation is not bypassed by splitting/cards/retries.
- [ ] Reconcile original orders/funds, not clicks/redirects.
- [ ] No credential sharing/private raw context; authorize shopping separately.

**Official sources, accessed December 22 BJT**

- [S1 December21 Amazon announcement](https://www.aboutamazon.com/news/retail/amazon-instinct-alexa-for-shopping), body/raw metadata.
- [S2 Instinct general capabilities](https://instinct.com/), not expanded Amazon partnership authority.
- [S3 OpenAI merchant plugin](https://developers.openai.com/commerce/guides/build-a-plugin.md)
- [S4 Official Shop permissions](https://shop.dev/docs/spend-permissions)

AI-assisted research, no actual purchases/private accounts/financial actions or invented service icons.
