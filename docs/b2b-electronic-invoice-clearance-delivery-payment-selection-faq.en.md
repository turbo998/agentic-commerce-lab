# B2B e-invoice agents: why can processing be Completed while the invoice is Rejected?

**Language**: English | [中文](b2b-electronic-invoice-clearance-delivery-payment-selection-faq.md)  
**Shift**: December21,2026 · Round12  
[H5](../reports/2026-12-21-commerce-selection/electronic-invoice/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/electronic-invoice/index.en.html)

## ① 📌 Conclusions

**Keep business invoice, pipeline, authority/network response, customer delivery, AP approval and funds separate.** Microsoft's official example explicitly permits Completed processing while an external service rejects the invoice.[S1]

| Business foundation | Preferred path | Boundary |
|---|---|---|
| Dynamics365 Finance/SCM | Electronic invoicing + applicable country/provider | Cloud; pipeline success is not legal invoice acceptance |
| SAP S/4HANA | DRC/applicable localization | Source document/eDocument/authority states differ |
| Multiple ERPs/independent API | Avalara ELR or applicable provider | Mandate/version/document/business/authority states/artifacts |
| Stripe Invoicing | Marketplace partner app or webhook to provider | Stripe alone does not generate/transmit compliant e-invoice files |

Integration guidance, not a judgment of an invoice or tax obligation. No actual tax documents, customer email or payments. Outcomes `not_measured`.

## ② 🎯 Q&A

### Q1: Why is Completed insufficient for tax-accepted-and-ready-to-settle?

Microsoft defines Completed as successful execution of the configured feature, not final invoice status, and gives Completed-but-Rejected as its example.[S1] Report the actual external rejection and owner instead of painting the business document green.

SAP's custom training process similarly separates Track ID Received from later Accepted/Rejected by Tax Authority.[S3] Those are example-specific, not universal SAP localization enums. HTTP success, tracking IDs, delivery, authority acceptance and buyer AP approval require separate mappings.

Avalara distinguishes document `status`, `businessStatus` and `authorityStatus`, with full definitions dependent on mandate. Status can include externally reported business states such as Fully Paid.[S4] Respect source semantics and reconcile funds against the actual ERP/payment system, not an inference from HTTP200 or Complete.

### Q2: Does Resubmit send corrected data automatically?

Not universally. Microsoft `Resubmit document` **reruns previously submitted data without sending new data**; Send related submission is different. Cancellation of externally approved documents has a separate default-disabled flight, not a universal invoice rollback.[S1]

Finance must approve the applicable correction/resubmission/credit-note/cancellation route. Bind business version, submission version, external ID and response to prevent duplicate legal documents or collections. Rejected compliance does not automatically refund funds; a credit note is not proof of money returned.

Avalara's guide requires response/event/artifact retention for Complete and Error. Inbound Complete uses UBL to create an **AP draft**, not approve payment; some mandates lack inbound documents.[S5] This is the boundary between compliance exchange and AP controls.

### Q3: Why does Stripe need another provider despite PDF/tax/invoice.paid?

Stripe provides invoice records/APIs/webhooks but does not independently generate/transmit legally compliant e-invoice files. Use Billit/another app or a custom integration.[S6] PDF email is not completed structured compliance exchange.

An integration can listen to invoice.created. Waiting for finalized leaves most fields immutable if a government rejects the submission. Finalized amount/customer corrections have distinct supported paths.[S6][S7] Design legal numbering/submission/finalization/delivery/collection order for the jurisdiction/provider—not universal government-preapproval-before-payment or unconditional auto-charging.

Approved self-managed lifecycles can use `auto_advance=false`, but this also disables most automatic reminders/collection and transfers responsibility to the integration.[S8] Failed webhook responses are not a reliable long-term compliance gate.

## ③ 🧭 Architecture

Choose the ERP localization/exchange path, not OCR accuracy.

```mermaid
flowchart TD
    A["B2B e-invoice"] --> B{"Source system/applicable mandate"}
    B -->|Dynamics cloud| C["Electronic invoicing/country/provider"]
    B -->|SAP| D["DRC/localization/integration"]
    B -->|Multiple ERPs| E["Applicable compliance API"]
    B -->|Stripe Billing| F["App/webhook to provider"]
    C --> G["Business/pipeline/authority/delivery acceptance"]
    D --> G
    E --> G
    F --> G
    G --> H["Separate AP/AR and original funds reconciliation"]
```

The model explains errors and proposes changes; authorized owners/rules submit or correct official documents.

```mermaid
flowchart LR
    ERP["ERP/Billing invoice version"] --> V["Entity/IDs/tax/format/recipient rules"]
    V --> A["Approved finalization/submission order"]
    A --> P["Compliance adapter"]
    P --> N["Authority/network/provider"]
    N --> R["Original responses/statuses/artifacts"]
    R --> S["Separate business-state mapping"]
    S --> C["Delivery/AP/AR"]
    C --> M["Independent approval/collection/payment reconciliation"]
```

Completed-but-Rejected must not trigger blind duplicate invoicing.

