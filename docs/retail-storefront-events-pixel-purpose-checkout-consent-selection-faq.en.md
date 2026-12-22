# Retail assistant telemetry: storefront events, purpose-gated pixels and checkout consent use different contracts

[中文](retail-storefront-events-pixel-purpose-checkout-consent-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/storefront-consent-contracts/index.en.html)

## ① Summary: an emitted storefront event is not permission to send behavioral data

**Choose the runtime and purpose before attaching telemetry to an agent.** Shopify's privacy requirements explicitly say standard storefront `shopify:*` events fire whether or not a buyer consents to tracking. For analytics/marketing behavior collection, the page directs developers to web pixels, which respect buyer choices. App pixels load only when the visitor permissions satisfy every declared required privacy setting. [S1][S2]

**Synthetic case:** a retail shopping assistant needs functional cart feedback while the merchant separately wants behavioral analytics. A mobile client also passes the visitor's actual consent into Shopify checkout. Functional UI events, pixel collection, sale/sharing opt-out and payment authorization are not one permission.

This study is **native storefront/pixel/mobile consent propagation**, not the earlier CDP identity-graph/audience-suppression or privacy deletion topics. No storefront, cart, customer, tracking preference, pixel, analytics destination or opt-out was operated. No behavioral/customer data was collected.

Official primary bodies accessed **2026-12-23 BJT**. S6's `latest` reference resolved to **Admin API 2026-10**; the cited mobile flow requires Checkout Kit and Storefront API access. Verify real app/API/SDK version, merchant privacy configuration, distribution, scopes and legal review. No feature launch/GA date, universal legal default, conversion increase or SLA is established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial KPIs are `null`. Architecture readiness only, not a measured model benchmark.

## ② Q1 / Q2 / Q3: do not normalize different consent representations into one boolean

### Q1: can a `shopify:cart:*` listener or `all_events` subscription become our analytics feed?

An event can support a functional UI without granting analytics permission. The storefront catalog contains cart/page/product/search events; S1 says their occurrence is not tracking consent. Do not copy their payloads into a model's memory, marketing warehouse or ad endpoint merely because the browser delivered them. Choose a stated processing purpose and an allowed data path first. [S1][S4]

Web Pixel Analytics has its own subscriptions such as `page_viewed`, `all_events` and `all_standard_events`. These are not automatic aliases for the storefront `shopify:*` namespace. A broad subscription is also not a purpose exemption or proof that the merchant approved every field or destination. [S5]

For app pixels, declare required analytics/marketing/preferences/sale-of-data settings accurately. The manager loads the pixel only when all required permissions are present. Overdeclaring purposes can prevent useful permitted collection; underdeclaring them is not a legitimate optimization. Custom pixel requirements are configured in the merchant UI, not the app extension file. Native pixel loading does not automatically govern unrelated server/model forwarding; apply documented purpose/retention/destination policy there too. [S2]

### Q2: how do we initialize and update permission state without fabricating visitor consent?

In the browser Customer Privacy API, the `Allowed` methods combine merchant settings, detected location and actual visitor choices. `currentVisitorConsent()` only reports choices (`yes`, `no`, empty/unset) and omits the other factors. Do not turn an empty string into either explicit consent or a universal platform denial. Defaults depend on configured regions; unknown runtime state can be handled conservatively by the app without misrepresenting Shopify's default. [S3]

Read initial state before relying on changes: browser `visitorConsentCollected` is emitted when consent changes, not merely when a listener is added. In the pixel sandbox, use `init.customerPrivacy` and the pixel `customerPrivacy.subscribe('visitorConsentCollected', ...)` contract. Browser event detail names and pixel permission property names differ; keep typed adapters instead of blindly forwarding one object's keys. [S2][S3]

S3 says record consent only following visitor interaction and never automatically on their behalf. An LLM, page-load handler or merchant installation cannot press accept for the visitor. Do not modify Shopify cookies directly. Sale/sharing opt-out is independent from other purposes; GPC is automatically honored in configured opt-out regions and cannot be changed through `setTrackingConsent`. An analytics preference does not authorize resetting a data-sale opt-out.

### Q3: how do mobile checkout and server-side opt-out differ from browser consent?

The Checkout Kit guide passes `visitorConsent` through Storefront `@inContext` when creating a cart; Shopify encodes it in that cart's `checkoutUrl` for checkout. Its four optional fields are `analytics`, `preferences`, `marketing` and `saleOfData`. Omission means **not provided**, not granted. This context does not give the app purchase/capture authority or an exception to buyer review. [S7]

