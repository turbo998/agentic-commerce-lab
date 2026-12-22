# B2B purchasing agents: proposed PO changes, implemented revisions and supplier acknowledgment are separate facts

[中文](b2b-po-change-order-active-revision-supplier-acknowledgment-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/po-revision-acknowledgment/index.en.html)

## ① Summary: editing a change order does not replace the active downstream PO

**Bind every action to the actually effective document version and configured acknowledgment workflow.** Oracle Procurement 26D preserves the currently approved purchasing document while a change order is being created/approved; that current document remains downstream truth until the change process applies a new version. Internal-only changes do not create a supplier-visible revision. A separate opt-in feature can allow receiving/invoicing before formal supplier acknowledgment. [S1–S4]

**Synthetic case:** an enterprise procurement assistant proposes a delivery-date or remaining-quantity change for ordinary retail office supplies. It must explain the difference between a draft proposal, internal approval, supplier communication/response and implementation. No industrial maintenance scenario is involved.

This study is **existing PO revision authority and supplier response**, not call-off commitment limits, RFQ awards, service milestones or retail order-edit payment collection. No PO, change order, supplier acknowledgment, message/email, receipt, invoice or payment was operated.

Official primary bodies accessed **2026-12-23 BJT**. Oracle sources are explicitly **26D**; the acknowledgment-delivery behavior is **opt-in** and PO-specific. The Dynamics 365 comparison depends on actual change management, workflow and vendor collaboration configuration. Documentation is not a new GA/date announcement, production enablement, supplier legal consent or SLA.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics are `null`. Architecture readiness only, not a measured model benchmark.

## ② Q1 / Q2 / Q3: make the revision and response provenance explicit

### Q1: when does a proposed Oracle change become downstream truth?

S1 says the approved document remains the source for receipts, invoices and agreement sourcing while changes are created/approved. The new version is applied only after the required approval, acceptance and validation process is complete. A model-generated PDF, submitted change, approval notification or supplier suggestion is not by itself the implemented revision.

At implementation, Oracle validates again. If the change is no longer valid, it cancels that change order and notifies the initiator rather than blindly applying stale inputs. Capture the original PO/revision, change-order identity, old/new field values, approval/response evidence and actual implementation result. Concurrent receipts, invoices or another revision can change what remains valid. Reconcile native results before making a new proposal or retrying uncertain work. [S2]

Distinguish supplier-facing terms—products/services, schedule, payment terms—from internal control attributes such as funding cost centers. Oracle classifies internal-only changes separately: they are not communicated to the supplier and do not increment the external document revision, although their history is retained. No revision-number change does not mean “no internal financial change,” and an internal label must not be used to hide a supplier-facing amendment. [S3]

### Q2: does a missing acknowledgment always block receipts and invoices?

No universal answer is valid. Oracle's **Allow Delivery on Purchase Orders That Are Pending Supplier Acknowledgment** feature lets qualifying orders become `Open` after approvals/signature and permits ASN, receipts and invoices without waiting for formal acknowledgment. This changes execution gating, not proof the supplier explicitly accepted every term. [S4]

The opt-in transition matters: the guide says **existing** orders/change orders already in Pending Supplier Acknowledgment still need acknowledgment before implementation. Do not assume enabling the feature retroactively opens them. After opt-in, Required Acknowledgment uses Yes/No, mapped from the earlier options; newly created acknowledgment-required orders cannot use the same spreadsheet acknowledgment task documented for the earlier path.

The **Orders Pending Acknowledgment** infolet uses different predicates: an initial order stops being tracked as pending when formal acknowledgment **or** ASN/receipt/invoice is processed; a later revision remains pending until formal acknowledgment for the latest revision. An empty infolet is not an immutable supplier-acceptance certificate. Keep formal acknowledgment and operational activity separately.

The guide allows buyers to acknowledge on behalf of suppliers and procurement agents to record offline acknowledgment. Preserve actor, source channel, time and underlying supplier evidence; an app-recorded status alone is not independent supplier speech. Also, buyer-managed transportation acknowledgment no longer automatically updates promised ship date under the opt-in feature. Read the actual schedule rather than invent a new promise. [S2][S4]

