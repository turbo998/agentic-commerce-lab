# Commerce tax reconciliation: a line-level rounding difference is not a new tax rate

[中文](commerce-tax-rounding-allocation-net-display-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/tax-rounding-allocation/index.en.html)

## ① Summary: preserve native rounded allocations instead of recalculating each line independently

**Stripe automatic tax groups amounts with the same applicable rate before rounding, then allocates the rounded tax back to lines.** A line can receive a smallest-currency-unit adjustment. Dividing displayed rounded tax by a rounded subtotal can therefore produce an apparent rate different from the applied rate. That alone is not evidence of an incorrect statutory rate or an overcharge. [S1]

**Synthetic case:** a retail business buys multiple discounted SaaS add-ons and reconciles the supplier invoice to its ERP. The agent explains a line-allocation variance; it does not change tax configuration, issue a credit, write off a balance or file a return. This topic is **rounding granularity and tax-display contracts**, not tax-engine vendor selection, exemption certification or FX refunds.

Official primary bodies accessed **2026-12-23 BJT**. S1–S3 describe different automatic/manual tax paths. S3 also contains an **Accounts v2 `2026-12-16.preview`** example; this does not make every invoice/tax capability a new preview or a December launch. Actual country, product, account and API-version support require verification.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Architecture readiness, not a measured model benchmark.

## ② Q1 / Q2 / Q3: choose the calculation basis before explaining a variance

### Q1: can an ERP's sum of individually rounded line taxes always reproduce automatic tax?

No. S1 says automatic tax retains precision, groups amounts sharing the applicable rate, rounds half up to the currency's smallest unit, then allocates the rounded total to lines. Recomputing each line independently can produce a different total. Preserve invoice, line, tax-rate/jurisdiction, currency-unit and native allocation identities; compare equivalent bases.

S2 separately allows configurable **line-item or invoice-level rounding for manual tax rates**. That setting is not available for automatic Stripe Tax. A migration from manual line rounding to automatic tax must not silently retain the old ERP algorithm or label a documented allocation as a vendor defect.

A small difference is a reason to classify the variance, not blanket permission to ignore it. Confirm rate, taxable base, discounts, inclusive/exclusive behavior, currency precision and the original rounded allocations. Unexplained differences remain exceptions requiring tax/finance review, not automatic tolerance write-offs.

### Q2: how do discount handling, tax-inclusive prices and PDF display create false mismatches?

S1 says Stripe Tax calculates after discounts; for the **Tax API**, the integrator must apply the discount before sending the request. Do not send a gross undiscounted base and then expect a separate billing discount to be inferred, or reduce an already net base again.

With inclusive prices, extract the included tax from the discounted gross; do not simply multiply gross by the exclusive rate. With exclusive prices, tax is additional. S2 documents combined inclusive/exclusive examples, but their tutorial amounts and rates are not jurisdiction advice or this case's prices.

S3's invoice PDF **net-price display** changes presentation, not the underlying price tax behavior. With inclusive tax, hosted invoice pages and emails still show tax-inclusive prices even if the PDF shows net prices. Customer-level display settings override account-level defaults. Do not treat different views as two payable totals or “correct” the product price to make the displays look alike.

Once a Price has explicit `inclusive`/`exclusive` tax behavior, S3 says it cannot be changed in place; create a new Price for a supported commercial change. A rendering setting is not a tax-behavior migration.

### Q3: which time, geography and currency facts must remain outside a rounding shortcut?

S3 says invoice automatic tax uses the published rate **at finalization**, not merely the date the draft was created. A year-end draft/January finalization mismatch is not necessarily rounding. Read the actual finalized invoice and tax breakdown before explaining or adjusting it.

S1/S3 say tax is calculated where an active registration is configured. A returned zero can reflect no configured registration, not a legal determination that the buyer is exempt or the seller has no obligation. Preserve the reason, supported location and tax-owner review; never invent an exemption to balance the ERP.

S3 describes automatic filing-currency tax display on generated PDFs when the filing currency differs and the converted tax is positive. It explicitly warns that taxable amounts/exchange rates might not be displayed as required locally, and that Stripe's exchange rate can differ from a tax authority's prescribed rate. A dual-currency PDF is not universal statutory compliance. Keep invoice, filing and settlement currency roles distinct; this research provides architecture guidance, not a tax opinion.

## ③ Three diagrams: variance triage, tax evidence and authorized resolution

Logical roles are shown with text, not invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Tax reconciliation difference"] --> B{"Same finalized invoice, currency and discounted base?"}
    B -->|No| C["Align actual document and calculation basis"]
    B -->|Yes| D{"Automatic tax or manual rates?"}
    D -->|Automatic| E["Grouped rate rounding then native line allocation"]
    D -->|Manual| F["Read configured line or invoice rounding"]
    E --> G{"Native totals, allocations and tax reasons reconcile?"}
    F --> G
    G -->|Yes| H["Explain documented allocation or display difference"]
    G -->|No or unknown| I["Tax/finance exception; no autonomous write-off"]
    C --> I
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial and tax control plane"]
        A["Agent variance explanation"] --> P["Tax owner, approved product and registration policy"]
        P --> Q["Discount, price behavior and finalization controls"]
    end
    subgraph DP["Tax and invoice data plane"]
        Q --> T["Supported tax calculation path"]
        T --> N["Native rounded tax and line allocations"]
        N --> I["Finalized invoice"]
        I --> D["PDF, hosted page and email presentation"]
        I --> R["ERP comparable-basis reconciliation"]
        N --> R
        I --> F["Filing-currency report evidence"]
        F --> R
        R --> E["Explained variance or authorized exception"]
    end
