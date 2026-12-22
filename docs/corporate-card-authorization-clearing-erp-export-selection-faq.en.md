# Corporate expense cards: authorization control, clearing and ERP export are separate responsibilities

[中文](corporate-card-authorization-clearing-erp-export-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/card-clearing-erp/index.en.html)

## ① Summary: an approved authorization is neither final expense nor posted accounting

**Separate purchase authority, network financial events and accounting export.** Stripe Issuing documents holds, captures, partial/multiple captures and later adjustments; authorization-time controls do not operate again at capture. Ramp's ERP integration separately fetches ready transactions, posts them to the ERP and acknowledges successful exports. “Approved,” “cleared,” “ready to sync” and “synced” must not collapse into one expense-complete flag. [S1–S7]

**Synthetic case:** employees pay for mainstream business travel and SaaS purchases. An assistant helps explain policy and classify expenses while deterministic services enforce pre-approved card policy and finance reconciles actual financial events to ERP entries.

This study concerns **authorization-to-clearing-to-accounting lifecycle**, not receipt OCR, expense-fraud benchmarking or an agent issuing cards autonomously. Stripe Issuing and Ramp are alternative product boundaries; no native Stripe-to-Ramp connector or common underlying issuing stack is established. No card, account, purchase, transaction or ERP record was operated.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain explicit `null`. Official bodies accessed **2026-12-23 BJT**. Program/country/underwriting and customer permissions require verification. Stripe merchant-ID controls are documented private preview; Autopilot options public preview. Ramp native integration plan tiers and API-managed connections differ. No new GA date or universal availability is inferred.

## ② Q1 / Q2 / Q3: place the agent outside the hard financial decision path

### Q1: what authority exists at card authorization time?

An approved purchase request is company authority for a defined business scope; it is not itself a network authorization or settlement record. Resolve the employee, entity, card program, merchant/category, currency and policy version before purchase. The model may propose an exception, but must not silently amend the approved controls or budget.

Stripe's synchronous authorization webhook has a documented **two-second response window**, after which timeout/Autopilot settings govern. Some authorization decisions happen without sending the real-time request. Accordingly, a slow model, web search or interactive approval must not be a required synchronous dependency. Precompute approved policy; use a deterministic handler with explicitly reviewed fallback and separately record the actual decision reason. This timeout is a provider processing contract, not measured model latency or an availability SLA. [S1][S3]

`approved=true` does not prove the integration answered correctly: Stripe advises inspecting `request_history.reason` for webhook errors/timeouts/fallback. Spending aggregation is documented best-effort with possible delay, and later tips/fees can exceed a limit. Do not promise an atomic hard global corporate budget from a card-limit field. Maintain explicit encumbrance and exception accounting without claiming it can prevent every network financial event. [S3][S4]

### Q2: why can the final transaction differ from the approved hold?

In Stripe Issuing, approval reserves funds; capture creates transaction records and releases/reconciles the hold. Partial capture, multiple captures and permitted category-specific overcapture mean authorization and transaction amounts are not one-to-one. The guide also documents financial captures without a matching approved authorization. Treat these as reconciliation/exception obligations—not as instructions for the agent to reproduce such events. Turning a card inactive is not a guaranteed reversal of previously approved captures. [S1][S2]

Authorization currency amounts can be estimates until capture; keep merchant currency, card currency, actual transaction amount and balance impact separately. A released/expired hold is not a merchant refund. The authorization guide distinguishes `expired` starting with API version **2025-03-31.basil**, versus older `reversed` terminology; late captures can coexist with expired authorization state. Pin version and inspect actual transactions, not only authorization status. [S1]

Refunds/credits are their own transactions and may not link reliably to the original authorization; the guide warns they may be unlinked or inaccurately linked. Refund reversals can be negative-amount transactions with type `refund`. Match using additional legitimate evidence and route ambiguity to finance. Never force a match solely because the type or merchant name looks familiar. [S2]

### Q3: when is an expense truly in the ERP?

For **Ramp API-based accounting connections**, the official plain-text ERP guide says transactions become exportable after users mark them ready. Fetch `sync_status=SYNC_READY`, post to the ERP, then report successful/failed exports using the correct `sync_type`, stable `idempotency_key` and ERP `reference_id`. API sync marking is blocked by default for direct accounting connections; choose the connection model before designing write-back. `SYNC_READY` is not proof of ERP posting. [S5]

