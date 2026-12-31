# SaaS renewal outreach: why can paid marketing contacts still be unsendable, and fewer contacts not reduce the bill?

[中文](saas-renewal-outreach-contact-tier-consent-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Renewal/retention operations focused on billable identity, two effective dates and send authority, not legacy uplift/frequency topics. `synthetic`, business `not_measured`; no actual contacts, billing configuration or messages changed.

## 📌 Executive selection

**Promoting a cohort to marketing contacts can incur platform cost before any email, while paid capacity does not grant recipient consent.** Select the platform's actual commercial meter and independently evaluate contact point, brand/subscription or purpose/channel and suppression.

For HubSpot plans using marketing contacts (not all legacy accounts), marketing contacts count toward tiers; exceeding can automatically upgrade, with no automatic mid-term downgrade after counts fall. Non-marketing changes await the next update date; `Marketing contact until next update=Yes` means scheduled demotion, **still currently marketing**.[S1][S2]

**Status update and contract renewal are different clocks**, also separate from the customer's own SaaS renewal. CI-Journeys uses tenant rolling interacted people, monthly interaction pools and independent contact-point consent, not HubSpot flags.[S5]–[S7]

## 🎯 Q&A: avoid accidental tier costs and paid-as-permission

### Q1: May the model mark every churn-risk candidate marketing and send an offer?

No. Read contract tier, current counts, deduplicated uncounted reservations and actual maximum before status promotions. A native maximum above the paid tier can still permit upgrades; increasing it is an authorized cost/configuration action, not an agent fallback.[S1]

Separately evaluate recipient address, brand/subscription, legitimate purpose and send-time suppression. HubSpot preferences follow email addresses, not contact records; deletion/recreation does not reset unsubscribe. A false/blank global opt-out field is not universal affirmative consent; Not Specified depends on privacy settings/policy.[S3][S4]

### Q2: Why does a scheduled non-marketing contact still count after Beijing midnight?

Consent withdrawal and billable classification differ. Stop disallowed marketing without waiting for a billing update, but scheduled demotions do not immediately free current counts. HubSpot monthly update dates generally follow monthly renewal; annual subscriptions update on the first of each month, processed in the purchasing HubSpot subsidiary's timezone, not automatically BJT.[S1][S2]

Even effective lower counts do not guarantee immediate refunds or lower contract prices. Upgraded tiers persist until renewal; do not delete CRM history, reset unsubscribe or promise rollback to “save this month's bill.”

At the native maximum, additional members can remain non-marketing. Re-read actual member results rather than treating workflow completion as all recipients sendable.[S1]

### Q3: Does CI-Journeys mean one email equals one person and ten emails per person monthly?

No. Interacted people are Dataverse entities with interactions, becoming inactive after12 months without interaction. This meter is independent of CI-Data unified people, and tenant usage includes sandbox/other environments.[S5]

The monthly interaction pool is10x licensed interacted-people capacity, tracked at tenant—not per-recipient—level. It is not consent/frequency permission. SMS-provider costs and applicable Sales/Service component licensing remain; custom apps/APIs do not waive them.[S5]

Send-time decisions use contact point, compliance profile, purpose/optional topic and enforcement model. Product defaults are not legal recommendations; do not relabel promotions transactional or override a parent-purpose non-contactable evaluation through topic opt-ins.[S7]

## 🧭 Platform capacity, consent and delivery

[Current-capacity preflight](../reports/2026-12-31-commerce-peer/study.html#renewal-outreach-capacity) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/renewal-outreach-capacity/architecture.svg)

```mermaid
flowchart TD
    A["Renewal/retention cohort proposal"] --> B["Operator platform contract, not customer SaaS contract"]
    B --> C{"Actual platform meter?"}
    C -->|HubSpot| H["Current marketing + new/reserved; tier versus maximum"]
    C -->|CI-Journeys| D["Tenant people/monthly pool/other environments"]
    H --> K["Authorize cost changes, no automatic limit increase"]
    D --> K
    K --> P["Contact point, brand/purpose, channel, suppression and message"]
    P -->|Denied/unknown| R["Stop affected marketing / owned review"]
    P -->|Current policy and authority allow| S["Native send-time checks and delivery evidence, not renewal"]
```

```mermaid
flowchart LR
    C["Customer SaaS renewal contract"] --> A["Agent: cohort and message proposals"]
    A --> B["Operator platform cost control"]
    B --> H["HubSpot tier / scheduled status"]
    B --> D["CI-Journeys tenant meters"]
    A --> P["Independent contact-point consent/suppression"]
    H --> X["Exactly authorized native marketing action"]
    D --> X
    P --> X
    X --> L["Status readback / sending and delivery ledger"]
    L --> F["Renewal/payment evidence separately"]
```

```mermaid
sequenceDiagram
    participant A as Outreach agent
    participant O as Operations / budget owner
    participant M as CRM / marketing platform
    A->>M: Read scoped identities, contracts, usage and consent
    A-->>O: Exact cohort, purpose, cost effect and draft
    O->>A: Approve scope or reject
    A->>M: Authorized status/orchestration, no limit/consent fallback
    M-->>A: Current/scheduled and actual member outcomes
    A->>M: Recheck channel/purpose/brand, suppression and capacity before sending
    M-->>A: Native send/rejection results
    A->>M: Separate delivery and actual renewal/payment evidence
    A-->>O: Proven facts and owned exceptions, not assumed savings
```

## 📊 Platform/execution matrix

| Path | Fit/commercial meter | Consent/authority | Integration/TCO |
|---|---|---|---|
| HubSpot Marketing Hub + governed workflow | Existing operations; contact tiers, status/contract clocks | Email/brand/subscription independent; maximum is not a currency cap | Tier exposure, import defaults, actual member outcomes and workflow entitlements [S1]–[S4] |
| CI-Journeys + governed orchestration | Microsoft operations; tenant people/monthly interactions | Contact-point purpose/channel at send time, reviewed defaults | Rolling12 months, cross-environment, separate Data meter/SMS/app licensing [S5]–[S7] |
| Owned backend + native adapters | Multi-platform durable cohorts/approval/reservations | Preserve native consent/suppression; no model boolean authority | Native fees plus identity/sync/audit/recovery; APIs do not bypass licensing |
| Human CRM review/drafts | Insufficient cost/consent/contract evidence | Evidence-backed purpose, no preference resets | Owned execution/handoff; closed ticket does not prove delivery |

Changing HubSpot maximum requires appropriate Super Admin/Modify Billing permission. Native caps can constrain new marketing status without lowering existing tier prices; quota notifications are not financial or recipient approval.[S1][S5]

## 🧪 Retention, cost and capacity experiment

Measure authorized delivered outreach, actual renewal/incremental effect, incorrect contact, unexpected upgrades, effective demotions and service cost. Active people, sends and renewals have different denominators.

HubSpot TCO follows contracted tier/remaining commitment, messaging/add-ons, integration and review—not removed people times an imagined refund rate. D365 follows tenant/people capacity plus messaging/runtime costs; the10x monthly pool is a planning constraint, not an invented second interaction price.

| Data | Status/provenance |
|---|---|
| Actual renewal/delivery, mistakes, P95, costs/savings | not_measured / JSON null |
| HubSpot clocks, tier and maximum | Official contract/product rules, no account validation |
| D365 rolling people and tenant pool | Official licensing meter, not recipient rights |
| Numeric official_list_price / platform outcome ranking | Unverified / not provided |

[Seven cards](../reports/2026-12-31-commerce-peer/renewal-outreach-capacity/index.en.html) and offline preflight use synthetic counts: scheduled demotions do not free headroom; maximum above tier can still permit upgrades; capacity is not consent. Small example counts are not actual vendor tiers and no CRM is connected.

**Capability watch**: Microsoft explicitly adds inbound form/event-registration interactions to Quota limits reporting from **December2026**, without changing entitlements. This is a verified recent visibility change, not new free quota or a Jan1 launch/popularity claim.[S6]

## 🛠️ Production checklist

- [ ] Separate customer SaaS renewal from the operator's marketing-platform contract.
- [ ] Track billable identity, contact-point consent, message purpose and send evidence independently.
- [ ] Check current tier/counts/reservations/maximum before status promotions and authorize costs.
- [ ] Do not subtract ineffective demotions or promise mid-term price/refund changes.
- [ ] Re-read account update/renewal/timezone, not Beijing calendar assumptions.
- [ ] Verify actual members at maximum, without silent limit increases or channel fallbacks.
- [ ] Match email/brand/subscription or purpose/topic/channel, not paid/unspecified-as-consent.
- [ ] Preserve suppression history, no delete/recreate reset or transactional relabeling.
- [ ] Recheck natively before send; topic opt-in does not override parent denial.
- [ ] Include tenant environments/rolling people/monthly pool and separate Data meters.
- [ ] Reporting visibility is not new entitlement; check SMS and relevant app licensing.
- [ ] Evidence delivery and actual renewal/payment separately; measure savings/effects.

### Official sources

- [S1 · HubSpot billing, tier, maximum and clocks](https://knowledge.hubspot.com/account/understand-marketing-contacts-billing)
- [S2 · Scheduled non-marketing status](https://knowledge.hubspot.com/records/set-contacts-as-non-marketing)
- [S3 · Email-address subscription/brand management](https://knowledge.hubspot.com/records/manage-your-subscription-preferences-and-types)
- [S4 · Subscription status and Not Specified](https://knowledge.hubspot.com/marketing-email/learn-a-contact-s-marketing-email-subscription-status)
- [S5 · Customer Insights tenant licensing/meters](https://learn.microsoft.com/dynamics365/customer-insights/journeys/license-setup)
- [S6 · December2026 quota reporting update](https://learn.microsoft.com/dynamics365/customer-insights/journeys/quota-management)
- [S7 · Send-time contact-point/purpose/channel enforcement](https://learn.microsoft.com/en-us/dynamics365/customer-insights/journeys/real-time-marketing-email-text-consent)

Original AI-assisted study, not actual marketing, billing changes or legal conclusions.
