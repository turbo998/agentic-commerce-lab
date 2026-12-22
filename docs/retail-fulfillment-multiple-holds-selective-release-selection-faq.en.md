# Retail fulfillment controls: resolving one hold must not clear unrelated release conditions

[中文](retail-fulfillment-multiple-holds-selective-release-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/fulfillment-hold-scope/index.en.html)

## ① Summary: omitting holdIds releases all holds, not only the reason the agent resolved

**Shopify's `fulfillmentOrderReleaseHold` explicitly warns that omitted `holdIds` releases every hold on the fulfillment order.** An address-check agent that resolved its issue must select the approved hold IDs, not issue a generic release that also clears an inventory or review hold. [S1][S2]

**Synthetic case:** a retail order has separate address and stock-review holds. The customer clarifies the address, but the stock issue remains. The agent proposes release of the address hold only. No hold, fulfillment, shipment, notification or inventory mutation was executed.

This topic is **multi-reason fulfillment hold identity and selective release**, not cart stock reservations, refund receipt or actual shipment. Official primary bodies accessed **2026-12-23 BJT**. API evidence is pinned to **Admin GraphQL `2026-10`**. S3 dates multi-hold behavior to API **2025-01** and selective release support to **2024-10**; this is not a new December2026 launch.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: use native hold identity rather than a single order-level Boolean

### Q1: how do handle, hold ID and creating app differ?

S1/S4 say an app's hold `handle` is unique **within that app and that fulfillment order**, not globally across stores, apps or orders. Multiple holds need distinct handles in that scope. An omitted handle defaults to an empty string for compatibility; it cannot represent many independent reasons from the same app.

Read/store the actual hold ID, fulfillment-order ID, creating app, handle, reason and `heldByRequestingApp`. A duplicate-handle error does not mean a new hold was created or that the original reason is resolved. Inspect current state and reconcile the intended same-reason hold.

S1 documents up to **10 active holds per app per fulfillment order**. This is an API limit, not measured throughput or recommended business segmentation. Do not release a still-valid hold just to make room. Consolidate only when semantically and commercially approved, or route the capacity/error condition to an owner.

API permissions are not commercial authority over every reason. The policy that an agent normally releases only its own resolved holds is an **application governance rule**, not a claim that the provider natively forbids every cross-app release. Any broader release needs explicit scope and owner approval.

### Q2: why does releasing one hold not imply OPEN, paid or shipped?

Pass the exact authorized IDs in `holdIds`; S2 releases them only if they belong to the specified fulfillment order. Its example with another remaining hold stays `ON_HOLD`. Do not loop “release until OPEN,” omit IDs on retry, or infer success from HTTP status without checking `userErrors` and readback.

If all applicable holds clear, actual order status/supported actions still need reading. `OPEN` is not a fulfillment creation, carrier handoff, bank receipt or inventory reservation guarantee. Payment and availability evidence remain independent prerequisites under the merchant's release policy.

S1's payload can return a **remaining fulfillment order** when a hold applies to selected line items. Persist returned identities and quantities rather than assuming all original lines stayed in one object. S3 also warns that adding a hold to an already-held order with line-item split input is not supported. Validate the specific operation and current supported actions before acting.

Read access and mutation scopes vary by managed/third-party/marketplace fulfillment role. S1/S2 also require the user permission `fulfill_and_ship_orders`. Selecting a hold ID does not cure missing tenant, app or staff authority.

### Q3: why are hold-resource events different from order-status events?

S3 distinguishes **`fulfillment_holds/added` and `/released`**, emitted for individual hold changes, from **`fulfillment_orders/placed_on_hold` and `/hold_released`**, which represent transitions into held state and out of all holds. Releasing one hold while another remains is not the final order-release event.

A system listening only to aggregate state transitions may miss additional reasons added while already held. Use the supported individual-resource stream plus native readback, retaining event deduplication and current hold state. Event arrival alone is not release approval.

S3 describes older GraphQL versions and REST views returning only the oldest active hold, even when multiple exist. A single visible hold in such a view is not proof that no other blocker remains. Pin and verify the actual read/write/webhook versions; do not promote an incomplete compatibility view to authoritative all-clear.

After an uncertain mutation response, read the current authorized hold set. Do not broaden a retry to release-all. If a new reason appears during review, preserve it; corrections and shipment decisions require their own current authority. No provider-side compare-and-swap or cross-system atomic release guarantee was verified here.

## ③ Three diagrams: release scope, reason-ledger architecture and authorization

