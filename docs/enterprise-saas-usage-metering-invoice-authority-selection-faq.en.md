# Enterprise SaaS usage billing: contracts, duplicate reports and invoice authority

**Language**: English | [中文](enterprise-saas-usage-metering-invoice-authority-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round21  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/usage-billing/index.en.html)  
**Evidence**: Official capabilities + synthetic contracts/usage; actual meters/invoices/cash/TCO `not_measured`.

## ① 📌 Conclusions

**Accepted usage is not correct invoicing or cash receipt.** Agents explain/forecast; deterministic usage/contracts determine billable amounts.

- Metronome is the current recommended new Stripe usage path, with commits/prepaid/real-time capabilities and interoperability gaps.[S1]
- Existing Billing Meters remain supported; asynchronous summaries and invoice cutoffs matter.[S2]
- Microsoft uses subscription/resource/dimension/hour with separate event/plan-history windows.[S3]
- AWS concurrent agreements use licenses; legacy/product and new/license double reporting can double bill.[S4][S5]

**Capability watch**: New Stripe guidance and AWS CustomerAWSAccountId/LicenseArn contracts require current checks. Normal24h/month-end6h/unsubscribe1h are different, not a universal6h rule.[S1][S4][S5]

## ② 🎯 Q&A

### Q1: Does a new billing platform guarantee correct charges?

No. Define customer/agreement/plan/period/units/allowances/aggregation/prices. Microsoft meters over-base usage; AWS subscription/contract entitlement rules differ.[S3][S5]

Real-time visibility is not a hard consumption cap. Basic credits reconcile at invoice time and can be exceeded; new recommendations do not erase Connect/Checkout/Adaptive compatibility gaps.[S1]

### Q2: First100, revised120: just send again?

Not necessarily. Microsoft same resource/dimension/hour duplicates; AWS license/customer/hour/dimension retains original quantity instead of adding/updating.[S3][S5] Do not sum to220 or claim a duplicate overwrote100.

Keep source usage, sealed periods, provider receipts and differences. Stable fact IDs retry; corrections follow supported mechanisms/contracts/finance. Never retimestamp late usage. Known zero is not unknown; AWS reported zero cannot be amended.[S5]

### Q3: What follows HTTP200/Accepted?

Inspect individual Microsoft results. AWS Results can be invalid and UnprocessedRecords require different treatment.[S3][S4]

Stripe35-day acceptance does not ensure finalized/next invoices update; threshold invoices have cutoffs. v2 synchronous validation is not aggregation/payment; this reference uses preview.[S2][S6]

Specific AWS Agentic Commerce listings use verified-payment metering and reject seller agentic_commerce_default records. This is not every SaaS using AI agents.[S5]

## ③ 🧭 Architecture

Choose by product/channel/contract.

```mermaid
flowchart TD
    A["SaaS usage billing"] --> B{"Channel"}
    B -->|New Stripe| C["Evaluate Metronome/compatibility"]
    B -->|Existing Meters| D["Retain/migrate as needed"]
    B -->|Microsoft| E["Subscription/plan/dimension/hour"]
    B -->|AWS SaaS| F["License/customer/hour/dimension"]
    C --> G["Deterministic contracts/usage/invoices/cash"]
    D --> G
    E --> G
    F --> G
```

Separate source usage, provider billing and money.

```mermaid
flowchart LR
    U["Real usage"] --> L["Deduplicated source ledger"]
    C["Authorized contract/allowance/price"] --> R["Deterministic aggregation/period close"]
    L --> R
    R --> O["Durable outbox/single provider route"]
    O --> P["Individual meter results"]
    P --> I["Actual summary/invoice reconciliation"]
    I --> F["Actual payments/cash"]
    I --> A["Agent explanation/difference proposal"]
```

Duplicates/late events are not successful correction.