### Q3: can Dynamics confirmation or cancellation be treated as Oracle implementation?

No. Dynamics 365 without change management can create an already Approved PO; with change management it generally starts Draft and uses Request change/reapproval rules. Approved is not universal proof a human reviewed the document. Vendor external review, confirmation and actual workflow behavior remain configuration-specific. [S5]

Dynamics' pro-forma confirmation only creates a report, without confirmation journal entries. Actual confirmation stores the confirmed version and can invoke enabled order/budget checks. A vendor rejection can leave external-review status while recording reasons/suggestions. Do not equate “still external review” with “no supplier response,” or a generated report with committed confirmation.

For partly delivered lines, Dynamics limits changing ordered quantity in Draft and documents delivery-remainder handling. Cancellation only covers eligible unregistered/unreceived/uninvoiced remainder; change-managed cancellation must complete workflow. Do not delete confirmed orders, reduce already received/invoiced obligations or split around reapproval to match a model's proposed total. Native document controls and accountable procurement review—not cross-vendor status-name translation—govern the action. [S5]

## ③ Three diagrams: change authority, versioned architecture and order sequence

Text labels describe logical roles; no invented product icons are used.

### Revision and execution decision tree

```mermaid
flowchart TD
    A["Existing PO change proposal"] --> B["Read actual active version and downstream activity"]
    B --> C{"Only internal control attributes?"}
    C -->|Yes| D["Native internal approval/history; no invented supplier revision"]
    C -->|No| E["Supplier-facing external change workflow"]
    E --> F{"Which acknowledgment feature and transition apply?"}
    F --> G["Validate approval, response and implementation under actual configuration"]
    D --> G
    G --> H{"Native implementation successful?"}
    H -->|No or unknown| I["Keep actual active version; reconcile or review"]
    H -->|Yes| J["Read effective document and remaining obligations"]
    J --> K["Explain formal acceptance and execution eligibility separately"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Procurement control plane"]
        U["Authorized requester and buyer"] --> A["Agent field-difference proposal"]
        A --> P["Scope, current version, workflow and budget policy"]
    end
    subgraph DP["Versioned procurement data plane"]
        P --> C["Native change-order draft and approval"]
        C --> S["Supported supplier communication and response record"]
        S --> V["Native implementation revalidation"]
        C --> V
        V --> D["Actual effective PO and change history"]
        D --> R["Authorized receipt and invoice eligibility"]
        R --> L["Remaining quantity and financial obligations"]
        S --> H["Formal acknowledgment provenance"]
        D --> H
        L --> H
        H --> E["Truthful buyer/supplier status explanation"]
    end
```

### Authorization, supplier response and implemented order sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant B as Authorized buyer
    participant E as Procurement ERP
    participant S as Supplier response channel
    A->>E: Read active revision, current remainder and feature configuration
    E-->>A: Actual document and downstream state
    A->>B: Proposed old/new attributes and commercial scope
    B->>E: Authorized native change workflow
    E->>E: Validate and route internal approvals
    opt Supplier-facing communication or acknowledgment required by actual flow
        E->>S: Approved proposed terms through authorized channel
        S-->>E: Acceptance, rejection or proposed changes with provenance
    end
    E->>E: Revalidate at implementation
    alt Invalid or unresolved result
        E-->>B: Actual failed/canceled/pending change, not new effective terms
    else Native implementation completed
        E-->>B: Effective document and applicable revision/history
        E-->>A: Execution eligibility and formal acknowledgment facts separately
    end
