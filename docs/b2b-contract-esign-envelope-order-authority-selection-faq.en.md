# B2B contract signing agents: who can issue a PO or pay after signature?

**Language**: English | [中文](b2b-contract-esign-envelope-order-authority-selection-faq.md)  
**Shift**: December21,2026 · Round7  
[Interactive H5](../reports/2026-12-21-commerce-selection/esign/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/esign/index.en.html)

## ① 📌 Conclusions

**Completed e-signing can trigger an authorized workflow; it does not collapse contract effectiveness, purchasing authority, ERP orders and money into one state.** Automation need not add a redundant human click when valid preauthorization covers the current version and transaction.

| Need | Preferred path | Boundary |
|---|---|---|
| Custom signing and event write-back | Docusign eSignature + Connect | Recipient completion is not envelope completion |
| Existing Adobe document applications | Acrobat Sign REST | A downloadable PDF does not prove all signatures |
| Procurement contract lifecycle | SAP Ariba Contracts + signing provider | Signature, publication and effective date differ |
| Contract-to-business execution | Authorized orchestration + Dynamics/ERP | Sales orders, purchase POs and payments differ |

This is integration guidance, not a judgment of a specific contract's legal effect. No signing, ordering or payments executed. Commercial outcomes are `not_measured`.

## ② 🎯 Q&A

### Q1: Why does a customer's signature not automatically mean effective-and-ordered?

Docusign `recipient-completed` means a recipient completed their actions, usually but not always signing. `envelope-completed` covers all recipients. `delivered` means viewed through the signing site, not email delivered; `signed` is a temporary state before `completed`.[S1][S2]

The enterprise must additionally match approved document version, legal entity, business authority, effective date and conditions. These are enterprise policy decisions, not attributes guaranteed by a signing vendor. Changed terms/amounts cannot inherit an old approval without checking its scope.

SAP Ariba itself separates stakeholder/procurement approval, signature tasks, and publication after workspace tasks are completed or canceled. A future effective date yields `Pending`, rather than currently `Published`.[S4] Policy can permit advance drafts without declaring the contract effective or releasing an unauthorized commitment.

### Q2: Are an Adobe PDF and a CRM Order enough to settle accounts payable?

No. Adobe uploads a transient document, creates an agreement, then uses `agreementId` for status. `combinedDocument` can be downloaded before signing; without `versionId`, it returns the latest state. Successful download is not complete-signature acceptance.[S3]

Dynamics 365 Sales can create orders from accepted quotes or without one.[S5] This is a sales record, not the buying entity's procurement PO. Supply Chain Management separately tracks PO approval/confirmation, receipts, supplier invoices and payments. A PO created without an approval workflow may immediately be `Approved`; that word alone does not establish human approval.[S6]

A truthful receipt can say “signature complete; effective date pending; purchasing draft created/awaiting approval,” not a fabricated aggregate success.

### Q3: Does signing and paying on one page remove payment reconciliation?

Integrated payments are legitimate but not implicit in all signing. Docusign's **payments extension is early access**. Billing methods can charge, save a payment method without charging, or do both. Authorization does not move money; capture finalizes the charge; voided authorized envelopes trigger cancellation.[S7]

Choose one owner for integrated payment orchestration and read actual payment states under its contract. Do not have the agent independently “top up” with a second charge. Save-only flows intentionally have no immediate charge. Independent payment or net terms can also be valid; do not enforce universal cash-first.

Connect retries failed delivery, so one event must not create one new PO. Persist events durably, acknowledge promptly and orchestrate idempotently. Official polling restrictions rule out per-envelope second-by-second polling.[S8]

## ③ 🧭 Architecture

Choose a signing engine versus procurement control plane.

```mermaid
flowchart TD
    A["B2B contract agent"] --> B{"Primary responsibility"}
    B -->|Signing/events| C["Docusign + Connect"]
    B -->|Adobe applications| D["Acrobat Sign agreement"]
    B -->|Procurement lifecycle| E["Ariba Contracts + signing"]
    C --> F["Version/entity/authority/effective conditions"]
    D --> F
    E --> F
    F --> G{"Execution preauthorization valid?"}
    G -->|Yes| H["Idempotent ERP draft or authorized PO"]
    G -->|Unknown/no| I["Explicit pending and review"]
```

The model explains clauses and states; deterministic controls decide execution. The official Microsoft H5 icon represents the reference ERP target, Supply Chain Management, not a signing product.

```mermaid
flowchart LR
    U["Procurement/legal/authorized signer"] --> V["Fixed version and approval"]
    V --> S["Signing engine/original state"]
    S --> I["Durable inbox and audit storage"]
    I --> P["Entity/identity/conditions/execution policy"]
    P --> E["ERP PO adapter and deduplication"]
    E --> O["PO approval/confirmation/receipt/invoice"]
    S --> M["Optional contracted integrated payment"]
    O --> F["Accounts payable/payment system"]
    M --> R["Funds readback and reconciliation"]
    F --> R
```

Reading status is not initiating payment. Unknown outcomes do not justify another PO.

