# SaaS invoice corrections: editing text and finalizing a replacement have different commercial effects

[中文](saas-finalized-invoice-revision-chain-collection-race-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/invoice-revision-chain/index.en.html)

## ① Summary: a draft revision does not replace the collectible invoice until finalization

**Stripe's replacement-invoice path creates a linked draft; finalizing it voids the original and updates the revision chain.** A supported in-place memo/footer/custom-field edit instead retains the invoice identity, number, amount due and due date. Neither action alone proves collection or a cash refund. [S1][S2]

**Synthetic case:** a retail customer requests a PO-reference correction on a SaaS invoice; a separate case changes the billed line items. The agent must choose the supported correction class, not always void/reissue or silently change the receivable. No invoice, customer, payment, credit note or notification was modified.

This is **finalized-invoice correction identity and collection races**, not installment scheduling, subscription plan changes or tax rounding. Official primary bodies accessed **2026-12-23 BJT**. S1 labels **subscription invoice revisions Public preview**, requiring flexible billing, `send_invoice`, and a live-mode Billing plan that supports revisions. Do not copy this preview label to every one-off correction, or assume support for automatic-charge subscription revisions.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: classify the correction and revalidate the original before committing it

### Q1: when should a PO-reference correction retain the original invoice?

S1 supports changing `description` (memo), `footer` and `custom_fields` on eligible `open`/`uncollectible` invoices without a revision. The invoice keeps its number and financial state; this does not change amount due or due date. Setting `custom_fields` replaces the **entire list**, so preserve every intended field rather than patching one entry and silently deleting others.

Restrictions still matter: S1 excludes in-place edits for partial payment, open dispute, processing/scheduled payment, draft revision, `paid`/`void` and an active Checkout-created first-subscription-invoice session. Memo-only is not unrestricted access. Changes do not propagate to future renewal invoices.

The API emits `invoice.updated` when values change but **does not email the customer**. S2's Dashboard flow offers save-only versus an explicitly supported send. Notification is separately authorized; changing a footer does not prove delivery, and legal text can still require legal review. For connected accounts S1 describes rollout/Connect-application enablement requirements, so platform access alone is insufficient.

### Q2: how does the replacement chain change the receivable and its dates?

For eligible monetary/customer-detail corrections, S1/S3 create a draft via `from_invoice` with action `revision`. Creating that draft does not yet update `latest_revision` or void the original. Finalization does; subsequent finalized revisions update the previous invoices' latest pointer. Track original ID, revision ID, actual status and chain pointers rather than summing every historical invoice as collectible revenue.

The new draft is not an immutable byte-for-byte copy: current customer data can affect tax, additional customer balance can affect the amount due, and original `auto_advance=true` becomes false on the revision. Pending invoice items are not simply pulled in. Review the actual returned lines, discounts, balances, tax, due date and collection behavior before authorizing finalization.

S1's overview says credit notes are not copied, but its explicit constraints say **invoices with credit notes cannot be revised**. Use that restriction as the safe documented boundary; do not design a dropped-credit-note-and-reissue workflow from the earlier prose. Obtain vendor clarification for a conflicting actual contract rather than assuming old credits can be replayed.

Finalization has a new `finalized_at`. PDF/receipt invoice date can be governed by `effective_at`, whose carry-forward behavior depends on API version and which can be changed only while draft. A displayed date is not a changed legal service period or license entitlement. Preserve original audit history; do not backdate corrections to bypass controls.

### Q3: what happens if the customer pays the original while the revision is being reviewed?

S1 allows at most one draft revision for the source invoice. A draft can exist while the original is still payable. If the original becomes `paid`/`void` or has a processing PaymentIntent, revision finalization is blocked; processing payments can also prevent revision creation.

Re-read the original and payment state immediately before finalization; handle the native refusal as a state race, not a reason to create an unrelated invoice, cancel a processing payment or reopen a paid debt. A stale correction approval must not become a second collection. Supported paid-invoice adjustments require their own applicable workflow and authority.

S2 says customers following an old invoice email's pay link are redirected to the latest hosted invoice after revision, while older PDFs remain available. Therefore retaining old documents does not prove the old receivable remains collectible. Changing email also does not revoke previous recipients' access through older invoice emails. Do not promise link revocation from an address update.

Changing the collection method to automatic charge is a separate commercial change, not harmless document formatting. S2 explicitly prompts awareness of the change. Verify customer authority, available method, account eligibility and actual resulting state; no charge or email was attempted here.

## ③ Three diagrams: correction type, revision identity and finalization authorization

Text labels describe logical roles; there are no invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Finalized invoice correction"] --> B{"Only supported memo, footer or custom fields?"}
    B -->|Yes| C["Check in-place edit restrictions and legal content"]
    C --> D["Authorized edit; preserve ID, due amount and complete fields"]
    B -->|No| E{"Eligible replacement and no credit-note/payment restriction?"}
    E -->|No or unknown| H["Finance exception or supported alternative"]
    E -->|Yes| F["Create linked draft and review actual recalculated values"]
    F --> G{"Original still eligible at finalization?"}
    G -->|No| H
    G -->|Yes| I["Finalize revision; read original void and latest chain"]
    D --> J["Notification and money outcomes separately"]
    I --> J
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial correction control plane"]
        A["Agent classifies requested change"] --> P["Finance/legal authority and exact correction scope"]
        P --> R["Review actual revised terms and amounts"]
    end
    subgraph DP["Invoice and payment data plane"]
        O["Original invoice and actual payments"] --> E["Eligibility and race check"]
        E --> M["Supported in-place text edit"]
        E --> D["Linked draft revision"]
        D --> R
        R --> F["Native finalization gate"]
        O --> F
        F --> C["Original void and latest revision chain"]
        M --> L["Reconciliation and audit history"]
        C --> L
        L --> N["Separately authorized send or collection"]
    end
