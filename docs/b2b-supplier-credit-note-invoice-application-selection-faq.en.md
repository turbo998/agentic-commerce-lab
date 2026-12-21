# Supplier credit notes: document type, invoice application, posting and cash are different

**Language**: English | [中文](b2b-supplier-credit-note-invoice-application-selection-faq.md)  
**Shift**: December 21, 2026 · Round 26  
[H5](../reports/2026-12-21-commerce-selection/payables-credit-notes/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/payables-credit-notes/index.en.html)

## ① 📌 Conclusions

**This is buyer-side supplier credit processing, not customer refunds.** Separate recognition, original AP invoice application, posting and actual cash returned by the supplier. Negative amounts are not document types; finalized is not posted; reduced payables are not bank receipts.

| Path | Fit | Boundary |
|---|---|---|
| BC Payables Agent | PDF supplier credits/existing BC | Skip PO matching; review application/warnings; finalize unposted memo |
| Oracle Payables26D | Existing AP/matching audit | Distribution and entered/ledger currencies; report not refund instruction |
| Odoo19 | Existing vendor bills/reversals | Different reverse actions have different accounting effects |

No actual supplier data, ledger/application/posting/refund actions. Accuracy/savings/p95/fees unmeasured.

## ② 🎯 Q&A

### Q1: Does a negative PDF amount authorize crediting the oldest equal-value invoice?

No. BC explicitly says negative amounts alone do not identify credit notes; positive cancellation/credit documents may also qualify. Extracted type sets read-only Document Type and needs comparison against the PDF.[S1][S2]

Credit notes skip PO matching. BC suggests a single identifiable eligible open invoice; reviewers inspect the vendor invoice reference, selected posted invoice and application warnings.[S1][S2] AI classification confidence is not application eligibility.

Bind company/vendor, original credit/invoice identities, currency/lines/amount and remaining eligibility. Ambiguity needs correction or explicit unapplied handling, not invented matches. Validate each ERP's own rules.

### Q2: Does agent review or Finalize mean approved, posted and applied?

No. BC review is separate from approval workflow. The agent finalizes reviewed drafts into **unposted purchase credit memos**, does not post or provide vendor/invoice approval. No selected invoice means unapplied after posting even with Apply to Oldest. Lost eligibility at finalization needs help.[S1][S2]

Use authorized reference/selection corrections or clearing, not agent-written application fields or arbitrary substitute invoices.

Odoo19 documents Reverse as a draft credit note, versus Reverse and Create invoice automatically validating/reconciling the credit and opening a new draft invoice. Vendor credits can start from original bills or refund records.[S3] Not every reversal is draft-only, and accounting reversal is not bank cash.

### Q3: Why does an Oracle matching report not prove supplier cash arrived?

The Oracle26D report lists supplier credit/debit memos and matched invoices at distribution level, with entered and ledger-currency amounts. It is an audit/analytics report, not bank evidence.[S4]

Applying against AP, retaining policy-approved credit and collecting supplier cash are distinct. Verify actual incoming funds/reconciliation; do not initiate an outgoing customer refund from a supplier credit document or report row.

BC's current overview explicitly validates/supports English. This bilingual FAQ does not promise Chinese product support or unrestricted cross-region handling; check actual geography/language/attachment/volume/data policy.[S1][S2]

## ③ 🧭 Architecture

Identify the document and business target before native accounting control.

```mermaid
flowchart TD
    A["Supplier credit note"] --> T{"Original type/vendor known?"}
    T -->|No| R["Review, not amount sign"]
    T -->|Yes| B{"Accounting ecosystem"}
    B --> C["BC draft/invoice/application warnings"]
    B --> O["Oracle native AP/matching audit"]
    B --> D["Odoo bill/reversal path"]
    C --> V["Native eligibility/approval/posting"]
    O --> V
    D --> V
    V --> F["AP reduction/unapplied credit/cash separately"]
```

Models, ledgers and banks do not share one refund state.

```mermaid
flowchart LR
    PDF["Original PDF/protected reference"] --> Extract["Type/field extraction/review"]
    Vendor["Vendor/company/currency"] --> Match["Original invoice eligibility/balance"]
    Extract --> Draft["Purchase credit draft"]
    Draft --> Match
    Match --> Review["Selection/warnings/approval"]
    Review --> Ledger["Authorized posting/application"]
    Ledger --> AP["Actual AP/credit/application state"]
    Ledger --> Report["Distribution/currency audit"]
    Cash["Actual supplier cash/bank receipt"] --> Reconcile["Separate funds reconciliation"]
    AP --> Reconcile
```

