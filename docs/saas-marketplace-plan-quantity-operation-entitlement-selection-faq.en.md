# Marketplace SaaS changes: a webhook receipt is not a completed plan or seat change

[中文](saas-marketplace-plan-quantity-operation-entitlement-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/marketplace-change-operations/index.en.html)

## ① Summary: an unchanged Subscribed status can conceal an in-progress commercial change

**Model the change operation separately from the subscription and the service entitlement.** Microsoft Marketplace keeps an active SaaS subscription `Subscribed` while its plan or quantity is being updated. A publisher-side PATCH returning `202`, or a webhook acknowledged with HTTP `200`, does not establish that the requested plan/seats are applied everywhere. [S1–S4]

**Synthetic case:** a retail analytics SaaS customer authorizes an expansion to an eligible plan and then additional seats. The agent prepares the requested change; a deterministic adapter coordinates the Marketplace operation and the publisher's entitlement ledger. There was no purchase, approval, subscription update or customer communication in this research.

This topic concerns **post-activation change coordination**, not the earlier purchase/activation FAQ or generic private-offer acceptance. Official primary bodies were read **2026-12-23 BJT**. S1 documents Fulfillment APIs **v2**, with `api-version=2018-08-31`; that version string is not a new release date. No universal availability, SLA, negotiated discount or channel fee is inferred.

`provenance=synthetic`; `independently_reproduced=false`; commercial metrics are `null` / `not_measured`. This is architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: approval, receipt, operation outcome and access remain distinct

### Q1: can a broadly authorized agent select any public or private plan?

No. S1 requires **explicit end-user approval** before a plan/quantity change. Bind approval to the subscription, target plan or quantity, commercial terms and expiry; publisher API access is not purchasing authority. Use `listAvailablePlans` for this subscription/customer and actual geography, not a scraped catalog. A private target requires the customer's tenant in the plan audience. Respect plan quantity limits and `allowedCustomerOperations`.

The API changes **plan or quantity, not both in one request**. If the desired seat count exceeds the current plan's limits, coordinate the eligible plan change before the quantity change; revalidate after the first operation. Do not promise atomic expansion across both operations.

S1 restricts updates to active/`Subscribed` subscriptions, rejects publisher-side changes for CSP-purchased subscriptions, and documents a post-transfer restriction until renewal. Work with the CSP where required; do not turn beneficiary access or an old approval into a bypass.

### Q2: how do publisher-originated and Marketplace-originated changes meet?

For a publisher-originated change, S1 says call the subscription API first. Its `202` response supplies `Operation-Location`; poll that operation and process the corresponding webhook. Only when the notification says the change is ready should the publisher apply its service-side change, then report operation success/failure. Do not grant the proposed capacity when merely submitting the initial request. [S1][S3]

For a Marketplace-originated change, validate the notification using the established Microsoft Entra validation path and **Get Operation**, match publisher/offer/subscription/action/target, then apply the supported service change and report its result. HTTP `200` acknowledges receipt; it is not the operation PATCH. Use operation IDs to deduplicate retries and serialize conflicting changes per subscription. Unknown extra webhook fields should not cause strict-deserialization failure. [S2][S4]

The webhook examples distinguish the requested top-level `planId`/`quantity` from the nested subscription's current values. Retain both roles rather than overwriting the request with the old nested value. Re-read the authoritative subscription and service entitlement after completion.

### Q3: why must a ten-second callback not wait for an agent or finance reviewer?

S2/S3 document a **10-second operation-response window** for `ChangePlan`/`ChangeQuantity`, including automatic acceptance if no operation response arrives. This is a vendor protocol rule, **not measured latency or an SLA**. A long human approval or model loop inside the callback cannot serve as fail-closed commercial control.

Obtain required approvals and feasibility decisions before initiating changes; keep the callback's validation/application path bounded. Return the documented failure within the supported window when the change cannot be accepted. If a timeout/unknown result occurs, do not claim silence rejected the purchase: read operation, subscription and actual service state, reconcile divergence and escalate any separately authorized repair.

S4 uses request status values `Success`/`Failure`, while its retrieved operation states include `Succeeded`/`Failed` and `Conflict`; S1 prose also uses `Succeed`. Preserve request-versus-response distinctions and verify the actual API contract instead of inventing one normalized enum. A `409` can indicate a newer update already completed; inspect current state before retrying or undoing. This analysis does not extend the change-event rules to every other webhook type; official pages differ on some `Reinstate` acknowledgment wording.

## ③ Three diagrams: eligible changes, dual state and authorized coordination

Logical role labels below are not vendor product icons.

### Decision tree

```mermaid
flowchart TD
    A["Requested SaaS plan or seat change"] --> B{"Explicit exact approval and allowed operation?"}
    B -->|No or unknown| H["Review; do not submit"]
    B -->|Yes| C{"Active subscription; channel and transfer restrictions satisfied?"}
    C -->|No| H
    C -->|Yes| D{"Eligible target plan and quantity limits?"}
    D -->|No| H
    D -->|Yes| E{"Plan and seats both change?"}
    E -->|Yes| F["Plan operation first; revalidate; quantity operation separately"]
    E -->|No| G["Submit single authorized operation"]
    F --> I["Validated webhook; bounded application and operation result"]
    G --> I
    I --> J["Read operation, channel subscription and actual entitlements"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial control plane"]
        U["Authorized customer"] --> A["Agent proposal"]
        A --> P["Exact approval, available plans, CSP and quantity policy"]
        P --> L["Durable change intent and operation ledger"]
    end
    subgraph DP["Fulfillment data plane"]
        L --> S["Marketplace subscription API"]
        S --> O["Asynchronous operation"]
        O --> W["Webhook validation and Get Operation"]
        W --> E["Publisher entitlement adapter"]
        E --> R["Actual service state"]
        E --> K["Operation Success or Failure"]
        K --> O
        O --> C["Subscription readback"]
        C --> X["Three-way reconciliation"]
        R --> X
        L --> X
    end
```