Use business uniqueness in the ERP as well as acknowledgment idempotency. If ERP posting succeeds but the acknowledgment response is lost, reconcile the external entry before retrying; do not create another expense. Validate entity, chart of accounts, tax/coding, receipt requirements, amount signs, currency and accounting period. Ramp notes that direct-sync accounting dates may move to the first open period for eligible unposted card transactions, while CSV exports must not be assumed to do the same. Already-posted entries keep their dates; manual close-date controls are labelled Beta. [S6]

Ramp's bill-match article requires an existing-card transaction to be cleared, not already synced as a card transaction, and equal to the selected bills in original currency. A previously exported card transaction cannot be reversed from Ramp for that match; corrections belong in accounting software. Do not change a correct bill merely to force matching or post the same purchase as both card expense and bill expense. [S7]

## ③ Three diagrams: lifecycle decision, architecture and authorization/order sequence

Diagrams use text-labelled roles, not invented service icons.

### Financial-event decision tree

```mermaid
flowchart TD
    A["Synthetic employee expense event"] --> B{"Which lifecycle evidence?"}
    B -->|Purchase request| C["Approve company scope; prepare deterministic policy"]
    B -->|Authorization request| D["Use existing policy and reviewed fallback"]
    B -->|Capture or credit| E["Record actual amount, sign, currency and references"]
    B -->|ERP export candidate| F["Validate coding, entity and posting period"]
    E --> G{"Matches authorized scope and financial evidence?"}
    G -->|No or unclear| H["Finance exception; retain actual financial event"]
    G -->|Yes| I["Prepare accounting record without duplicate hold expense"]
    F --> J["Post ERP once; reconcile lost responses"]
    I --> J
    J --> K["Acknowledge export only after verified ERP result"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Control plane"]
        U["Employee and finance owner"] --> A["Agent policy explanation and coding proposal"]
        A --> P["Approved scope and policy registry"]
    end
    subgraph DP["Alternative product boundaries"]
        P --> S["Issuer authorization service if using Stripe Issuing"]
        S --> T["Issuer holds and actual transactions"]
        R["Ramp native spend and accounting records if using Ramp"] --> E["Ramp API-managed or direct export route"]
        T --> L["Program-specific financial reconciliation"]
        E --> L
        L --> V["Entity, coding, currency and period validator"]
        V --> O["ERP unique posting outbox"]
        O --> G["ERP entries and external references"]
        G --> L
        L --> X["Exceptions, credits and statement reconciliation"]
    end
```

### Authorization, clearing and accounting sequence

```mermaid
sequenceDiagram
    participant U as Employee
    participant A as Agent
    participant P as Company policy service
    participant I as Selected card program
    participant L as Financial ledger
    participant E as ERP adapter
    U->>A: Explain and request permitted business purchase
    A->>P: Scope and policy proposal
    P-->>U: Approved scope or human exception decision
    U->>I: Use approved card through normal merchant flow
    I->>P: Authorization request where supported
    P-->>I: Deterministic decision or reviewed fallback
    I-->>L: Hold and actual later capture or adjustment events
    L->>L: Reconcile actual transaction, currency and exceptions
    opt Expense is approved and ready for export
        L->>E: Unique accounting record and evidence
        E-->>L: Verified ERP reference or actual error
        L->>L: Mark exported only after ERP evidence
    end
    L-->>U: Separate authorized, financial and accounting status
```

## ④ Comparison matrix: select a control surface, not a universal expense agent

| Route | Fit | Integration | Risk / prerequisites | Ecosystem boundary | Cost basis |
|---|---|---|---|---|---|
| Stripe Issuing authorization controls | Approved issuing program needs policy decisions before spend | Card/cardholder controls, deterministic webhook, explicit fallback and reason monitoring | Country/program approval; preview qualifiers; aggregation not atomic; capture not rechecked | Issuer authorization controls, not ERP posting or merchant-side refund authority | Issuing/program terms, balance funding, decision service, reconciliation and exceptions |
| Stripe Issuing financial-event processing | Program must account for actual captures, credits and adjustments | Auth/transaction/balance references, signs, currencies and one-to-many events | Late/unlinked/multiple financial events; inactive card does not undo approved captures | Actual card-program financial records, not company policy approval | Financial operations, FX/fees under contract, funding and disputes |
| Ramp native accounting integration | Finance wants supported vendor-managed ERP connection | Provider-specific fields, receipts, sync settings and plan | F&O/Workday/Oracle Fusion labelled Enterprise; NetSuite/Intacct/Business Central Plus on accessed page; verify contract | Vendor-managed connection; do not assume custom API marking is allowed | Actual plan/provider terms, setup, review and correction work |
| Ramp API-managed ERP connection | Organization needs custom ERP data exchange | Required scopes, readiness, ERP post, sync acknowledgment and references | Distinct from direct integrations; migrations, entity/coding and lost-response handling | Custom export lifecycle, not payment delivery or a new issuing control | API integration, ERP licensing, reconciliation, operations and exceptions |
| Finance exception workflow | Unlinked credit, unexpected capture or prior duplicate posting | Preserve actual event; approved correction/dispute in correct system | No fabricated zero, forced match or silent ledger deletion | Human-accountable resolution, not prevention guarantee | Review, corrections, applicable dispute costs and verified losses |