Missing and ineligible targets require explicit recovery, not oldest-invoice guessing.

```mermaid
sequenceDiagram
    participant Agent
    participant BC
    participant Reviewer
    participant Ledger
    Agent->>BC: Recognized credit and original reference
    BC-->>Reviewer: Draft/eligible invoice/warnings
    Reviewer->>BC: Review selection and original PDF
    alt No invoice or lost eligibility
        BC-->>Reviewer: Unapplied/help, correct or clear
    else Eligible selection and reviewed
        Agent->>BC: Finalize reviewed draft
        BC-->>Reviewer: Unposted purchase credit memo
        Reviewer->>Ledger: Authorized posting/application review
        Ledger-->>Reviewer: Ledger result, not bank cash
    end
```

## ④ 📊 Selection matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| BC Payables Agent | PDF/vendor/draft | Mailbox/master data/reviewer/language/roles | No credit PO match; finalize unposted; review not approval | Agent/product/usage/extraction/review/reconciliation |
| Native BC e-documents | Native accounting without generative agent | Original document/application checks | Same documented application checks with/without agent | Native process/manual/integration |
| Oracle26D AP | Existing matching/audit | Original invoice/distributions/currencies/report access | Audit coverage here, not invented auto-match/refund API | AP/license/reporting/recovery |
| Odoo19 | Vendor bill/accounting reversals | Original/journal/date/roles/action semantics | Reverse versus Reverse-and-Create; ledger not cash | Hosting/accounting/integration/reconciliation |

These are intake, accounting and audit paths, not claimed equivalent AI or bank capabilities. All costs unmeasured.

## ⑤ 🧪 Application plan, TCO and seven cards

```text
Plan:positive credit/negative non-credit/multiple or no eligible invoices
     /eligibility changes/Apply to Oldest/equal values in different currencies
     /duplicate mail/posted but unapplied/AP reduction without supplier cash
Bind=company+vendor+original credit+invoice/application+currency
TCO=intake/extraction/agent-or-native+master data/application/review
   +posting/audit/funds reconciliation
Accuracy/application success/net cash/savings/p95/fees:not_measured
```

Deduplicate original credit identities; reconcile unknown posting outcomes before creating another memo. Draft counts, accounting reversals and actual cash recovered remain separate.

[H5](../reports/2026-12-21-commerce-selection/payables-credit-notes/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/payables-credit-notes/index.en.html) are synthetic readiness, not ledger/bank trials.

**Current watch**: BC overview metadata updated December4; current credit-type/application/unposted contracts were read. Documentation updates are not first-release dates. Oracle26D/Odoo19 were read; no same-day GA/performance claim.

## ⑥ 🛠️ Launch checklist

- [ ] Separate buyer supplier credits from outgoing customer refunds.
- [ ] Verify original type, not amount sign alone.
- [ ] Bind company/vendor/currency/original credit/invoice.
- [ ] Use native eligible-invoice checks/warnings.
- [ ] Authorized reviewers correct references, not agent-guessed application fields.
- [ ] No selected invoice does not imply Apply to Oldest.
- [ ] Recheck eligibility changes before finalization.
- [ ] Separate review/approval/unposted/posted/application.
- [ ] Credit notes do not blindly reuse PO matching.
- [ ] Confirm actual Odoo reverse-action effects.
- [ ] Do not add entered and ledger currencies together.
- [ ] Separate unapplied credit/AP reduction/cash recovery.
- [ ] Reconcile duplicates/unknown posts before another document.
- [ ] Verify region/language/limits/data movement.
- [ ] Approve real mailbox/ledger/application/bank trials separately.

**Official sources, accessed December22 BJT**

- [S1 BC overview](https://learn.microsoft.com/en-us/dynamics365/business-central/payables-agent)
- [S2 BC FAQ](https://learn.microsoft.com/en-us/dynamics365/business-central/faqs-payables-agent)
- [S3 Odoo19 reversals/refunds](https://www.odoo.com/documentation/19.0/applications/finance/accounting/customer_invoices/credit_notes.html)
- [S4 Oracle26D matching report](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/payables-credit-memo-matching-report.html)

AI-assisted research, not actual accounting/legal/payment acceptance; no real supplier/funds actions or invented service icons.