```

### Authorization and reconciliation sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant I as Invoice adapter
    participant E as ERP
    participant T as Tax and finance owner
    A->>I: Read finalized lines, discounts, behavior and native tax allocations
    A->>E: Read matching source invoice and rounding configuration
    A->>A: Align currency units, grouping and presentation basis
    alt Native tax reconciles; difference is display or allocation
        A-->>T: Explain source-linked difference without money movement
    else Unexplained base, rate, location or currency difference
        A-->>T: Exception with original evidence and unknowns
        T->>T: Review legal and accounting treatment
        opt Separate adjustment is approved
            T->>I: Authorized supported correction, not silent local rewriting
            I-->>E: Actual corrected document and reconciliation evidence
        end
    end
```

## ④ Comparison matrix: rounding, rendering and legal evidence are different layers

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Automatic Stripe Tax | Supported registration/location/product calculation | Discounted base, grouped rate rounding, native line allocations | Not configurable to manual line rounding; zero needs reason | Tax engine plus invoice adapter | Applicable tax product terms and integration |
| Manual tax rates, line rounding | Fixed-rate configuration with approved line basis | Read actual invoice rounding setting and rate objects | Do not assume automated rate selection or registration compliance | Billing-managed fixed rates | Rate maintenance and finance review |
| Manual tax rates, invoice rounding | Approved aggregate-per-rate calculation | Group correct bases and apply actual configured method | Must compare same rate/currency/basis | Billing and ERP mapping | Mapping and reconciliation |
| Invoice PDF net display | Show net unit values with inclusive prices | Rendering settings and customer/account precedence | Hosted page/email can remain gross; display is not price change | Document presentation | Template governance and support |
| Filing-currency tax evidence | Review converted tax and itemized reports | Keep invoice/filing currencies and conversion provenance | PDF may not satisfy local rate/base disclosure requirements | Tax-owner and reporting workflow | Advisory, reporting and exception handling |

## ⑤ Cost and benefit: explained pennies are not measured savings

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/tax-rounding-allocation/index.en.html) has `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. No reconciliation accuracy, tax savings or execution latency was measured.

For the scoped automatic-tax grouping described in S1:

- `Tax_total_for_rate = Round_currency_half_up(Sum(unrounded_tax_for_matching_rate))`.
- `Sum(native_line_tax_allocations_for_rate) = Native_rounded_tax_total_for_rate`; an independent sum of rounded line recalculations need not equal it.
- `Display_rate_ratio = Rounded_tax / Rounded_display_subtotal` is not a replacement for the applied tax-rate record.
- `C_total = Applicable_tax_and_billing_terms + ERP_mapping + Tax_policy_maintenance + Reconciliation + Exceptions + Local_compliance_review`.
- `B_net = Verified_avoided_work_and_errors - Incremental_cost - Verified_loss`; no fabricated ROI.

**Official prices:** no numeric tax/Billing/third-party fee list was verified. Official documentation's sample rates and invoice values are examples, not current prices, tax advice or synthetic usage estimates. Currency precision is a contract input, not automatically two decimals. Missing volume, fees and operating time stay unknown, not zero.

## ⑥ Launch checklist and official sources

- [ ] Record automatic tax versus actual manual tax-rate path.
- [ ] Read the manual rounding setting instead of assuming a default.
- [ ] Preserve currency minor units and native decimal precision.
- [ ] Align tax grouping before comparing totals.
- [ ] Preserve original native per-line tax allocations.
- [ ] Apply Tax API discounts before sending the request, without double discounting.
- [ ] Distinguish inclusive extraction from exclusive addition.
- [ ] Separate PDF display settings from Price tax behavior.
- [ ] Check customer-level rendering precedence and hosted/email differences.
- [ ] Re-read the finalized invoice when tax rates or locations change.
- [ ] Preserve zero-tax reasons and registration/location evidence.
- [ ] Do not infer legal exemption from an unconfigured registration.
- [ ] Separate invoice, filing and settlement currencies.
- [ ] Have tax owners review local filing-currency invoice requirements.
- [ ] Escalate unexplained variance; do not auto-write-off or create credits.
- [ ] Verify actual account, supported geography, version and pricing before deployment.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Calculate tax](https://docs.stripe.com/tax/calculating): discounted Tax API base, grouped rounding/allocations, tax reasons and breakdown.
- **S2** [Tax rates](https://docs.stripe.com/tax/tax-rates): manual rounding configuration, inclusive/exclusive treatment and manual-rate boundaries.
- **S3** [Invoice taxes](https://docs.stripe.com/invoicing/taxes): finalization-time rates, immutable explicit Price tax behavior, net display and filing-currency caveats.

AI-assisted original architecture synthesis. Tax and finance owners approve actual statutory treatment and adjustments; none were executed.
