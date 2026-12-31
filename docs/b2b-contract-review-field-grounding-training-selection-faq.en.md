# Procurement contract review: do grounded, confident fields imply complete evidence, trainability or approval?

[中文](b2b-contract-review-field-grounding-training-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Enterprise SaaS contract/SOW field-evidence architecture. `synthetic`, business `not_measured`; no actual contracts, training or case-specific legal advice.

## 📌 Executive selection

**Separate packet completeness, field provenance, derivation, trainability and approval.** Agents can extract clauses, classify issues and generate sourced summaries without establishing that all amendments are present or a contract is approved.

CU's reviewed `2025-11-01` GA and `2026-06-01-preview` APIs support configured source/confidence for extract/classify/generate, but **labeled training excludes generate**. Source-capable is not trainable.[S1][S2]

BDA separates document representation, generated summaries and blueprint matching. **One blueprint without fallback forces confidence1.0 without running the matcher**, not100% field accuracy or comparability with CU field scores.[S3][S4]

## 🎯 Q&A: reviewable evidence rather than a confident wrong conclusion

### Q1: Does one sourced termination clause establish the entire contract has no other obligations?

No. Maintain an owner-verified manifest of originals, conversions, versions/SOW/amendments and applicable relationships. Bind citations to exact artifacts/results; timestamps do not decide legal precedence.

CU extract is literal, classify categorical, generate interpretive; omitted methods can be automatic. Field-level source/confidence overrides global configuration and extract requires corresponding source settings.[S2]

Missing fields/sources require checking configuration, OCR, incomplete packets and guardrail warnings; generation can be suppressed while extracted content remains. **Null is not zero liability or absent clauses.** Generated citations are review entry points, not legal sign-off.

### Q2: Does improving with contract samples eliminate storage/runtime access and guarantee savings?

Do not mix GA/preview. Both support document labeled training except generate, and labeling does not repair OCR recognition errors.[S1]

Preview distills sample patterns without embedding labeled documents in the analyzer or accessing them at analysis time, but **design samples remain in project storage**. It is public preview without SLA, not recommended for production.[S1]

Reduced runtime tokens are not a complete price comparison. Preview custom analyzers with labels/default workflow resolve to advanced contextualization; inspect resolved workflow and actual bills.[S2]

### Q3: Can BDA JSON, confidence1.0 and page fields feed a universal contract viewer?

Not blindly. Standard output distinguishes representation and summary. DOCX converts to PDF without original DOCX page mapping; sync does not support DOCX or async JSON+ extra crops/CSV/rectified assets. Preserve originals/conversion versions/element references and permissions, not guessed Word pages.[S3]

Read MATCH/NO_MATCH/FALLBACK and configuration. S4's table says fallback confidence0 while its FALLBACK example shows1.0; [evidence](../reports/2026-12-31-commerce-peer/contract-field-evidence/capability-evidence.json) retains the discrepancy rather than fabricating one number or per-field confidence.

This study does not import another AWS product's per-field explainability contract into BDA. Same JSON property names do not establish the same semantics.

## 🧭 Packets, fields, review and formal execution

[CU evidence/training preflight](../reports/2026-12-31-commerce-peer/study.html#contract-field-evidence) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/contract-field-evidence/architecture.svg)

```mermaid
flowchart TD
    A["Supplier contract/SOW triage"] --> P["Verified originals, amendments, versions and scope"]
    P --> C{"Processing requirement?"}
    C -->|Fields/source/method| U["CU: configured extract/classify/generate and grounding"]
    C -->|Representation/blueprints| B["BDA: format, sync/async, statuses and evidence levels"]
    C -->|Template improvement| T["Verify API/method training; generate excluded"]
    U --> E["Source location, method, config and result version"]
    B --> E
    T --> E
    E -->|Missing packet/evidence| H["Local observations and review, no global conclusion"]
    E -->|Reviewable complete packet| R["Triage proposal → legal/procurement approval → formal flow"]
```

```mermaid
flowchart LR
    D["Originals/amendments + controlled versions"] --> M["Governing-packet manifest"]
    M --> X["Content/OCR/layout/conversion"]
    X --> F["Value + method + source/score"]
    F --> A["Agent: differences, questions and interpretations"]
    M --> A
    A --> H["Evidence-based legal/procurement review"]
    H --> S["Authorized contract/ERP workflow"]
    F --> L["Configuration/result/training/storage audit"]
```

```mermaid
sequenceDiagram
    participant U as Procurement/legal owner
    participant A as Triage agent/adapter
    participant D as Document service
    U->>A: Authorized packet and review scope
    A->>A: Verify versions/formats/missing documents and API
    A->>D: Governed processing without payment/signature tools
    D-->>A: Fields/sources/configuration/warnings/status
    A->>A: Separate literal, categorical, generated and matching scores
    A-->>U: Source-linked observations and evidence gaps
    U->>A: Review/request missing documents, not confidence-as-approval
    A-->>U: Record proven decisions; formal execution separately
```

## 📊 Processing/review architecture matrix

| Path | Fit/access | Evidence/training | Cost/governance |
|---|---|---|---|
| CU GA document analyzer | Schema, source and explicit methods | Three methods support source/score; generate excluded from labeled training | Configuration overrides, OCR/guardrails and GA pricing [S1][S2] |
| CU preview training/agentic | Specifically reviewed preview requirements | No runtime sample access is not zero sample storage; not production recommendation | Advanced workflow/rates can offset token changes [S1][S2] |
| BDA documents/blueprints | AWS document/object-storage workflow | DOCX conversion, sync limits, summary versus matching status/score | Async artifacts, conversion versions and access; no invented field confidence [S3][S4] |
| Existing CLM/legal workflow | Governed versions/playbooks/approval | Owners verify packet/precedence and decisions; proposal is not signature | CLM/models/processing/integration/review, not automated legal warranty |

Document APIs provide structure/locations, agents organize proposals and legal/procurement systems govern formal judgments/actions.

## 🧪 Evidence quality, review and TCO

Measure field values, citation binding, missing documents, false whole-contract conclusions, review and business outcomes. Compare the same fields/complete packets, not forced blueprint1.0 as legal accuracy.

`C = controlled intake/conversion + OCR/layout + contextualization/models + field/source metadata + storage/audit + review/missing evidence + CLM/procurement integration`. Vendor-described runtime token reduction is not measured merchant savings.

| Data | Status/provenance |
|---|---|
| Actual field/citation/legal quality, P95, review and TCO | not_measured / JSON null |
| Reviewed GA/preview/BDA behavior | Official contracts, not actual analysis/training |
| BDA fallback table/example discrepancy | Preserved; actual payload validation required |
| Numeric official_list_price / best-platform ranking | Unverified / not provided |

[Seven cards](../reports/2026-12-31-commerce-peer/contract-field-evidence/index.en.html) and preflight use synthetic methods/evidence/packet states, no actual documents, invented coordinates/scores or legal approval.

**Capability watch**: current methods, training, runtime samples/workflow and BDA fallback semantics; API/page dates do not prove a same-day release. Account enablement/popularity unverified.

## 🛠️ Production checklist

- [ ] Authoritatively verify original/conversion/version/packet relationships.
- [ ] Distinguish extract/classify/generate rather than hide automatic method choices.
- [ ] Verify global/field source settings and actual citations, no fabricated locations.
- [ ] Review OCR/warnings/partial suppression; null is not absent obligations.
- [ ] Grounding does not establish a complete governing packet.
- [ ] Do not label-train generate or expect labels to fix OCR.
- [ ] Review preview/no-SLA and separate design-storage/runtime governance.
- [ ] Read resolved workflow/rate; measure actual savings separately.
- [ ] Match BDA format/sync/async/artifacts without guessed original Word pages.
- [ ] Keep blueprint configuration/status/score distinct from field correctness.
- [ ] Preserve documentation discrepancies rather than normalize success.
- [ ] Legal/procurement approval and financial execution remain independent.

### Official sources

- [S1 · CU evidence, training, preview samples and limitations](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/document/analyzer-improvement)
- [S2 · Field methods/overrides and resolved workflow/rates](https://learn.microsoft.com/en-us/azure/ai-services/content-understanding/concepts/analyzer-reference)
- [S3 · BDA document/DOCX/sync/async output](https://docs.aws.amazon.com/bedrock/latest/userguide/bda-output-documents.html)
- [S4 · BDA fallback matching/confidence](https://docs.aws.amazon.com/bedrock/latest/userguide/bda-fallback-blueprint.html)

> ⚠️ **Verified 2027-01-01.** High confidence in quoted CU contracts from official texts; actual quality/licenses/bills untested, AWS discrepancy not adjudicated. Recheck [Azure Pricing Calculator](https://azure.microsoft.com/pricing/calculator/) and native terms. Original AI-assisted study, not legal advice or contract operations.
