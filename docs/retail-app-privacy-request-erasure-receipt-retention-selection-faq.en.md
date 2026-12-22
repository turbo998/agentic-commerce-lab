# Retail service agents: privacy-request receipt is not downstream export or erasure completion

[中文](retail-app-privacy-request-erasure-receipt-retention-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/privacy-request-fulfillment/index.en.html)

## ① Summary: a successful webhook acknowledgment is not a deletion certificate

**Separate request reception, store-scoped identity resolution, legal retention decisions and downstream completion.** Shopify App Store apps must implement `customers/data_request`, `customers/redact` and `shop/redact`, even if the app claims not to collect personal data. A successful response acknowledges receipt; it does not prove an export reached the merchant or copies were deleted. [S1]

**Synthetic case:** a retail support agent uses order data, retrieval indexes and a case-management system. The app must fulfill applicable merchant/customer requests across those stores and contracted service providers without exposing data in the webhook response or deleting another store's customer because an email matches.

This is **retail app rights-request fulfillment and uninstall cleanup**, not observability log formatting or checkout authority. No customer data was accessed, exported or deleted; no messages or emails were sent. The architecture is a proposal, not a legal compliance certification.

Official primary bodies accessed **2026-12-23 BJT**. S3 identifies its last update as **2026-10-07**; this is the terms' stated date, not a product launch. Verify current app distribution, API/version/scopes, protected-data approvals, merchant agreement, processors and applicable law. Public-app requirements do not imply identical custom-app review. No new GA, universal statutory deadline or uptime SLA is asserted.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. This is architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: use different clocks and evidence for each obligation

### Q1: what does an acknowledgment mean, and where should the requested data go?

Use the platform's established delivery verification, then durably record the authenticated store/topic/request and enqueue work before acknowledging accepted work. This durable-inbox design is a proposed reliability control, not a claim that Shopify supplies your app's completion ledger. S1 requires a 200-series receipt response and specifies rejection of invalid deliveries; use official libraries rather than custom protocol inventions. [S1][S4]

For `customers/data_request`, identify stored data from customer fields and `orders_requested` in the **correct store**. The customer object can contain only email; do not assume a numeric customer ID is always present, or search every tenant by email. Resolve ambiguity through the authorized merchant/privacy workflow. Send the resulting data to the store owner through an approved protected channel, **not in the webhook response**. This research sends nothing. [S1]

Keep a request record distinct from delivery deduplication. Shopify's classic delivery retries retain `X-Shopify-Webhook-Id`; separate subscriptions can produce distinct delivery IDs for one merchant action, correlated by `X-Shopify-Event-Id`. Idempotent request work and downstream receipts still matter. Deduplicating a delivery must not cause unfinished deletion work to be forgotten. [S4]

### Q2: are the five-day, 48-hour and 30-day values the same deadline?

No. S1 says a customer-redaction payload is sent **five days after the deletion request**; if the customer receives a scheduled gift card, it is withheld until that card is delivered. These are platform delivery semantics, not an app-observed deletion latency or permission to delete active commerce records indiscriminately.

The same page says `shop/redact` is sent **48 hours after uninstall**. It directs deletion of all stored **Merchant Data**, including business, financial, product and customer data—not only email or names. S3 §6.2.3 requires deleting originals/copies/reproductions within **30 days** for its listed triggers, including uninstall, subject to applicable law prohibiting deletion or varying the deadline; it requires prompt notification to Shopify if unable to comply. Do not restart the uninstall clock when the later webhook arrives. [S1][S3]

S1 separately says to complete a compliance action within **30 days of receiving the request**, with a legal-retention exception. Preserve both the request clock and uninstall/other contractual trigger. Qualified privacy/legal owners determine applicable duties, exceptions, notification and due date; do not mechanically choose a later deadline or claim these platform terms replace GDPR/CPRA law.

For legally retained information, the guide says not to complete the prohibited redaction. Proposed controls are a documented retention reason, limited purpose/access, review owner and truthful partial/held status. Do not silently mark the whole request deleted or retain everything indefinitely under a generic “finance” label.

### Q3: does app uninstall, API redaction or a missing field prove our copies are gone?