```mermaid
sequenceDiagram
    participant Finance
    participant Agent
    participant Adapter as Compliance control
    participant Service
    participant ERP
    Finance->>Adapter: Approve version/applicable process
    Adapter->>Service: Idempotent approved submission
    Service-->>Adapter: Processing done/tracking ID
    Adapter->>Service: Final document/authority states/artifacts
    alt External rejection
        Adapter-->>Agent: Processed but rejected with original reason
        Agent-->>Finance: Propose correction, not new invoice/refund
        Finance->>ERP: Authorized correction/credit/resubmission
    else Applicable delivery conditions met
        Adapter->>ERP: Actual responses/artifacts
        ERP-->>Agent: Delivery/AP/AR/funds separately
    end
```

## ④ 📊 Selection matrix

| Path | Fit/ecosystem | Integration effort | Risk/operations | Cost boundary |
|---|---|---|---|---|
| Dynamics Electronic invoicing | Finance/SCM cloud | Globalization/pipelines/country/provider | No on-prem; Completed not final; rerun versus new data | App terms/provider/documents/storage/operations |
| SAP DRC | S/4HANA/statutory reporting | Localization/eDocuments/exchange/extensions | One custom training scenario does not establish standard country coverage | Product/country/exchange/implementation |
| Avalara ELR | Multiple ERPs/compliance adapter | Mandate/version/status/artifacts/events | Distinct lifecycle fields; omitted analysis not zero errors | Country/document/channel/archive/service |
| Stripe + app | Existing Billing | Partner app/customer identifiers | App coverage/permissions/original responses; not Stripe-alone legal files | Billing/payments plus provider |
| Stripe custom webhooks | Existing provider/special needs | Events/data/transformation/async recovery | Finalized restrictions; self-managed lifecycle affects collections | Provider/orchestration/reconciliation/review |

Microsoft supports Finance/SCM customers but country-specific scope requires current documentation. Deployment geography does not imply every country mandate is supported.[S2] No unverified global price/compliance guarantee.

## ⑤ 🧪 TCO, planned evidence and seven cards

```text
Monthly TCO = ERP/service license + documents/channels + country integrations
            + archive/trace/recovery + review/exceptions + Billing/collection
Synthetic review budget:2000 documents×2%×6 minutes/60=4 hours
Not measured rejection, labor savings or vendor pricing
Unit fees unverified; actual conversion/p95/approval/funds outcomes not_measured
```

Plan: Completed-but-Rejected, unknown duplicate outcomes, corrected source rerunning old data, omitted analysis, inbound Complete with AP unapproved, post-finalization rejection, and country/format differences.

Avalara1.6 requires `$include` for availableMediaTypes; errorAnalysis also requires Error state and can be null when requested but not ready. **Absent/null is not no error.**[S4]

[H5](../reports/2026-12-21-commerce-selection/electronic-invoice/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/electronic-invoice/index.en.html) are readiness illustrations, not benchmark bars.

**Daily watch**: The France configuration page, updated December17, specifies cloud Finance, a contracted Approved Platform and an Edicom-based example.[S9] One country's connector is not global turnkey coverage, a same-day launch or tax compliance acceptance.

## ⑥ 🛠️ Launch checklist

- [ ] Tax owners determine entity/country/scenario/format/network/timing.
- [ ] Bind business versions/submission IDs/provider IDs/responses.
- [ ] Keep pipeline/document/authority/delivery/AP/AR/funds states separate.
- [ ] Completed/HTTP200/tracking IDs never overwrite rejected/unknown.
- [ ] Missing/not-ready optional analysis is not no error.
- [ ] Pin mandate/API versions; tolerate unknown optional fields, reject missing required data.
- [ ] Archive original events/response keys/artifacts/versions under policy.
- [ ] Inbound compliance does not bypass AP drafts/matching/payment approval.
- [ ] Authorize corrections/credits/resubmission/cancellation; no blind new invoices.
- [ ] Distinguish Microsoft rerunning old data from related submissions.
- [ ] Align Stripe finalization/submission/delivery/collection with local policy.
- [ ] Own collection/reminders when disabling auto_advance; no failed-webhook gates.
- [ ] Keep taxpayer/customer identifiers in approved systems, not raw model logs.
- [ ] Authorize sandbox/production authority submissions and funds trials separately.

**Official sources, accessed December22 BJT**

- [S1 Microsoft submission log](https://learn.microsoft.com/dynamics365/finance/localizations/global/e-invoicing-submission-log)
- [S2 Service scope](https://learn.microsoft.com/dynamics365/finance/localizations/global/gs-e-invoicing-service-overview)
- [S3 SAP custom training process](https://learning.sap.com/courses/applying-localization-as-a-self-service-for-sap-s-4hana-cloud-public-edition/creating-electronic-document-and-legal-report)
- [S4 Avalara1.6 status](https://developer.avalara.com/products/e-invoicing/api/v1.6/methods/Documents/GetDocumentStatus.md)
- [S5 Avalara responses/artifacts](https://developer.avalara.com/products/e-invoicing/integration-guides/elr/pse9014344707594.md)
- [S6 Stripe e-invoicing](https://docs.stripe.com/invoicing/e-invoicing.md?locale=en-US)
- [S7 Finalization/corrections](https://docs.stripe.com/invoicing/integration/workflow-transitions.md?locale=en-US)
- [S8 Automatic advancement](https://docs.stripe.com/invoicing/integration/automatic-advancement-collection.md?locale=en-US)
- [S9 France configuration](https://learn.microsoft.com/dynamics365/finance/localizations/france/emea-fra-einv-ereport)

The official H5 icon identifies the actual reference product, Dynamics365 Supply Chain Management, not Finance or tax approval. AI-assisted research; no actual invoices.