```mermaid
sequenceDiagram
    participant Usage
    participant Ledger
    participant Provider
    participant Finance
    Usage->>Ledger: Original event/contract/period/quantity
    Ledger->>Ledger: Deduplicate/allowance/aggregate/close
    Ledger->>Provider: Stable bounded records
    Provider-->>Ledger: Accepted/duplicate/invalid/unprocessed
    Ledger->>Provider: Recorded quantity/actual invoice readback
    alt Difference/not invoiced
        Ledger->>Finance: Evidence/supported correction
    else Consistent
        Ledger-->>Usage: Reporting/billing status, not cash receipt
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Metronome/Stripe | New complex SaaS | Contracts/APIs/compatibility/migration | Visibility not cap; product gaps | Contract/payments/tax/operations |
| Existing Meters | Stable basic billing | Events/errors/invoice cutoff | Async; accepted not finalized bill update | Billing/payments/operations |
| Microsoft Marketplace | Enterprise SaaS procurement | Fulfillment/plan/hourly usage | Two24h windows; overages only | Marketplace/hosting/finance |
| AWS concurrent SaaS | Multiple agreements/customer | Resolve/license/entitlements/results | License scope; old/new exclusive | Offer/marketplace/operations |
| AWS Agentic Commerce type | Formal listing type | Separate payment/product contract | Verified-payment metering; no seller dimension | Product-specific, not general SaaS |
| Internal ledger | Multi-channel truth | Raw ledger/close/outbox/reconciliation | Not every provider record is mutable | App/storage/review/corrections |

All costs unmeasured; no invented global fee or unlike-meter throughput ranking.

## ⑤ 🧪 Synthetic billing

Final real overage120, first sealed100, late difference20—not220. A synthetic customer price$1/unit (`synthetic_contract`, not vendor list price) yields intended120 and difference20; actual invoice/cash unknown.

```text
For known overage-contract data: overage = max(0, real aggregate - allowance)
Unknown data is not zero; example120 is already overage, so do not subtract twice
Record = correct customer/license/plan/dimension/period + provider receipt
Read invoices/cash independently
TCO = platform/payment/tax + operations/governance/finance + recovery
```

[Cards](../reports/2026-12-20-commerce-selection/usage-billing/index.en.html) contain no actual billing/latency tests. AWS month-end06:00UTC is14:00BJT, not normal event deadline or this night's publication gate.[S4]

## ⑥ 🛠️ Checklist

- [ ] Real usage, not LLM-generated billable numbers.
- [ ] Authorized customer/license/plan/allowances.
- [ ] Units/aggregation/prices/period versions.
- [ ] Durable source/close/dedup/receipts.
- [ ] No simultaneous legacy/new metering.
- [ ] Separate Microsoft event/plan windows.
- [ ] AWS24h/month6h/unsubscribe1h by product.
- [ ] Individual invalid/unprocessed handling.
- [ ] No retimestamped late usage.
- [ ] Summary/final invoice/cash separate.
- [ ] Credit visibility not hard cap.
- [ ] Known zero/unknown/unmeasured distinct.

**Official sources, retrieved December21,2026 BJT**

- [S1 Comparison](https://docs.stripe.com/billing/subscriptions/usage-based/compare-metronome?locale=en-GB).
- [S2 Recording](https://docs.stripe.com/billing/subscriptions/usage-based/recording-usage-api?locale=en-GB).
- [S3 Microsoft](https://learn.microsoft.com/partner-center/marketplace-offers/marketplace-metering-service-apis).
- [S4 Batch](https://docs.aws.amazon.com/marketplace/latest/APIReference/API_marketplace-metering_BatchMeterUsage.md).
- [S5 AWS SaaS](https://docs.aws.amazon.com/marketplace/latest/userguide/metering-for-usage.html).
- [S6 v2 preview](https://docs.stripe.com/api/v2/meter-events?api-version=2026-12-16.preview).

**Medium evidence confidence**, no actual accounts/invoices. AI-assisted architecture; verify contracts and [Azure hosting costs](https://azure.microsoft.com/pricing/calculator/).