No. Protected customer data approval and API scopes control access; they do not erase an application's existing database, retrieval index, export, support attachment, cache or provider copy. Shopify can return HTTP 200 with GraphQL errors/redacted fields when access is not approved. `null` is not proof the customer never existed, the request has no data or downstream deletion succeeded. [S2]

Map collection, transfer, storage, use, sharing, retention and deletion for the actual app. Include agent memory/retrieval chunks only where they actually hold or derive from Merchant Data; do not assume embeddings are anonymous. Require processor-specific evidence and a backup/restore handling policy consistent with law and contract. Do not promise immediate physical deletion from every backup without evidence. A restored environment must not silently republish data already subject to a valid deletion decision.

S3 requires service-provider agreements limiting use to app services and protective handling; using a model provider does not transfer the developer's responsibilities. Avoid putting raw requests, exports or customer identities in general model prompts/telemetry. Keep minimized completion evidence with an approved retention policy rather than retaining the original personal-data payload as the permanent audit record. Consent for a purchase or app install is not blanket permission for unrelated reuse. [S2][S3][S5]

## ③ Three diagrams: request decision, data lifecycle and authorization sequence

Diagrams use logical text labels, not invented product icons.

### Privacy request and completion decision tree

```mermaid
flowchart TD
    A["Platform-verified store-scoped request"] --> B["Durable request record and receipt"]
    B --> C{"Request topic?"}
    C -->|Data request| D["Resolve actual customer and requested order scope"]
    C -->|Customer redact| E["Resolve customer data and retention decision"]
    C -->|Shop redact| F["Inventory all Merchant Data and uninstall clock"]
    D --> G["Authorized protected export to store owner"]
    E --> H{"Legal retention prohibits deletion?"}
    F --> H
    H -->|Yes for specific records| I["Restricted retained subset and explicit exception"]
    H -->|No| J["Idempotent downstream deletion work"]
    G --> K["Verify fulfillment evidence, not receipt alone"]
    I --> K
    J --> K
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Privacy control plane"]
        P["Merchant agreement and privacy owner"] --> R["Purpose, scope, trigger and retention policy"]
        R --> A["Agent explanation without raw customer payload"]
    end
    subgraph DP["Request fulfillment data plane"]
        W["Established platform verification"] --> I["Durable store-scoped inbox"]
        I --> L["Request and obligation ledger"]
        R --> L
        L --> D["Application database and case records"]
        L --> X["Retrieval, cache and export inventory"]
        L --> S["Contracted service-provider actions"]
        D --> V["Verified destination-specific receipts"]
        X --> V
        S --> V
        V --> L
        L --> B["Backup/restore policy and retained exceptions"]
        L --> O["Authorized merchant export or completion report"]
    end
```

### Request authorization and fulfillment sequence

```mermaid
sequenceDiagram
    participant S as Shopify
    participant I as Verified inbox
    participant P as Privacy owner and policy
    participant W as Fulfillment worker
    participant D as Application stores and processors
    S->>I: Store-scoped compliance delivery
    I->>I: Established verification, durable record and deduplication
    I-->>S: Receipt only, no customer export
    I->>P: Exact topic, scope, trigger and applicable clocks
    P->>W: Authorized export or deletion with bounded retention exceptions
    W->>D: Idempotent scoped actions
    D-->>W: Actual per-store completion or exception evidence
    W->>W: Reconcile missing work and backup/restore policy
    W-->>P: Export destination or completion/retention evidence
    P-->>I: Final obligation status, not merely HTTP success
```

## ④ Comparison matrix: select a rights workflow, not an HTTP success rule

