# Payables agents: one processed PDF is not one complete payable invoice

[中文](procurement-agent-invoice-packet-logical-document-identity-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no supplier file was uploaded, model trained, invoice posted or payment made. Extraction accuracy, latency and business KPIs: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: An AP agent receives a scan packet containing several invoices, a PO and supporting pages. It must identify logical documents and preserve original page provenance before proposing invoice records.

- **Azure Document Intelligence classifier v4.0** defaults to **no splitting**. None, per-page and auto grouping have different business effects; one successful classification is not proof every invoice was extracted.[1]
- **Amazon Textract ExpenseDocuments** binds summaries/line groups through `ExpenseIndex`. Async results can be paginated or partially successful; neither an expense index nor one response is an ERP invoice identity/completeness receipt.[3][4]
- **Google Document AI splitter** predicts document classes/page boundaries; the application/Toolbox performs physical separation. Prediction is not an already-split payable file.[5]

Choose a packet-aware pipeline, then match the actual supplier/legal entity/invoice identity in the original AP system. Do not create one payable per PDF, one per page or one per parser result without document/business validation.

**Version/update**: Azure sources, updated **October 19, 2026**, pin **v4.0 / 2024-11-30 GA**. Google's table lists stable `pretrained-splitter-v1.5-2025-07-14`; the **March 9, 2026 v1.6 RC variants do not support data residency**. AWS results expose `AnalyzeExpenseModelVersion`; no actual run/version was observed.[1][2][4][5] No January 1 new release or benchmark was verified.

## 2. Business and architect Q&A

### Q1: What can silently disappear or fragment in an Azure packet workflow?

The v4 classifier's `none` mode classifies the entire file as one document; `perPage` treats each page individually; `auto` identifies logical documents and associated ranges.[1] Per-page output can fragment a multi-page invoice, while none is not an automatic multi-invoice workflow.

The guide's composed-model comparison also says that, for the described multi-document input scenario, it invokes a component on the first instance and ignores remaining documents. That statement is about the documented composed-model workflow, not a claim that every prebuilt API has identical behavior.[1]

Document type matters too: `prebuilt-invoice` supports invoices, utility bills, sales orders and POs. Structured output from a PO does not turn it into a supplier invoice owed by the buyer.[2]

Check actual analyzed scope: Azure's free tier processes only the first two PDF/TIFF pages. Preserve original page count, requested/analyzed pages, logical groups and unmatched/other pages instead of treating a successful call as packet completion.[1][2]

### Q2: How should a Textract result become proposed AP records?

Retain the analysis job/source and each `ExpenseIndex` association of `SummaryFields` and `LineItemGroups`. Do not replace the supplier's actual invoice number or business deduplication key with a generated expense index.[3]

`ExpenseGroupProperties` distinguishes vendor remit-to, supplier, receiver ship-to/sold-to/bill-to roles. An address or name from one group must not be assigned to another just because it is nearby on the page. `LabelDetection` may legitimately be absent for implied fields even when a value/type was detected.[3]

Use the supported sync/async path for the input; the published fixed limits distinguish one-page synchronous PDF/TIFF from larger asynchronous processing.[7] A returned array of expenses does not imply every multi-page upload is valid for the synchronous operation.

For asynchronous analysis, inspect actual `JobStatus`, warnings and all `NextToken` results. `PARTIAL_SUCCESS` is a real state. `DocumentMetadata` repeats on paginated results, so do not sum it as new source pages each time. The documented job ID is available for seven days; retain required authorized evidence through the actual retention process.[4]

### Q3: What does Google's splitter produce—and who approves the split?

It predicts the pages/classes of logical documents, not separate output files. Google's guide recommends human review before physical splitting; alternative confidence-based routing requires calibration against historical errors and business tolerance—not a fabricated universal threshold.[5]

Choose actual processor version and data handling. Stable and RC labels, regional deployment and residency constraints are not interchangeable. The cited v1.6 RC variants' explicit lack of residency support is material for private supplier documents.[5]

Preserve packet → logical document → original page anchors → extracted fields → proposed AP invoice. An invoice's continuation page must stay with its header; a cover page, receipt or credit note must not become a positive payable merely because extraction found a total.

The intake agent may propose grouping/corrections. A separately scoped AP service validates supplier/entity/currency/invoice identity and handles actual creation/posting/approval. Document-processing credentials do not authorize ERP or bank actions. No real confidence, tax or payment calculation was tested here.

## 3. Decision and packet-processing architecture

```mermaid
flowchart TD
    A[AP Agent receives multi-document scan packet] --> B[Bind company source file and original pages]
    B --> C{Native packet path}
    C -->|Azure classifier| D[Explicit grouping mode and per-group extraction]
    C -->|Textract Expense| E[Expense associations job status and full pagination]
    C -->|Google splitter| F[Predicted boundaries reviewed then physical split]
    D --> G[Reconcile logical documents and original-page coverage]
    E --> G
    F --> G
    G --> H{Ambiguous missing or other document}
    H -->|Yes| I[Review no invented payable]
    H -->|No| J[Validate real supplier/entity/invoice identity]
    J --> K[Authorized AP record workflow and independent payment]
```

```mermaid
flowchart LR
    U[Supplier packet intake] --> A[AP research/intake agent]
    A --> C[Control plane<br/>Company Source access Model/version Grouping policy]
    C --> Z[Azure<br/>Classifier range groups then invoice extraction]
    C --> W[AWS<br/>ExpenseIndex summaries/lines and async results]
    C --> G[Google<br/>Boundary prediction review and extraction]
    Z --> P[Evidence data plane<br/>Logical document Original page Field provenance]
    W --> P
    G --> P
    P --> V[Supplier/entity/currency and duplicate checks]
    V --> R[Native AP invoice creation and approval]
    R --> B[Posting and separately authorized bank payment]
```

```mermaid
sequenceDiagram
    participant U as AP staff
    participant A as Intake agent
    participant D as Document service
    participant H as Reviewer
    participant E as Native AP system
    U->>A: Process approved supplier scan packet
    A->>D: Scoped classification/expense analysis
    D-->>A: Groups or predictions plus job/page evidence
    A->>D: Retrieve all results if paginated
    A->>H: Ambiguous boundaries and unmatched pages
    H-->>A: Approved logical-document grouping
    A->>D: Extract each approved document if required
    A->>E: Propose invoice with original page provenance
    E-->>A: Actual supplier/entity/dedup/approval outcome
    A-->>U: Packet coverage and AP records separately, no assumed payment
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Azure classifier + extraction | Mixed/repeated document types needing explicit ranges | none/perPage/auto; composed-model scope; free-tier page truncation | v4 GA, trained classes and actual resource/tier/region | Classification/extraction workload, training, review and AP exceptions |
| AWS Textract Expense | Invoice/receipt summaries and line associations | Local expense identity, async partial status/pagination and input limits | Actual operation/model version, storage/IAM/region | Processed workload, result retention, association and exception review |
| Google Document AI splitter + parser | Composite packets with class/boundary routing | Predicted versus physical split; calibrated review; RC residency limits | Exact deployed processor/version/region, approved data path | Splitting/extraction workload, training/review and physical split operation |
| Native AP adapter | Convert verified logical invoices to real business records | One packet/page/result isn't one payable; source data isn't supplier authority | Existing ERP/AP rules, separate posting/payment identities | Integration, deduplication, approval and reconciliation |

These are extraction/intake paths, not equivalent payment systems. No uniform `official_list_price`, measured accuracy, saved labor or invoice-processing SLA was verified. Workload counts are planning units, not an asserted common vendor meter.

## 5. Measurement plan and visual study

Use independently labeled packets containing multi-page invoices, repeated invoice layouts, POs, cover pages, receipts, credit notes and duplicates. Test grouping mode, analyzed-page truncation, partial jobs, pagination and field-to-document association.

| Measure | Value | Evidence class |
|---|---|---|
| Correct logical-document count, boundaries and source coverage | `null` | `not_measured` |
| Duplicate/missing payables, approved posting and P95 | `null` | `not_measured` |
| Universal complete-packet processing rate | Unverified | Not `official_list_price` |
| Packet/identity cases and budgets | Architectural | `synthetic` |

`C_packet = intake/classification + per-logical-document extraction + review/splitting + evidence retention + AP exceptions`. Vendor codelab confidence percentages are illustrative, not our model evaluation.

[Interactive H5](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/invoice-packet-logical-document-identity/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind company/source access and original packet pages.
- [ ] Pin actual model/processor/API version, tier and region.
- [ ] Choose document grouping explicitly; do not assume one per page/file.
- [ ] Verify actual analyzed-page scope and input limits.
- [ ] Preserve repeated logical documents rather than first-instance only.
- [ ] Keep expense/group indexes separate from invoice business identity.
- [ ] Retrieve full paginated results and inspect partial success/warnings.
- [ ] Preserve vendor/receiver and summary/line associations.
- [ ] Review boundaries before physical splitting under calibrated policy.
- [ ] Respect RC/residency and actual data-retention requirements.
- [ ] Validate document type and supplier/entity before AP creation.
- [ ] Keep extraction, posting approval and payment receipts separate.

### Official evidence

1. [Azure v4 classifier grouping and composed-model comparison](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/train/custom-classifier?view=doc-intel-4.0.0)
2. [Azure invoice model document types and free-tier page scope](https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/prebuilt/invoice?view=doc-intel-4.0.0)
3. [Textract expense/document/field associations](https://docs.aws.amazon.com/textract/latest/dg/expensedocuments.html)
4. [Textract async results, pagination, status and job retention](https://docs.aws.amazon.com/textract/latest/dg/API_GetExpenseAnalysis.html)
5. [Google splitter prediction/review and stable/RC versions](https://docs.cloud.google.com/document-ai/docs/custom-splitter)
6. [Google specialized classification versus invoice extraction codelab](https://codelabs.developers.google.com/codelabs/docai-specialized-processors-python)
7. [Textract fixed sync/async document constraints](https://docs.aws.amazon.com/textract/latest/dg/limits-document.html)

AI-assisted synthesis. No real supplier document or cloud model was processed; AP and data-governance owners must validate actual packet behavior and commercial authority.
