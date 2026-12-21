# Delivery-support agents: one delivered parcel is not a complete order or universal POD

**Language**: English | [中文](retail-tracking-delivered-split-fulfillment-evidence-selection-faq.md)  
**Shift**: December 21, 2026 · Round 31  
[H5](../reports/2026-12-21-commerce-selection/delivery-evidence/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/delivery-evidence/index.en.html)

## ① 📌 Conclusions

**Orders, fulfillments/parcels, carrier scans and available delivery evidence differ.** One delivered parcel cannot close an entire split order. Missing signature images prove neither loss nor a reason to dismiss a customer; apply approved after-sales policy.

| Path | Fit | Boundary |
|---|---|---|
| Shopify2026-10 | Original order/lines/fulfillments | Multiple fulfillments per order; events belong to fulfillment |
| EasyPost purchased shipment | Label/tracker/eligible evidence | Account/carrier/service support, not every shipment |
| EasyPost standalone | Externally purchased labels | Tracking not purchased-shipment POD/USPS claims entitlement |
| Shippo | Normalized carrier status/notifications | Carrier restrictions/UNKNOWN/non-idempotent notifications |

No actual orders/tracking/POD/registration/carrier contact/refunds. Delivery/support/savings/p95/fees unmeasured.

## ② 🎯 Q&A

### Q1: Does a Shopify Delivered event prove the customer received every line?

No. A fulfillment covers particular order lines/quantities; separate shipments/locations can produce multiple fulfillments. Events describe one fulfillment at a point in time.[S1][S2]

Map authorized customer/order/shipping lines to each parcel and distinguish remaining/returned items. Digital goods do not require shipment scans.

Preserve occurrence versus creation/receipt times, source and timezone. Late old scans and estimated delivery are not current delivery proof. Respect access scopes/protected customer data.[S1][S2]

### Q2: Does EasyPost tracking always provide signatures/photos or USPS claims?

No. delivery_evidence applies to Trackers from purchased EasyPost Shipments, requires enablement and supported carrier/service. Empty means unavailable evidence. Schema types do not guarantee every carrier offers every type.[S3]

Standalone tracking does not acquire purchased-label evidence. Bring-your-own tracking is not USPS Claims API; the documented EP Guard USPS path requires purchased EasyPost labels.[S3]

Public read-only image URLs are not guaranteed permanent. Store necessary authorized evidence under access/retention controls, never publish customer signatures/addresses. Carrier indemnity and merchant customer remedies are separate.

### Q3: Is Shippo UNKNOWN lost, and can repeated callbacks refund repeatedly?

UNKNOWN means not found in the carrier system, not confirmed loss. FAILURE describes a delivery issue rather than a technical API failure; inspect substatus/action_required.[S4]

Tracking webhooks are not idempotent and duplicate registrations can duplicate notifications. Versions affect payloads; carrier-dependent update cadence is not an independently measured instant SLA.[S4][S5]

Automate only within approved customer/order/payment policy. Delivered/empty POD alone decide neither rejection nor refund. Deduplicate after-sales actions and reconcile unknown results.

## ③ 🧭 Architecture

Resolve original-order coverage before tracking/evidence selection.

```mermaid
flowchart TD
    A["Retail delivery support"] --> O["Authorized customer/order/shipping lines"]
    O --> F["Per-fulfillment/parcel mapping"]
    F --> S["Shopify original events"]
    F --> E["EasyPost purchased/standalone"]
    F --> P["Shippo carrier status/history"]
    S --> V["Current parcel facts/source/time"]
    E --> V
    P --> V
    V --> D{"Order coverage/evidence understood?"}
    D -->|Yes| R["Approved after-sales policy"]
    D -->|No/conflict| H["Explicit unknown/evidence/review"]
```

Tracking and POD availability are not payment instructions.

```mermaid
flowchart LR
    Order["Original order/line/fulfillment"] --> Map["Customer/parcel/tracker identity"]
    Carrier["Authorized carrier events"] --> Ingest["Version/mode/source/deduplication"]
    Ingest --> Map
    Map --> Facts["Parcel facts/gaps"]
    Evidence["Applicable protected POD"] --> Facts
    Facts --> Policy["Policy/review/amount authority"]
    Policy --> Action["Authorized replacement/refund/follow-up"]
    Action --> Original["Original order/payment/new shipment outcome"]
```