| Workflow / signal | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| `customers/data_request` | Merchant requests customer's stored data | Store/customer/order resolution and protected merchant delivery | Email-only identities possible; response is receipt, not export | App-held data and actual requested scope | Discovery, export review and protected delivery |
| `customers/redact` | Customer-specific redaction | Durable request, processor actions and retention decision | Platform delay/gift-card condition not completion; no cross-tenant email matching | Specific customer/orders, not automatic shop-wide deletion | Deletion adapters, exception review and verification |
| `shop/redact` | App uninstall data cleanup | Uninstall trigger plus all Merchant Data inventory | 48-hour event not new 30-day start; includes non-PII business data | App/processor copies, not authority to delete merchant platform orders | Broad cleanup, processor and backup/restore operations |
| Protected-data approval / API redaction | Minimize and authorize data access | Actual app type, scopes, approved fields and GraphQL errors | HTTP 200/null not erasure proof; development not production review | API access control, not stored-copy deletion | Approval, minimization and error handling |
| Obligation ledger and retention exceptions | Prove complete versus partial/held work | Per-destination receipts, accountable reasons and minimum audit data | No blanket indefinite retention or fabricated deletion certificates | Proposed app architecture, not vendor-provided legal certification | Privacy operations, audit and recovery |

## ⑤ Cost and benefit: distinguish delivery timeouts from rights-fulfillment work

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/privacy-request-fulfillment/index.en.html) has `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No real requests or privacy tests were executed.

- `C_total = Applicable_platform_and_hosting + Durable_inbox + Data_inventory_and_adapters + Protected_export + Deletion_and_processor_work + Retention_review + Backup_restore_controls + Audit_and_recovery`.
- `Open_obligations = Received_valid_requests - Verified_completed_requests`, calculated over the same cohort and cutoff, with partial/legally-held/unknown cases reported separately—not subtracted as completed.
- Track contractual trigger, webhook receipt, applicable deadline and actual completion separately; subtracting dates does not create a measured SLA or a universal legal deadline.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no compliance rate, conversion gain, model accuracy or ROI was measured.

**Official list prices:** no numeric Shopify/privacy-processor fee schedule was verified for this workflow. Obtain account/app/hosting/provider and legal-service terms separately. Synthetic request volumes and operating times are unspecified, not zero. Published webhook response limits are platform requirements, not measured deletion performance.

## ⑥ Launch checklist and official sources

- [ ] Determine actual app distribution and mandatory compliance subscriptions.
- [ ] Use established platform delivery verification before processing.
- [ ] Persist accepted work before receipt; never include export data in the response.
- [ ] Separate delivery IDs, request identities and downstream completion states.
- [ ] Resolve customer/order scope within the correct store, including email-only cases.
- [ ] Deliver requested data to the authorized store owner through a protected channel.
- [ ] Preserve uninstall/other contractual triggers separately from webhook arrival.
- [ ] Distinguish five-day, 48-hour and 30-day conditions with legal-owner review.
- [ ] Inventory all Merchant Data for shop cleanup, not only direct identifiers.
- [ ] Include actual databases, retrieval, caches, exports, attachments and processors.
- [ ] Record destination-specific deletion/export receipts and unresolved work.
- [ ] Document narrow lawful retention and required notification instead of false completion.
- [ ] Govern backups and restored copies without claiming unverified physical erasure.
- [ ] Treat API redaction/HTTP 200 as access results, not downstream deletion proof.
- [ ] Minimize model/telemetry exposure and retained audit personal data.
- [ ] Validate configuration and subscriptions separately; manually triggered delivery is not subscription proof.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Shopify privacy law compliance](https://shopify.dev/docs/apps/build/compliance/privacy-law-compliance): mandatory topics, response versus export, delivery timing, scope and contractual deletion clock.
- **S2** [Protected customer data](https://shopify.dev/docs/apps/launch/protected-customer-data): app-type approval, data minimization, redacted responses, retention and access controls.
- **S3** [Shopify API License and Terms of Use](https://www.shopify.com/legal/api-terms): stated update 2026-10-07; service providers, Merchant Data, deletion triggers/exceptions and notification.
- **S4** [Verify webhook deliveries](https://shopify.dev/docs/apps/build/webhooks/verify-deliveries): established verification, classic delivery deduplication and receipt/queueing semantics. No cryptographic analysis was conducted.
- **S5** [Shopify privacy requirements](https://shopify.dev/docs/apps/launch/privacy-requirements): privacy policies, rights workflows and jurisdiction-specific legal review.

AI-assisted original synthesis, not legal advice. Privacy/legal owners approve actual retention, rights fulfillment and customer/merchant communications.