## ⑤ Cost and benefit: do not count a hold and its capture as two expenses

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/card-clearing-erp/index.en.html) is synthetic; `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. Planned late-capture and export-replay scenarios were not executed.

- `C_total = Program_or_platform_terms + Integration + Policy_operations + Funding_cost + Actual_applicable_FX_fees + ERP_export + Reconciliation + Exceptions`.
- `Exposure_view = Actual_posted_card_obligations + Remaining_open_encumbrances + Known_unposted_adjustments`, with provider-specific deduplication; not a guarantee of maximum future network exposure.
- `Net_card_financial_effect = Σ(Actual_signed_capture_credit_and_reversal_effects)` using the provider's sign convention and currency. Authorization holds are not an additional posted expense.
- `ERP_unreconciled = Financial_events_requiring_posting - Verified_corresponding_ERP_entries`, reconciled by identities and amounts, not simply record counts.
- `B_net = Verified_avoided_work + Verified_avoided_duplicate_cost - Incremental_cost - Verified_loss`; no benefits or model performance were measured.

**Official price lists:** no numeric Issuing, Ramp, card, FX, interchange/rebate or ERP tariff was verified/quoted. Obtain country/program/plan/entity-specific commercial terms. Official prices, synthetic usage and real statements are separate; unknown fees and losses are not zero.

## ⑥ Launch checklist and official sources

- [ ] Verify program, issuing country, underwriting, entity and actual product access.
- [ ] Keep company purchase approval distinct from network authorization.
- [ ] Precompute approved policy; keep model/search latency outside the hard synchronous path.
- [ ] Explicitly review timeout/fallback settings and actual authorization reasons.
- [ ] Label merchant-ID private preview and Autopilot public preview correctly.
- [ ] Do not promise atomic global budgets from best-effort spending aggregation.
- [ ] Reconcile hold, partial/multiple capture, late event and actual signed credit separately.
- [ ] Pin authorization API version and expired/reversed interpretation.
- [ ] Route unlinked or ambiguous refunds/reversals to finance instead of forcing a match.
- [ ] Choose Ramp direct versus API-managed connection and correct plan/scopes.
- [ ] Post ERP once before acknowledging successful export; preserve external reference.
- [ ] Reconcile lost ERP/acknowledgment responses without duplicating expense.
- [ ] Verify entity, period, tax/coding and receipt evidence before posting.
- [ ] Avoid duplicate card/bill expense and respect prior synced-transaction match restrictions.
- [ ] Plan unknown captures, fallback decisions, unlinked credits and replay cases without reporting unexecuted tests passed.

Official primary sources, accessed **2026-12-23 BJT**:

- **S1** [Stripe Issuing authorizations](https://docs.stripe.com/issuing/purchases/authorizations): holds, decision path, incremental/expired states and currency estimates.
- **S2** [Stripe Issuing transactions](https://docs.stripe.com/issuing/purchases/transactions): actual financial events, capture limitations, partial/multiple captures and credit linkage.
- **S3** [Stripe real-time authorizations](https://docs.stripe.com/issuing/controls/real-time-authorizations): two-second contract, fallback reasons and public-preview qualifiers.
- **S4** [Stripe spending controls](https://docs.stripe.com/issuing/controls/spending-controls): private-preview merchant IDs, best-effort aggregation and later excess.
- **S5** [Ramp official ERP guide, plain-text body](https://docs.ramp.com/llms-guides/erp-integrations.txt): API/direct boundary, readiness, ERP-first sync loop and acknowledgment identities. HTML returned a shell; this official body was read.
- **S6** [Ramp Accounting overview](https://support.ramp.com/overview-of-ramp-accounting/): provider/plan labels, accounting dates, receipt support and Beta close-date qualifier.
- **S7** [Ramp existing-card transaction bill-match eligibility](https://support.ramp.com/troubleshooting-transaction-not-appearing-for-bill-match/): clearing, prior sync and original-currency matching constraints.

AI-assisted original synthesis. No bulk copying or financial operations. Production policy, accounting and disputes require accountable review.