Logical roles are shown without invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["A fulfillment hold reason is resolved"] --> B["Read full current hold set and native identities"]
    B --> C{"Exact IDs and business authority known?"}
    C -->|No| H["Review; do not issue generic release"]
    C -->|Yes| D{"Selected IDs belong to this fulfillment order?"}
    D -->|No| H
    D -->|Yes| E["Release only explicit authorized holdIds"]
    E --> F["Inspect userErrors and current hold set"]
    F --> G{"Other holds remain?"}
    G -->|Yes| I["Retain ON_HOLD and unresolved reasons"]
    G -->|No| J["Read actual supported actions and merchant fulfillment policy"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial release control plane"]
        A["Agent resolved-reason proposal"] --> P["Reason owner and exact hold-ID approval"]
        P --> L["Durable per-reason authority ledger"]
    end
    subgraph DP["Fulfillment data plane"]
        E["Individual hold events"] --> R["Full native hold-set readback"]
        O["Aggregate fulfillment-order events"] --> R
        L --> S["Selective release adapter"]
        R --> S
        S --> H["Native hold mutations and userErrors"]
        H --> R
        R --> F["Current order state and merchant release policy"]
        I["Independent payment and inventory evidence"] --> F
        F --> X["Separately authorized fulfillment"]
    end
```

### Authorization and selective-release sequence

```mermaid
sequenceDiagram
    participant A as Address agent
    participant O as Reason owner
    participant S as Shopify adapter
    participant W as Fulfillment coordinator
    A->>S: Read current hold IDs, owners and reasons
    S-->>A: Address hold and separate stock-review hold
    A->>O: Evidence resolving only the address reason
    O->>A: Approve exact address hold ID and order
    A->>S: Release explicit authorized holdIds
    S-->>A: Native result and userErrors
    A->>S: Read remaining hold set and actual order state
    S-->>W: Stock hold remains; order still ON_HOLD
    W->>W: Preserve stock review; no shipment from address release
    Note over A,W: Later fulfillment needs all current policy prerequisites
```

## ④ Comparison matrix: select a reason-aware release contract

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Explicit hold-ID release | Resolve a specific approved blocker | Correct order/hold IDs, scopes, staff permission and readback | Remaining holds can keep order held; check native errors | Admin GraphQL fulfillment control | Integration and reason review |
| Omitted-ID release-all | Only an explicitly authorized all-reasons decision | Complete current hold set and broader owner authority | Default clears unrelated reasons; not a safe convenience retry | Broad commercial release action | Elevated review and premature-shipment exposure |
| Per-app handle mapping | Track independent reasons from one app | App/order-scoped handle plus actual hold ID | Not global idempotency; duplicate/limit errors matter | App-level identity mapping | State persistence and exceptions |
| Hold-resource event stream | Observe individual reason changes | Supported added/released events plus native reads | Not the same as aggregate order transition | Event-to-state reconciliation | Monitoring and event handling |
| Legacy single-hold view | Compatibility inquiry only | Verify actual version and visible scope | Oldest visible hold not exhaustive all-clear | Older GraphQL/REST limitations | Migration and adapter maintenance |
| Fulfillment coordinator | Decide actual shipment eligibility | Current holds, actions, inventory/payment and policy | Hold removal alone is not shipped or paid | Merchant/WMS/carrier boundary | Operations and recovery |

## ⑤ Cost and benefit: fewer holds is not a measured release or shipping improvement

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/fulfillment-hold-scope/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No hold processing, shipment accuracy or release-time improvement was measured.

- `Approved_release_set = Explicit_current_hold_IDs_with_resolved_reasons_and_authority`.
- `Remaining_holds = Actual_native_readback_after_mutation`, not a local set subtraction assumed atomic across concurrent apps.
- `Shipment_eligibility = Current_supported_actions + Merchant_policy + Required_payment_and_inventory_evidence`; no Boolean “one check passed” shortcut.
- `C_total = Applicable_platform_and_app_terms + Reason_identity_state + Event_reconciliation + Owner_review + Fulfillment_integration + Exceptions`.
- `B_net = Verified_avoided_work_and_premature_shipments - Incremental_cost - Verified_loss`; no invented ROI.

**Official prices:** no numeric Shopify/app/fulfillment fee schedule was verified. The API hold limit is not a price or a workload measurement. Synthetic order volume, review time and loss exposure remain unspecified, not zero.

## ⑥ Launch checklist and official sources

- [ ] Pin actual GraphQL and webhook versions.
- [ ] Read the complete native hold set, not a legacy oldest-only view.
- [ ] Map store, app, fulfillment order, hold ID and scoped handle.
- [ ] Preserve independent reasons and their owners.
- [ ] Respect duplicate-handle and active-hold limits.
- [ ] Do not remove valid reasons just to create capacity.
- [ ] Check actual scopes and staff fulfill/ship permissions.
- [ ] Bind release approval to explicit hold IDs and resolved evidence.
- [ ] Require separate broad authority for release-all.
- [ ] Never omit holdIds as an uncertain-result retry fallback.
- [ ] Inspect GraphQL userErrors and actual readback.
- [ ] Persist returned split/remaining fulfillment-order identities.
- [ ] Distinguish resource events from aggregate order transitions.
- [ ] Preserve other/new concurrent blockers.
- [ ] Re-read inventory, payments and merchant release policy before fulfillment.
- [ ] Do not equate OPEN with shipped, paid or guaranteed inventory; none executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Place fulfillment hold, 2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/fulfillmentOrderHold): permissions, handles, API limit, native errors and remaining-order payload.
- **S2** [Release hold, 2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/fulfillmentOrderReleaseHold): explicit IDs, omitted-ID all-release warning and remaining-hold behavior.
- **S3** [Multiple-hold migration changelog](https://shopify.dev/changelog/posts/apply-multiple-holds-to-a-single-fulfillment-order): effective versions, split restrictions, individual/aggregate events and legacy views.
- **S4** [FulfillmentHold object, 2026-10](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/FulfillmentHold): native identity, creating-app fields and scoped handle.

AI-assisted original architecture synthesis. Merchant fulfillment and reason owners approve actual releases and shipments; none executed.