The mobile guide's ATT/UMP mappings are examples with explicit developer decisions. ATT cross-app tracking permission or a generic “consent obtained” status does not establish that the visitor agreed to all four Shopify purposes. Map the actually presented notice, purposes, region and platform rules with qualified review. Do not claim a cached checkout URL automatically updates when app consent changes; verify the supported current-cart handoff and resulting state.

For server-side sale/sharing opt-out, `dataSaleOptOut` requires `write_privacy_settings` and an email in the correct store. The official reference documents a significant side effect: when the email has no customer, it **creates a customer** tagged `created-by-dns-form`, records the opt-out and returns its ID. It is not a read-only existence check or a way to infer an email belongs to an existing buyer. Check `userErrors` and actual output through the authorized privacy workflow. Never execute it to test real people or enroll them in marketing. [S6]

## ③ Three diagrams: purpose selection, runtime architecture and visitor-authorized sequence

Text-labelled roles are logical components, not invented vendor icons.

### Purpose and runtime decision tree

```mermaid
flowchart TD
    A["Retail assistant event need"] --> B{"Purpose?"}
    B -->|Functional UI| C["Scoped storefront event handling without unrelated tracking"]
    B -->|Analytics or marketing| D["Correct web-pixel contract and required purposes"]
    B -->|Mobile checkout handoff| E["Actual visitor consent in cart context"]
    B -->|Sale or sharing opt-out| F["Correct browser or authorized server privacy path"]
    D --> G{"All declared required permissions available?"}
    G -->|No or unknown| H["No unauthorized collection or forwarding"]
    G -->|Yes| I["Minimum purpose-limited event payload"]
    E --> J["Verify current checkout handoff; omitted is not granted"]
    F --> K["Respect GPC and explicit mutation side effects"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Consent and purpose control plane"]
        V["Visitor interaction and actual preferences"] --> P["Merchant region settings and purpose policy"]
        P --> A["Browser Allowed methods or typed pixel state"]
        P --> M["Reviewed mobile purpose mapping"]
    end
    subgraph DP["Commercial application data plane"]
        U["Functional storefront events"] --> F["Cart UI and scoped assistant feedback"]
        A --> G["Pixel manager and destination policy"]
        G --> E["Minimum permitted analytics or marketing payload"]
        M --> C["Storefront cart visitorConsent"]
        C --> K["Checkout Kit handoff"]
        O["Authorized sale-sharing opt-out workflow"] --> S["Store-scoped mutation and userErrors"]
        E --> L["Minimized processing evidence"]
        K --> L
        S --> L
    end
```

### Visitor authorization and checkout sequence

```mermaid
sequenceDiagram
    participant V as Visitor
    participant U as Storefront or mobile app
    participant P as Privacy runtime
    participant X as Pixel and destination adapter
    participant C as Cart and checkout
    U->>P: Read initial permitted purposes and merchant context
    V->>U: Actual purpose-specific choice where required
    U->>P: Record that interaction through supported consent API
    P-->>U: Current allowed purposes or typed consent update
    P-->>X: Load eligibility and subsequent permission changes
    X->>X: Minimize payload and validate purpose/destination
    opt Mobile checkout requested by buyer
        U->>C: Create cart with actual visitorConsent context
        C-->>U: Checkout URL carrying submitted context
        U-->>V: Checkout handoff, not automatic payment authority
    end
    Note over U,X: Functional events do not grant analytics or data-sale permission
```

## ④ Comparison matrix: runtime, purpose and side effects drive selection

| Contract | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Storefront `shopify:*` events | Functional cart/product/page interaction | Correct documented event namespace and minimal handler | Events fire irrespective of tracking consent; not an analytics shortcut | UI state, not blanket model/marketing collection | UI integration and data minimization |
| App/custom web pixels | Permitted analytics/marketing | App TOML versus merchant UI, required purposes, initial/update state | All required permissions gate loading; broad subscription not exemption | Pixel runtime, not all downstream/server processing | Pixel adapters, destination and privacy operations |
| Browser Customer Privacy API | Read allowed processing and record visitor choices | Initial Allowed calls, change listener and actual interaction | Choices differ from Allowed; no automatic consent or cookie rewriting | Merchant/region/visitor context, not purchase authorization | Banner/runtime integration and governance |
| Mobile Checkout Kit context | Carry app-collected choices into checkout | Reviewed purpose mapping and cart `visitorConsent` | Omitted not granted; ATT/UMP not automatic four-purpose approval | Checkout handoff, not universal cross-app consent sync | Native UI/SDK, handoff and verification |
| `dataSaleOptOut` | Authorized server-side customer opt-out | Correct store, email, scope, userErrors and returned ID | Can create a customer; not read-only lookup or marketing enrollment | Privacy mutation, not changing all analytics preferences | Privacy workflow, data handling and reconciliation |

