# Digital-goods support agents: resending a link and granting a fresh download allowance are different actions

[中文](retail-agent-digital-delivery-resend-permission-scope-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no customer link was opened, email sent, permission rebuilt, file changed, order fulfilled or money moved. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: A buyer of a digital guide or design asset asks a support agent to resend access. The agent must distinguish **original-link resend, new allowance, permission reconstruction, catalog update and downstream content access**.

- **Shopify's current Digital Products guide** says original resend keeps links/counts, while update emails and new share links start new counts. Changing a variant's access limit affects past and future sales.[1]
- **WooCommerce** permission regeneration deletes existing permissions **and their download logs/counts** before creating replacements. That is not a read-only retry.[2]
- **Adobe Commerce** download availability can be configured at Pending or Invoiced and with different shareability/login rules. A usable link is not proof of collected cash.[3]

Choose the original store's supported delivery/permission route and approve the actual business effect. Do not repair one ticket by globally widening access, destroying delivery evidence or charging for another copy.

**Version/qualification**: The Shopify page currently names Digital Products and describes a free app, not an unrestricted external-content permission service. WooCommerce documentation distinguishes **11.1** UI visibility and **11.2** link-validation behavior; verify deployed version/plugins. Adobe's guide was updated **August 20, 2026**.[1][2][3] No January 1 new release or real download was tested.

## 2. Business and architect Q&A

### Q1: Is every action called resend or copy a harmless repeat?

No. Shopify's original resend sends the **same links**, retaining previous usage. New share links are not tied to one customer/order, do not expire and have their own allowance; an update email also supplies links with a new count.[1] A connector must not normalize those into one “resend” permission.

Limits are counted per delivered link, not globally per customer. Files in a variant share a count; linked assets have their own counts. Changing the variant limit applies to **all past and future sales**, while changing its delivery method applies to later-paid orders.[1]

For externally hosted links, the provider controls sign-in/sharing. Shopify does not monitor the destination; a deleted/private destination can still produce an attempted open that consumes an allowance. An agent repeatedly opening the buyer's link is not a neutral delivery check. Read appropriate metadata and request authorized verification instead.

A merchant-approved replacement allowance may be legitimate. It must remain a distinct scoped grant, with intended recipient and delivery channel—not an accidental side effect of a copy button or global limit edit.

### Q2: Does fulfillment/payment state establish what the customer can access?

Only through actual configuration. Shopify digital items at merchant-managed locations can auto-send after successful payment, while app-managed fulfillment locations can delay delivery until the fulfillment service acts—even if the variant says automatic. Manual delivery also differs from displaying links on Thank-you/Order-status pages.[1]

WooCommerce can grant downloads at Processing after payment when configured, or wait for Complete. Virtual-plus-downloadable products and downloadable-only products have different completion behavior. Its “Downloads require login” setting does not apply to guest purchases.[2]

Adobe lets stores choose Pending or Invoiced as the download-enabling state and configure Shareable versus account login. Sample files and purchased downloads are distinct.[3] Do not treat every downloadable item as shipped inventory, every guest as unauthorized or every available asset as a payment receipt.

Support identities must be bound to the correct store/order/variant and the legitimate purchaser or approved recipient. Permission to resend a verified order email does not imply permission to change a customer email, grant new content, refund or modify every buyer's asset.

### Q3: When is rebuilding permissions or changing a file appropriate?

First inspect the actual record. In WooCommerce **11.1**, the download-permission box being hidden is a UI-visibility change, not revoked access. Its guide says **11.2** validates malformed order/email details; an anonymized order is not restored merely by regenerating permissions.[2]

Regeneration destroys existing permissions and associated logs/counts, so require explicit approved recovery and preserve necessary business evidence under the retention policy. Do not use it as the first automatic “refresh.” A mismatched billing email also requires legitimate identity correction, not overwriting it from untrusted chat text.

Catalog changes have different scope. WooCommerce editing an existing download row updates past links while retaining expiry/count; adding a new download ordinarily grants it only to new purchasers. Shopify's received links can continue delivering the original asset/URL; same-name file replacement and update delivery have documented distinct effects.[1][2] Do not assume deleting an asset cancels earlier access or that a new file automatically becomes every past buyer's purchase.

For linked content, order-link deactivation does not manage all provider-side permissions. Apply only the merchant's approved native/provider actions and verify the actual intended result. Keep access correction, content-license terms, order state and refund/payment authority separate.

## 3. Decision and delivery architecture

```mermaid
flowchart TD
    A[Agent asked to resend digital purchase] --> B[Bind store order variant buyer and purchased asset]
    B --> C[Read native permission count delivery and provider status]
    C --> D{Actual required operation}
    D -->|Lost email| E[Approved original resend retains count]
    D -->|Extra allowance| F[Separate scoped grant approval]
    D -->|Broken permission| G[Review rebuild effects and retained evidence]
    D -->|Asset/provider issue| H[Approved content/version/provider correction]
    E --> I[Execute only supported authorized action]
    F --> I
    G --> I
    H --> I
    I --> J[Read access/delivery outcome not just email receipt]
    J --> K[Order and money remain separate]
```

```mermaid
flowchart LR
    U[Buyer support request] --> A[Digital-goods agent]
    A --> C[Control plane<br/>Store Order Buyer Asset License Action approval]
    C --> S[Shopify Digital Products<br/>Original resend versus fresh allowance]
    C --> W[WooCommerce<br/>Order permissions and reconstruction effects]
    C --> D[Adobe Commerce<br/>Enable-download status and shareability]
    S --> P[Digital delivery data plane<br/>Actual asset permission and remaining allowance]
    W --> P
    D --> P
    P --> H[External content provider when used]
    P --> R[Delivery/count/history evidence]
    H --> R
    R --> F[Independent order/refund/payment reconciliation]
```

```mermaid
sequenceDiagram
    participant U as Buyer
    participant A as Support agent
    participant S as Store delivery service
    participant M as Merchant owner
    participant P as Content provider
    U->>A: Resend my purchased digital content
    A->>S: Read actual order asset permission and count
    S-->>A: Original resend or repair/grant needed
    A->>M: Exact action and allowance/history/content impact
    M-->>A: Approve permitted operation
    A->>S: Supported scoped action only
    S-->>A: Actual delivery/permission result
    A->>P: Authorized provider-status verification if applicable
    A-->>U: Current access result without claiming new payment/refund
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Shopify Digital Products | Existing store files and supported hosted links | Resend/count distinction; variant-wide edits; provider access separate | Free app documented; actual store/fulfillment/provider settings | Store plan, delivery/support, permitted asset storage and exceptions |
| WooCommerce downloadable products | Native order-based digital permissions | Regeneration loses logs/counts; version/configuration and asset-row semantics | Merchant controls actual Woo/plugins/hosting and authorized order actions | Hosting/plugins, permission/history review and delivery operation |
| Adobe Commerce downloadable type | Native samples/purchased links and configured access | Pending/Invoiced and shareability differ; not cash evidence | Actual catalog/checkout/download settings | Commerce deployment, delivery/account and exception work |
| Agent + approved delivery adapter | Safely classify resend versus grant/rebuild/update | Team owns identity/action scope and audit-preserving recovery | Proposed semantic adapter, not an assumed universal vendor API | Models, order reads, action approval and delivery reconciliation |

No uniform `official_list_price`, recovery-success rate or delivery SLA was verified. A free delivery app does not make storage, support or external course/content access free.

## 5. Measurement plan and visual study

Planned cases: original resend with exhausted count; fresh share/update allowance; global variant-limit edit; provider error consuming an open; app-managed location; hidden permission box; permission reconstruction; anonymized order; existing-row versus new-file update.

| Measure | Value | Evidence class |
|---|---|---|
| Correct resend/grant/rebuild/update classification | `null` | `not_measured` |
| Authorized delivery recovery, retained audit and P95 | `null` | `not_measured` |
| Universal per-resend cost | Unverified | Not `official_list_price` |
| Delivery cases and budgets | Architectural | `synthetic` |

`C_support = model/classification + scoped order/permission reads + approval + native/provider recovery + delivery/history reconciliation`. A link open or email send is not proof that the purchased content worked.

[Interactive H5](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/digital-delivery-resend-permission-scope/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind store/order/variant and legitimate buyer/recipient.
- [ ] Separate purchased assets from samples or catalog-wide updates.
- [ ] Classify original resend versus new allowance before approval.
- [ ] Preserve per-link/file grouping and actual remaining count.
- [ ] Do not change global variant limits for one unapproved exception.
- [ ] Do not burn buyer allowances with automatic link-opening tests.
- [ ] Verify actual fulfillment-location and provider dependency.
- [ ] Respect guest/login and configured enable-download status.
- [ ] Treat permission regeneration as history-affecting mutation.
- [ ] Preserve identity/retention rules for mismatched/anonymized orders.
- [ ] Approve file-version/provider changes with their real buyer scope.
- [ ] Read delivery, order and actual money outcomes independently.

### Official evidence

1. [Shopify Digital Products resend, allowances, assets and providers](https://help.shopify.com/en/manual/products/digital-service-product/digital-downloads.md)
2. [WooCommerce permissions, version boundaries and file updates](https://woocommerce.com/document/digital-downloadable-product-handling/)
3. [Adobe downloadable products and configured delivery, August 20 update](https://experienceleague.adobe.com/en/docs/commerce-admin/catalog/products/types/product-create-downloadable)

AI-assisted synthesis. No real content or private download URL was accessed; store/content owners must validate deployed permissions and lawful delivery rights.
