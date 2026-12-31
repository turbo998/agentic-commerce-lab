# Commerce-agent cutover: Admin, webhooks and Functions are not one version switch

[中文](commerce-api-version-vector-event-cutover-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2026-12-31 BJT. For subscription bundles and SaaS renewal-event agents. `synthetic` architecture, commercial/model KPIs `not_measured`; no tenant, order or payment APIs called. Later public-document observations will be sealed independently, not substituted for architectural evidence.

## 📌 Executive selection

**Gate releases on a version vector, merchant eligibility and business consent, not one date-shaped API string.** Shopify Admin requests, webhook subscriptions and deployed Cart Transform Functions have separate versions. Schema presence does not establish opt-in, entitlements or runtime eligibility.[S1][S2]

**Beijing midnight is not Shopify's stable cutover.** The policy releases quarterly at 17:00 UTC on the first day: 2027-01-01 17:00 UTC is **2027-01-02 01:00 BJT**. This shift's closing window, 2027-01-01 05:15–05:45 BJT, cannot establish stability merely because its local date is January 1.[S1] This is calendar derivation, not measured shop availability.

Stripe offers another distinction: snapshot endpoints pin payload versions; thin-notification delivery format does not change with API upgrades, but subsequent event/resource retrieval still follows API versioning. **Unversioned notifications do not make business data unversioned, and latest resources are not event-time snapshots.**[S3][S4]

## 🎯 Q&A: why can an upgrade still miss features or duplicate business actions?

### Q1: Why do subscription bundles or new webhook fields remain absent after upgrading Admin?

The official selling-plans/bundles announcement separately requires group `preservesTransformations=true`, a deployed dynamic Function targeting 2027-01+, existing entitlements/runtime eligibility, and a webhook subscription at 2027-01+ to receive `preserves_transformations`. Updating the GraphQL URL does not update those other surfaces.[S2]

Record requested version and actual `X-Shopify-API-Version`. An inaccessible target falls forward to the oldest accessible stable version. Missing fields can mean an old payload or incomplete projection, not explicit merchant false; they must not trigger contract changes by default.[S1]

### Q2: How can parallel old/new receivers avoid duplicate renewal or entitlement actions?

Start the new path in **shadow decoding/decision comparison with no business writes**. Define a cutover, one active consumer, a shared idempotent-action ledger and rollback queues before enabling writes. Use official SDK verification and the raw body; do not redesign signature algorithms. Verified origin is not current business authorization.[S3][S5]

During Stripe snapshot→thin migration, one underlying action can create different event IDs. Retrieve the **complete thin event** and use its documented `snapshot_event` for cross-path deduplication. The initial thin notification does not contain that property. Isolate uncorrelated events rather than matching transactions by nearby timestamps.[S4]

### Q3: Can fetchRelatedObject reconstruct historical refund or renewal authority?

No. Complete-event `changes.before/after`, when present, records changes; related-object GET returns current state. Use current state to revalidate before execution and historical evidence to explain what happened. A currently canceled subscription does not prove it was never valid; a currently refunded payment does not mean funds were never collected.[S4]

Shopify does not guarantee event ordering across or within topics, and delivery alone is insufficient. Reconcile periodically from native systems.[S5] Data repair is not permission to repeat a financial action.

## 🧭 Contract selection, decoding and cutover diagrams

[Interactive lab](../reports/2026-12-31-commerce-peer/study.html#version-vector-cutover) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/version-vector-cutover/architecture.svg)

```mermaid
flowchart TD
    A["Commercial-agent upgrade"] --> B{"Platform and event format?"}
    B -->|Shopify| C["Actual Admin + webhook + deployed Function versions"]
    C --> D["Then opt-in, entitlement and actual shop behavior"]
    B -->|Stripe snapshot| E["Endpoint/SDK compatibility + historical decoding"]
    B -->|Stripe thin| F["Verify notification → complete event / latest resource"]
    E --> G["Shadow compare → single writer → reconcile"]
    F --> G
    D --> G
```

```mermaid
flowchart LR
    O["Old event path"] --> I["Durable inbox: source/version/event identity"]
    N["New path, initially shadow"] --> I
    I --> D["Decode actual version/format; quarantine unknown"]
    D --> H["Historical evidence: event / changes"]
    D --> C["Current facts: native GET"]
    H --> P["Control plane: approval revision + one active writer + action idempotency"]
    C --> P
    P --> E["ERP/access projection; authorized transactions only"]
```

```mermaid
sequenceDiagram
    participant V as Vendor
    participant O as Old handler
    participant N as New handler
    participant L as Action ledger
    V->>O: Old-format event
    O->>L: Verify source/format; process current policy
    V->>N: New event/notification
    N->>V: Fetch complete event and related object as needed
    N->>L: Shadow decisions; compare, do not execute
    Note over O,L: Authorized cutover; one executor per business side effect
    V->>N: Repeated or late event
    N->>L: Cross-path correlation + native resource + action idempotency
    L-->>N: No repeated access/charge if done; reconcile unknown
```

## 📊 Event/version selection matrix

| Path | Fit / ecosystem | Integration and operation | Risk / semantics | Cost |
|---|---|---|---|---|
| Shopify version vector | Bundles, renewals and catalog/ERP synchronization | Separate Admin/webhook/Function inventory, opt-in and response-version readback | URL is not actual version; missing is not false; schema grants no permissions | Compatibility matrix, deployment, reconciliation and exceptions; unmeasured |
| Stripe snapshot | Existing handlers using resource data in event payloads | Endpoint/SDK compatibility, dual-endpoint shadow/cutover | Upgrade and dual delivery do not establish idempotency; retain historical decoders | Payload/storage/testing/migration operation; prices unverified |
| Stripe thin | Decouple notification configuration from resource API upgrades | Fetch complete events/resources and recover retrieval failures | Notification lacks snapshot_event/changes; latest is not historical | Measure extra retrieval/latency; not assumed cheaper |

A version vector is this study's application model, not one vendor field called “latest.”

## 🧪 Release quality, cost and seven-card report

`C_migration = compatibility tests + shadow storage/retrieval + dual-path operation + reconciliation + human exceptions`. Count deliveries, decode differences, expected-action differences, final effects and rollback gaps separately. Twice the notifications is not twice the business.

| Item | Result / provenance |
|---|---|
| Conversion lift, payment success, P95, cutover downtime | `not_measured` / JSON `null` |
| This shift's public-document observations | 12 rounds independently sealed; not merchant API validation or a substitute for architecture evidence |
| 17:00 UTC → following-day 01:00 BJT | Official calendar policy + UTC+08:00 conversion |
| Numeric official_list_price | Not verified; no invented price for extra fetches |

[Seven cards](../reports/2026-12-31-commerce-peer/version-vector-cutover/index.en.html) show synthetic contracts and planned tests, not unmeasured thin-event latency advantages. A document hash change needs semantic review; an unchanged hash does not establish an unchanged merchant rollout.

**Sealed shift supplement:** [Public-document metadata](../reports/2026-12-31-commerce-peer/version-vector-cutover/public-document-observations.json) records 12 rounds across four documents from 23:40 through 04:50 BJT: 48 successful requests, four initial baselines and 44 unchanged follow-up fingerprints. The nominal interval was 30 minutes, with a final deadline sample. This is not a merchant API, model or payment test and establishes neither GA, absence of rollout nor absence of advances elsewhere.

**Capability watch**: Shopify's bundle announcement is dated 2026-11-27 with metadata updated 2026-12-09. Current official Stripe migration guidance was verified; first publication date and daily popularity were not. A detected web-page change is not automatically a capability breakthrough.

## 🛠️ Production architecture checklist

- [ ] Use timezone-aware release times; local midnight/schema presence is not GA.
- [ ] Inventory Shopify Admin/webhook/Function versions, opt-in and eligibility separately.
- [ ] Check actual response version; distinguish missing, explicit false and parsing failure.
- [ ] Preserve raw bodies and official SDK verification; keep secrets out of the model.
- [ ] Shadow first with no side effects; authorize one active writer for cutover.
- [ ] Type thin notifications, complete events and latest resources separately.
- [ ] Use documented snapshot_event correlation; do not guess missing mappings.
- [ ] Deduplicate business actions, not just HTTP deliveries.
- [ ] Retain unprocessed events for rollback, reconcile natively and do not replay money by default.

### Official sources

- [S1 · Shopify API versioning and 17:00 UTC schedule](https://shopify.dev/docs/api/usage/versioning)
- [S2 · Selling plans/bundles: version surfaces and eligibility](https://shopify.dev/changelog/posts/selling-plans-x-bundles)
- [S3 · Stripe webhook versioning](https://docs.stripe.com/webhooks/versioning)
- [S4 · Snapshot→thin migration, snapshot_event and latest-state semantics](https://docs.stripe.com/webhooks/migrate-snapshot-to-thin-events)
- [S5 · Shopify webhook ordering and reconciliation](https://shopify.dev/docs/apps/build/webhooks)

Original AI-assisted architecture study; no merchant rollout validation or production migration.