### Authorization and change sequence

```mermaid
sequenceDiagram
    participant U as Authorized customer
    participant A as Agent and policy service
    participant M as Marketplace
    participant P as Publisher adapter
    participant E as Entitlement ledger
    A->>M: Read subscription and available target plans
    U->>A: Approve exact plan or quantity and terms
    A->>M: Submit one supported subscription change
    M-->>A: 202 and Operation-Location
    M->>P: ChangePlan or ChangeQuantity webhook
    P->>M: Get Operation and validate identities and target
    P-->>M: HTTP 200 receipt
    P->>E: Apply preauthorized feasible change
    E-->>P: Actual application result
    P->>M: Operation PATCH Success or Failure in documented window
    A->>M: Read operation outcome and current subscription
    A->>E: Read actual entitlement
    A->>A: Reconcile; separately approve any subsequent change
```

## ④ Comparison matrix: select a coordination contract, not one success flag

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Publisher-originated plan change | Customer-approved expansion/downgrade in publisher UI | Available plans, subscription PATCH, operation polling and webhook | `202` not completion; private audience/CSP/transfer restrictions | Marketplace billing plus publisher service | Plan terms, adapter and support |
| Marketplace-originated change | Customer changes through supported Microsoft administration surface | Validated webhook, Get Operation, bounded service update and operation PATCH | Receipt not acceptance outcome; ten-second automatic-acceptance rule | Channel commercial operation | Always-on endpoint and reconciliation |
| Quantity-only change | Eligible per-seat adjustment | Current bounds, exact approval, separate operation | Cannot combine with plan in one request; not SCIM user creation | Purchased capacity versus identity lifecycle | Seat terms and entitlement operations |
| Operation readback | Track asynchronous change and conflicts | Operation ID, native status and subscription read | `Conflict`/newer update not permission to replay blindly | Channel state, not actual service readiness | Polling, incident review and audit |
| Publisher entitlement ledger | Verify actually usable plan/capacity | Idempotent application and actual state readback | Auto-accepted channel change can diverge from failed service apply | ISV implementation responsibility | Hosting, recovery and customer support |

## ⑤ Cost and benefit: callback windows are protocol values, not performance results

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/marketplace-change-operations/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned delayed/reordered/conflicting-change cases were not executed.

- `C_total = Applicable_plan_and_channel_terms + Endpoint_operations + Change_adapter + Entitlement_reconciliation + Exception_review + Audit_retention`.
- `Approved_change_scope = Subscription + Target_plan_or_quantity + Commercial_terms + Validity`; do not infer price from a tutorial plan payload.
- `Provisioned_capacity = Verified_current_service_entitlement`, not submitted target, received webhook or unchanged `Subscribed` status.
- `B_net = Verified_avoided_work_and_service_errors - Incremental_cost - Verified_loss`; no conversion, latency, financial return or automation rate was measured.

**Official prices:** no numeric Marketplace/channel/plan price list was verified for this case. Private terms, sample prices, metered dimensions and synthetic usage are separate inputs. Volumes, prices and operating time remain unspecified, not zero. The documented ten-second rule is neither a price nor a performance benchmark.

## ⑥ Launch checklist and official sources

- [ ] Confirm actual publisher registration, supported API version and commercial offer.
- [ ] Retain explicit customer approval for the exact change.
- [ ] Read current subscription and allowed customer operations.
- [ ] Check CSP and post-transfer restrictions before offering a self-service action.
- [ ] Select from actual customer-eligible plans and private audiences.
- [ ] Recheck per-plan quantity bounds and geographic scope.
- [ ] Separate plan and quantity operations; avoid an atomicity promise.
- [ ] Store operation IDs and track `Operation-Location`.
- [ ] Validate webhook identity and Get Operation before applying changes.
- [ ] Distinguish top-level requested values from nested current subscription values.
- [ ] Keep callback handling independent of slow agent/human approval.
- [ ] Handle the documented automatic-acceptance window explicitly.
- [ ] Distinguish request `Success`/`Failure` from retrieved status enums.
- [ ] Deduplicate and serialize changes; reconcile conflicts before retrying.
- [ ] Read channel subscription and actual service entitlement after completion.
- [ ] Obtain independent authority for corrective financial or access actions; none executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Fulfillment Subscription APIs v2](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-subscription-api): available plans, change restrictions, explicit approval, asynchronous operations and separate plan/quantity calls.
- **S2** [Implementing the SaaS webhook](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-webhook): HTTP receipt, Get Operation validation, requested/current payload roles and change response window.
- **S3** [SaaS subscription lifecycle](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-life-cycle): active-during-update behavior, origin-dependent sequences and automatic acceptance.
- **S4** [Fulfillment Operations APIs v2](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/pc-saas-fulfillment-operations-api): pending/status/PATCH contracts, status spelling and newer-update conflicts.

AI-assisted original architecture synthesis. Commercial, finance and service owners review actual offers, approvals and entitlement changes.