```

## ④ Comparison matrix: select the configured workflow, not a shared status label

| Path / evidence | Fit | Integration | Risk / prerequisite | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Oracle external change | Supplier-facing schedule/price/terms amendment | Original/changed values, approvals, response and revalidation | Draft/approval not implementation; stale changes can be canceled | Effective purchasing document, not draft downstream truth | Workflow, supplier integration and reconciliation |
| Oracle internal change | Internal control/funding changes only | Native approval and change history | External revision may not increment; do not hide supplier-facing terms | Internal controls, not supplier consent | Internal review, accounting and audit |
| Oracle opt-in delivery before acknowledgment | Approved PO execution need not await formal response | Actual opt-in, transition state, PO and acknowledgment path | Existing pending documents differ; execution not formal acceptance | PO-specific feature, not universal agreement behavior | Configuration governance, monitoring and exceptions |
| Supplier/offline/on-behalf acknowledgment | Record actual supplier response | Actor/channel/time, underlying evidence and latest revision | Status alone not independent supplier acceptance; infolet is derived | Commercial response provenance, not shipment/payment | Supplier operations and evidence handling |
| Dynamics change management/confirmation | Existing D365 procurement | Request change, native reapproval, vendor review and confirmation history | Pro-forma no journal; partial remainder and workflow rules apply | Own ERP semantics, not Oracle status equivalence | ERP/workflow, version review and exception recovery |

## ⑤ Cost and benefit: changed order value is not a realized saving

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/po-revision-acknowledgment/index.en.html) has `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No real change/acknowledgment test ran.

- `Proposed_delta = Proposed_commercial_amount - Current_effective_commercial_amount`, only for comparable currency/scope; this is a proposal, not approved savings or cash.
- `Effective_delta = Actual_implemented_revision_difference`, reconciled with prior receipts/invoices and remaining obligations. Internal accounting changes do not automatically change the supplier amount.
- `C_total = Applicable_ERP_terms + Change_validation + Approval_and_supplier_response + Version_and_remainder_reconciliation + Exception_support + Audit`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no procurement saving, acknowledgment latency, model accuracy or ROI was measured.

**Official list prices:** no numeric ERP/change-order/communication fee schedule was verified. Obtain actual application, integration and supplier-service contracts separately. Synthetic change quantities, prices and work duration are unspecified; unknown does not mean zero.

## ⑥ Launch checklist and official sources

- [ ] Pin the actual ERP release, feature opt-in and approval/acknowledgment configuration.
- [ ] Read the effective original PO and downstream quantities before proposing changes.
- [ ] Preserve old/new field values and exact change-order identity.
- [ ] Classify internal-control versus supplier-facing changes accurately.
- [ ] Do not use draft terms for receipts/invoices before native application.
- [ ] Retain approval, communication, response and implementation as separate evidence.
- [ ] Reconcile implementation revalidation failures and unknown outcomes.
- [ ] Preserve internal change history even without an external revision increment.
- [ ] Verify opt-in treatment of already-pending versus newly created documents.
- [ ] Separate operational eligibility from formal supplier acknowledgment.
- [ ] Record offline/on-behalf acknowledgment actor and actual underlying evidence.
- [ ] Do not treat infolet disappearance as a supplier-acceptance certificate.
- [ ] Read actual promised dates; acknowledgment does not universally update them.
- [ ] Distinguish Dynamics pro-forma reports from confirmed journals.
- [ ] Respect registered/received/invoiced quantities and native remainder controls.
- [ ] Never disable reapproval or fabricate supplier responses to complete a change.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Oracle 26D Change Orders](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/change-orders.html): approved-version preservation and downstream truth.
- **S2** [Oracle change-order lifecycle](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/change-order-life-cycle.html): proposals, approval, dispatch, acknowledgment provenance, revalidation and history.
- **S3** [Internal and external changes](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/Chunk1641134606.html#s20030588): supplier-facing attributes versus internal controls and revision behavior.
- **S4** [Delivery pending supplier acknowledgment](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/how-you-allow-delivery-on-purchase-orders-that-are-pending-supplier-acknowledgment.html): PO-only opt-in, transition caveats, actual response paths and infolet predicates.
- **S5** [Dynamics 365 approve and confirm purchase orders](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-order-approval-confirmation): configuration, pro-forma/confirmation, reapproval and remaining-quantity restrictions.

AI-assisted original architecture synthesis. Procurement/legal/finance owners determine actual contractual effect and approve external communication.