```

### Authorization and finalization sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant I as Invoice adapter
    participant F as Finance owner
    participant P as Payment ledger
    A->>I: Read original, revision chain, credit notes and edit eligibility
    A->>F: Classify text edit versus financial replacement
    F->>I: Authorize exact supported draft replacement
    I-->>A: Linked draft and current tax, balance and collection settings
    A->>F: Review actual draft, dates and amount due
    F->>I: Authorize finalization
    I->>P: Read current original payment state
    alt Original remains eligible
        I->>I: Finalize supported revision
        I-->>A: Original void, new invoice and latest pointers
    else Original paid, void or payment processing
        I-->>A: Native refusal; preserve real payment and correction exception
    end
    Note over A,F: Email, automatic charge or refund require separate authority
```

## ④ Comparison matrix: preserve the appropriate document and financial identity

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| In-place text/custom-field edit | Supported PO reference or legal-text correction | Eligible original, whole-list fields and actual update | Partial/disputed/processing/other restrictions; no automatic email | Invoice presentation and audit | Review, adapter and support |
| One-off linked revision | Eligible line/customer-detail correction | `from_invoice`, actual draft, finalization and latest chain | Original remains active until finalization; no credit-note invoices | Receivable replacement, not refund | Billing terms and reconciliation |
| Subscription revision | Supported subscription invoice correction | Public preview, flexible billing, `send_invoice`, live plan support | No pending update; not universal autocharge support | Gated Billing capability | Plan eligibility and preview integration |
| Draft finalization | Approved replacement commitment | Current original/payment eligibility and native result | Concurrent payment can block; one draft per source | Authoritative invoice transition | Exception handling and audit |
| Separate notification/collection | Send updated document or approved payment action | Actual send/charge path and results | Edit is not delivery; collection-method change not formatting | Customer communication and money authority | Delivery, processing and recovery |

## ⑤ Cost and benefit: revisions are not additional sales or refunds

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/invoice-revision-chain/index.en.html) retains `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No live revisions, error reduction or execution latency were measured.

- `Collectible_document = Current_native_invoice_state_and_finalized_revision_chain`, not every invoice ID in historical exports.
- `Revision_draft_amount_due = Actual_returned_amount_after_current_data_and_balance_rules`, not assumed equality with the original.
- `Correction_cash_flow = Actual_independent_payment_or_refund_events`; draft/edit/finalize status alone is not cash.
- `C_total = Applicable_Billing_terms + Correction_classification + Legal_review + Draft_and_payment_reconciliation + Notification_controls + Exceptions`.
- `B_net = Verified_avoided_work_and_duplicate_collection - Incremental_cost - Verified_loss`; no invented ROI.

**Official prices:** no numeric Billing/revision/processing fee list was verified. Documentation's sample line quantities and invoice amounts are not prices or synthetic workload assumptions. Volume, operating time and benefit remain unspecified, not zero.

## ⑥ Launch checklist and official sources

- [ ] Classify in-place supported text edits versus financial replacement.
- [ ] Verify actual account/Connect rollout and API version.
- [ ] Check subscription public-preview/flexible/send-invoice/plan requirements.
- [ ] Respect pending-subscription-update restrictions.
- [ ] Read actual credit notes and reject unsupported revisions.
- [ ] Preserve all intended custom fields in replacement-list updates.
- [ ] Check partial payment, dispute, processing and scheduled-payment restrictions.
- [ ] Track original, draft and latest finalized revision identities.
- [ ] Review current customer/tax/balance effects and `auto_advance`.
- [ ] Do not add pending invoice items or replay credits by assumption.
- [ ] Validate actual due/effective/finalized dates and legal requirements.
- [ ] Re-read original payment state immediately before finalization.
- [ ] Handle native refusal without duplicate debt or unsupported payment cancellation.
- [ ] Reconcile void historical versions rather than count them as new revenue.
- [ ] Separate saving, emailing and changing collection authority.
- [ ] Do not promise old-link revocation from email changes; no operations executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [API finalized-invoice edits](https://docs.stripe.com/invoicing/invoice-edits.md?testing-method=with-code): correction classes, public preview, linked drafts, balance/tax changes, races, restrictions and explicit credit-note constraint.
- **S2** [Dashboard finalized-invoice edits](https://docs.stripe.com/invoicing/invoice-edits.md?testing-method=without-code): replacement/save/send distinctions, collection awareness, old email access and latest-page navigation.
- **S3** [Create invoice API](https://docs.stripe.com/api/invoices/create): draft creation, `from_invoice` and explicit collection/advancement fields. Its example API version is not a GA announcement.

AI-assisted original architecture synthesis. Finance, legal and customer-service owners approve actual corrections and financial actions; none executed.