## ⑤ Cost and benefit: missing tracking is not an invented lost-conversion amount

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/storefront-consent-contracts/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No live consent, event-collection or attribution experiment ran.

- `C_total = Applicable_platform_and_hosting + Consent_UI_and_runtime + Typed_purpose_adapters + Pixel_and_destination_work + Mobile_handoff + Privacy_review + Evidence_and_recovery`.
- `Permitted_forwarding = Event_eligible_for_stated_purpose AND Current_applicable_permission AND Destination_policy`; this is a proposed authorization predicate, not a measured collection rate.
- Report excluded/unavailable telemetry separately from real business outcomes. An absent pixel event is not a proven absent sale, and a functional cart event is not a measured conversion.
- `B_net = Verified_avoided_work_or_errors - Incremental_cost - Verified_loss`; no ROI, ad improvement, model latency or consent acceptance rate was measured.

**Official list prices:** no numeric Shopify/pixel/CMP/mobile fee schedule was verified. Obtain actual platform/app/provider contracts separately. Synthetic event volumes and unit costs are unspecified; unknown fees and missing measurements are not zero.

## ⑥ Launch checklist and official sources

- [ ] Classify functional, preferences, analytics, marketing and sale/sharing purposes.
- [ ] Keep storefront and pixel event namespaces distinct.
- [ ] Do not repurpose functional events as unconsented behavioral collection.
- [ ] Declare app-pixel required permissions accurately; verify custom-pixel UI settings.
- [ ] Read initial state, then subscribe to the correct runtime's changes.
- [ ] Use Allowed methods rather than raw choices alone for browser processing decisions.
- [ ] Preserve yes/no/unset and unavailable states without fabricated visitor decisions.
- [ ] Record consent only after real visitor interaction through supported APIs.
- [ ] Respect independent sale/sharing opt-out and applicable GPC handling.
- [ ] Apply purpose/destination rules to server/model forwarding as well as pixels.
- [ ] Review mobile ATT/UMP mapping rather than setting all four purposes true.
- [ ] Pass actual cart visitorConsent; treat omitted fields as not provided.
- [ ] Verify consent freshness in the current checkout handoff, not an assumed URL update.
- [ ] Authorize `dataSaleOptOut` with correct store/scope and account-creation side effect.
- [ ] Inspect userErrors; never use privacy mutations for customer-existence probes.
- [ ] Keep telemetry completeness, business outcomes and unmeasured benefits separate.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Shopify privacy requirements](https://shopify.dev/docs/apps/launch/privacy-requirements): standard storefront events versus consent-aware collection.
- **S2** [Pixel privacy](https://shopify.dev/docs/api/web-pixels-api/pixel-privacy): required-purpose loading, app/custom configuration and initial/update sandbox state.
- **S3** [Customer Privacy API](https://shopify.dev/docs/api/customer-privacy): Allowed versus choices, visitor interaction, independent opt-out and GPC.
- **S4** [Storefront events catalog](https://shopify.dev/docs/api/storefront-events-and-actions/events): functional namespace and event contracts.
- **S5** [Web Pixel Analytics API](https://shopify.dev/docs/api/web-pixels-api/standard-api/analytics): pixel subscription namespace.
- **S6** [Admin `dataSaleOptOut`](https://shopify.dev/docs/api/admin-graphql/latest/mutations/dataSaleOptOut): scope, errors and customer-creation behavior; resolved API 2026-10.
- **S7** [Checkout Kit privacy compliance](https://shopify.dev/docs/storefronts/mobile/checkout-kit/privacy-compliance): cart consent handoff, optional purposes and developer-owned native mapping.

AI-assisted original architecture synthesis, not legal advice. Privacy/legal owners approve actual purposes, notices, mappings and data destinations.