Repeated notifications update evidence, not repeat funds actions.

```mermaid
sequenceDiagram
    participant Carrier
    participant Intake
    participant Order
    participant Review
    participant Action
    Carrier->>Intake: Original event/mode/time
    Intake->>Intake: Source checks/deduplication
    Intake->>Order: Original parcel/fulfillment/lines
    Order-->>Review: Delivered/remainder/evidence/unknown
    Review->>Action: Actual approved after-sales scope
    Action->>Action: Idempotent action/original reconciliation
    Carrier->>Intake: Repeated event
    Intake->>Intake: No duplicate refund/replacement
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Shopify2026-10 | Original split-order support | Scope/customer data/line-event mapping | One fulfillment not whole order; events not funds | Platform/integration/support |
| EasyPost purchase | Shipment/tracker/eligible POD | Label link/account/carrier/service | Evidence not universal, URLs not permanent | Shipping/tracking/evidence/storage/operations |
| EasyPost standalone | External labels | Carrier/tracking/original context | Not purchased-label POD/claims; numbers recycle | Tracking/mapping/manual evidence |
| Shippo | Multi-carrier notifications | Registration/version/history/dedup | Non-idempotent events/UNKNOWN semantics | External labels billed per tracking number, rate unverified |

All costs unmeasured. Tracking numbers are not globally unique or customer credentials. Provider dedup windows do not replace long-lived order/account/mode/tracker identities.[S3]

## ⑤ 🧪 Support/TCO plan and seven cards

```text
Plan:one delivered parcel/digital goods/returns/late old scans
     /standalone no POD/disabled evidence/expired images/UNKNOWN
     /duplicates/recycled numbers/canned test states/unknown refund
Bind=provider/account/mode+order/line/fulfillment+tracker/carrier/parcel
    +event/receipt time+applicable evidence+approved action/funds result
TCO=platform/tracking/labels+events/storage/roles+review/evidence/support
Actual delivery/resolution/prevented loss/p95/fees:not_measured
```

EasyPost test tracking is canned, not production delivery measurement.[S3] Provider update descriptions are not this study's SLA; measure actual carrier/service/market/support outcomes.

[H5](../reports/2026-12-21-commerce-selection/delivery-evidence/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/delivery-evidence/index.en.html) are synthetic readiness, no customer/logistics benchmark.

**Current watch**: Current Shopify objects, EasyPost evidence/standalone and Shippo statuses/notifications read. Schema fields do not establish universal account/carrier access; no same-day launch claimed.

## ⑥ 🛠️ Launch checklist

- [ ] Bind authorized customer/order/shipping lines.
- [ ] Cover every relevant parcel/remainder, not one delivered event.
- [ ] Scope tracker identity by provider/account/mode/carrier/time.
- [ ] Preserve event/receipt times/timezone.
- [ ] ETA not Delivered, UNKNOWN not confirmed loss.
- [ ] Separate purchased/standalone/POD/claims eligibility.
- [ ] Verify actual account/carrier/service/evidence support.
- [ ] Protect signatures/images/addresses, not public reports.
- [ ] Temporary image URLs are not durable evidence alone.
- [ ] Handle duplicate registrations/events/API versions.
- [ ] Test/canned statuses are not production/SLA evidence.
- [ ] Delivered/empty POD alone decide neither rejection nor refund.
- [ ] Define approved automation versus review scope.
- [ ] Idempotent refunds/replacements, reconcile unknown outcomes.
- [ ] Approve actual tracking/POD/contact/funds trials separately.

**Official sources, accessed December22 BJT**

- [S1 Shopify fulfillment](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/Fulfillment)
- [S2 Shopify event](https://shopify.dev/docs/api/admin-graphql/2026-10/objects/FulfillmentEvent)
- [S3 EasyPost trackers/evidence](https://docs.easypost.com/docs/trackers)
- [S4 Shippo tracking](https://docs.goshippo.com/tracking/tracking)
- [S5 Shippo webhooks](https://docs.goshippo.com/tracking/webhooks)

AI-assisted architecture research, no actual tracking/POD/customer/funds actions; not legal/carrier-compensation assurance. No invented service icons.