```mermaid
sequenceDiagram
    participant Human as Authorized owner
    participant Agent
    participant Sign as Signing service
    participant Gate as Execution control
    participant ERP
    Human->>Gate: Approve version/entity/execution scope
    Gate->>Sign: Authorized signing request
    Sign-->>Gate: Completed event, possibly repeated
    Gate->>Sign: Contract-compliant original status/version readback
    Gate->>Gate: Dedup, role/conditions/effective-date checks
    alt Pending conditions or changed version
        Gate-->>Agent: Explicit pending/reapproval
    else Valid execution authority
        Gate->>ERP: Unique business key and PO command
        ERP-->>Gate: Original PO and approval/confirmation
        Gate-->>Agent: Separate signing/contract/PO/funds facts
    end
```

## ④ 📊 Selection matrix

| Path | Best fit | Integration/ecosystem | Risk boundary | Fee/API cost boundary |
|---|---|---|---|---|
| Docusign eSignature/Connect | Custom signing and events | Envelopes/recipients/listener/archive | Recipient versus envelope; retries/corrections | Actual API/signing/identity/storage contract |
| Acrobat Sign REST | Adobe workflow estate | Transient→agreement/webhooks/downloads | Downloadable is not fully signed; track version | Transaction allowances/integration/operations |
| Ariba Contracts + e-sign | Procurement approval/publication | Workspace/tasks/Docusign or Adobe | Review/signature/publication/effective date | Ariba and signing contracts may both apply |
| Dynamics + authorized orchestration | CRM/ERP execution | Business adapters/roles/compensation | Sales Order versus buyer PO/invoice/payment | Products/connectors/runs/data operations |
| Docusign payments extension | Admitted integrated-payment projects | Early access/payment-provider actions | Save-only/authorize/capture/void differ | Eligibility/signing/payment-provider fees |

These are not interchangeable same-layer APIs. Ariba manages contract lifecycle; Docusign/Adobe provide signing; CRM/ERP own business records. Combine them as needed. Countries, identity checks, retention and legal review require project-specific confirmation.

## ⑤ 🧪 Cost illustration and seven cards

Synthetic case: all recipients finished, but the contract starts next month and the new amount exceeds purchasing approval. Report signing complete and execution pending, not effective-and-paid.

```text
Monthly TCO = signing/API contracts + identity checks + CLM/ERP/orchestration
            + archive/retention + review + exceptions/disputes/payment fees
Review hours = contracts/month × review fraction × minutes/case / 60
synthetic inputs: 1000 contracts × 5% × 10 minutes / 60 = 8.33 hours/month
This is arithmetic, not measured volume, savings, a quotation or model performance.
conversion_lift_pct / p95_latency_ms / payment_success_pct = null / not_measured
```

[H5](../reports/2026-12-21-commerce-selection/esign/workbench.html) switches recipient completion, future effectiveness and save-only payment. [Seven cards](../reports/2026-12-21-commerce-selection/esign/index.en.html) describe architecture readiness, not a benchmark; no invented probability/latency bars.

**Daily watch**: This shift verified integrated-payment action boundaries. The official search index marks the payments page updated December17,2026, while the body still labels it early access.[S7] This is not evidence of a December21 GA launch, production readiness or improved conversion.

## ⑥ 🛠️ Launch checklist

- [ ] Fix approved version/entity/amount/currency/attachments/scope.
- [ ] Separate personal identity, corporate signing, purchasing and payment authority.
- [ ] Map recipient/envelope/corrected/voided/declined states correctly.
- [ ] Never substitute PDF download for agreement status/version.
- [ ] Assign owners for publication, effective date and conditions.
- [ ] Preserve valid preauthorized automation without redundant clicks.
- [ ] Reapprove out-of-scope versions/amounts.
- [ ] Reconcile CRM sales orders, buyer POs, receipts, invoices and funds.
- [ ] Do not label no-workflow Approved as human approved.
- [ ] Persist/acknowledge callbacks correctly; duplicate/reordered events do not duplicate POs.
- [ ] Reconcile unknown PO outcomes before retrying or compensating.
- [ ] Give integrated payments one owner; track save/authorize/capture/void.
- [ ] Review evidence retention, access, location and deletion.
- [ ] Legal/procurement/finance approve policy; this is not legal advice.

**Official sources, accessed December22 BJT**

- [S1 Docusign events](https://developers.docusign.com/platform/webhooks/connect/event-triggers/)
- [S2 Envelope states](https://developers.docusign.com/docs/esign-rest-api/esign101/concepts/envelopes/status-codes/)
- [S3 Adobe API/download/version](https://developer.adobe.com/acrobat-sign/docs/overview/developer_guide/apiusage)
- [S4 SAP finalization/publication](https://learning.sap.com/courses/sap-ariba-contracts-overview/finalizing-contracts_b2f95cf3-2d1a-43b3-9266-6071399478bb)
- [S5 Dynamics Sales orders](https://learn.microsoft.com/dynamics365/sales/create-edit-order-sales)
- [S6 Dynamics purchase orders](https://learn.microsoft.com/dynamics365/supply-chain/procurement/purchase-order-overview)
- [S7 Payments extension/early access](https://developers.docusign.com/extension-apps/extension-apps-101/supported-extensions/payments/)
- [S8 Connect retries/polling](https://developers.docusign.com/platform/webhooks/connect/)

AI-assisted architecture research; no actual contracts, signer information or transactions.
