# SEPA collections for business buyers: a business account is not the SDD B2B scheme

[中文](sepa-core-business-payer-mandate-refund-dispute-selection-faq.md) · [Research catalog](research/2026-12-22-commercial-agent-selection-index.en.md) · [Seven-card readiness report](../reports/2026-12-22-commerce-selection/sepa-core-servicing/index.en.html)

## ① Summary: Stripe's business-payer SEPA debits still use Core refund and dispute rules

**Stripe explicitly supports SEPA Direct Debit Core for business and personal accounts, not the SEPA Direct Debit B2B scheme.** “B2B customer” therefore does not remove Core refund rights or create the B2B scheme's finality contract. This is a different rail from SEPA Instant credit transfers or generic pay-by-bank. [S1][S2]

**Synthetic case:** a SaaS supplier collects a euro invoice from a retail business by SEPA debit, then receives a service-credit request while the buyer might approach its bank. The agent checks mandate, original payment, refund and dispute states; it must not submit a card-style evidence defense or issue an uncoordinated second credit. No mandate, debit, refund, dispute response or customer message was operated.

Primary official bodies accessed **2026-12-23 BJT**. S1 requires account approval/verification, supported business/customer locations, EUR presentment and applicable category/transaction limits. Scheme membership is not universal provider/account eligibility; no new launch, GA, fee or SLA is established.

`provenance=synthetic`, `independently_reproduced=false`, `measurement_status=not_measured`; commercial metrics remain `null`. Scheme periods are legal/operational contract facts, not measured performance.

## ② Q1 / Q2 / Q3: scheme, mandate usability and funds are separate facts

### Q1: what changes between Core, B2B and a business payer using Core?

The European Payments Council describes distinct SDD Core and SDD B2B schemes. B2B is exclusively for business payers, is optional for PSPs, and has different mandate checks/refund rules. That does not mean every business payer must or can use it. [S2]

For Core, EPC describes no-questions-asked refund rights during **eight weeks** after the debit, and unauthorized-debit refund requests up to **13 months**. Stripe's Core servicing guide reflects these periods and says a business account still uses Core. Do not select a “no refund” B2B assumption merely from the customer's company identity.

Stripe's guide says SEPA Direct Debit has no manual/partial/multiple capture model. Do not import card authorization/capture controls to hold a bank debit until fulfillment. Use the actual method's processing/settlement state and a separately approved credit/fulfillment policy. This is not a request to execute payments or assess protections.

### Q2: is an active multi-use mandate proof of paid, final or unlimited commercial authority?

No. S3 defines mandate `active` as usable to initiate payment, `inactive` as not usable for future payments, and `pending` as not yet resolved. Single/multi-use describe payment permission scope, not the balance on an invoice, the buyer's procurement approval or service delivery.

Bind a collection to the actual creditor/account context, accepted mandate, payment method, customer and approved obligation. Use established hosted/provider collection rather than placing bank-account data in an agent prompt. EPC identifies creditor responsibility for retaining original mandate/change/cancellation evidence; actual provider/legal allocation must be reviewed.

S1 says a dispute may deactivate a multi-use mandate. Read the actual status after the dispute; obtain new acceptance if inactive rather than silently retrying an old mandate. A newly active mandate would still not erase the old dispute or prove a new commercial obligation.

Stripe says there is no fixed published time from a customer contacting its bank to the provider creating the dispute. Thus a currently empty local dispute queue does not prove that no bank-side dispute is in flight.

### Q3: why is a proactive refund not guaranteed to prevent a duplicate credit?

S1 says a SEPA refund is a **separate bank credit**, not a reversal of the original debit, and cannot be canceled. It recommends refunding only after the original payment fully settles and coordinating with the customer. Refund status must be read from the actual Refund object/events; creation alone is not receipt.

Stripe and Adyen both warn that a bank chargeback can still happen after a merchant refund, producing a double credit. A local refund/dispute lock can prevent the agent from launching duplicate local actions, but it **cannot lock the buyer's bank or guarantee mutual exclusion across schemes**. Track the original debit, merchant refund and bank dispute separately; escalate concurrent/uncertain cases and obtain a supported resolution rather than automatically refunding again.

S1/S4 say there is no merchant evidence-submission/appeal workflow like a card dispute. Do not promise that accepted mandate evidence can win a Dashboard/Disputes API representment. A later agreement with the buyer to repay requires an authorized **new payment**, not reversal of the final bank dispute; Stripe says the dispute fee is not refunded.

Read native reason codes without inventing detail: S4 notes that generic codes can replace more specific reasons for data-protection purposes. A generic reason is not proof of fraud, insufficient funds or customer misconduct. Preserve uncertainty and the applicable servicing contract.

## ③ Three diagrams: scheme selection, servicing ledgers and authorized resolution

Logical roles are shown without invented vendor icons.

### Decision tree

```mermaid
flowchart TD
    A["Business buyer euro bank collection"] --> B{"Actual payment product and scheme verified?"}
    B -->|No| H["Review account and scheme; no finality claim"]
    B -->|Stripe SEPA Direct Debit| C["Core, even for business accounts"]
    B -->|Other provider| D["Verify actual Core or B2B support and contract"]
    C --> E["Read mandate, original payment and obligation"]
    D --> E
    E --> F{"Refund or bank dispute pending/uncertain?"}
    F -->|Yes| G["Coordinate separate ledgers and servicing review"]
    F -->|No| I["Supported separately authorized collection or refund"]
    G --> J["No card-style appeal or guaranteed bank-side lock"]
```

### End-to-end architecture

```mermaid
flowchart LR
    subgraph CP["Commercial control plane"]
        A["Agent servicing proposal"] --> P["Approved obligation, scheme and action authority"]
        P --> O["Customer and finance-owner review"]
    end
    subgraph DP["Bank-debit servicing data plane"]
        M["Accepted mandate and current status"] --> D["Original debit lifecycle"]
        O --> D
        D --> L["Payment and settlement ledger"]
        L --> R["Separately authorized merchant refund"]
        B["Buyer bank"] --> C["Independent bank dispute"]
        C --> L
        R --> E["Refund and duplicate-credit reconciliation"]
        C --> E
        E --> X["Support and approved new resolution"]
        C --> M
    end
```

### Authorization and refund/dispute sequence

```mermaid
sequenceDiagram
    participant A as Agent
    participant F as Finance owner
    participant P as Provider adapter
    participant B as Buyer bank
    A->>P: Read actual Core scheme, mandate, debit, refund and dispute
    A->>F: Service request with settlement and concurrent-credit uncertainty
    F->>F: Coordinate with buyer through approved process
    opt Separately approved settled-payment refund
        F->>P: Supported merchant refund
        P-->>A: Actual Refund state
    end
    opt Independent bank-side dispute occurs
        B-->>P: Bank refund or chargeback outcome
        P-->>A: Native dispute and possible mandate status change
        A->>P: Re-read original, refund and mandate state
        A-->>F: Separate credits and unresolved exposure
    end
    Note over A,F: Local locks cannot block bank action; any new payment needs authority
```

## ④ Comparison matrix: identify the scheme before offering servicing automation

| Mechanism | Fit | Integration | Risk / prerequisite | Ecosystem | Cost basis |
|---|---|---|---|---|---|
| Stripe SDD Core, business payer | Eligible EUR bank debit for a business invoice | Approved capability, accepted mandate and actual debit lifecycle | Not SDD B2B; Core refund/dispute rights remain | Stripe-supported Core rail | Account pricing, operations and losses |
| SDD B2B scheme through supporting PSP | Eligible business payer under actual B2B arrangement | PSP support, mandate confirmation and scheme-specific contract | Optional PSP availability; not provided by Stripe S1 | EPC B2B scheme, not a company-name flag | Actual PSP terms and integration |
| Active multi-use mandate | Supported repeat collections | Current mandate/payment-method/customer mapping | Usable to initiate, not paid or unlimited business authority | Authorization record | Consent operations and retention |
| Merchant SEPA refund | Authorized credit after appropriate settlement checks | Separate Refund object and final status | Cannot cancel; does not prevent independent bank credit | Provider refund versus bank dispute | Refund terms and duplicate-credit exposure |
| Bank dispute servicing | Reflect bank-originated Core refund/chargeback | Native reasons, dispute events and mandate readback | No card-style evidence appeal; reason details may be limited | Bank decision and customer resolution | Disputed amounts, applicable fees and review |
| Local servicing coordinator | Avoid duplicate local automated actions | Shared original-payment ledger and exact authority | Cannot lock external bank or guarantee no double credit | Application governance | Monitoring, support and reconciliation |

## ⑤ Cost and benefit: refund rights are not measured loss rates

The [seven-card readiness report](../reports/2026-12-22-commerce-selection/sepa-core-servicing/index.en.html) keeps `conversion_lift_pct=null`, `p95_latency_ms=null`, `payment_success_pct=null`. We measured no debit success, dispute incidence, recovery rate or time to cash.

- `Customer_credits = Actual_successful_merchant_refunds + Actual_bank_dispute_credits`, reconciled by original debit and actual settlement rather than assumed cancellation.
- `Net_receipt = Native_collected_amount - Actual_refunds - Actual_disputes - Applicable_actual_fees`, with unresolved values retained as unknown.
- `C_total = Applicable_provider_terms + Mandate_and_obligation_controls + Settlement_monitoring + Servicing_review + Reconciliation + Verified_credit_losses`.
- `B_net = Verified_avoided_work_and_local_duplicate_actions - Incremental_cost - Verified_loss`; no invented ROI.

**Official prices:** no numeric SEPA fee list was verified. S1 says dispute fees vary by settlement currency and are not refunded after a bank dispute arrangement. Actual account pricing, usage and losses are unspecified, not zero. Eight-week/13-month rights are scheme facts, not latency bars or a return forecast.

## ⑥ Launch checklist and official sources

- [ ] Record the actual scheme, not merely B2B/B2C customer identity.
- [ ] Distinguish SDD debit from SEPA Instant credit transfer.
- [ ] Verify provider approval, country, currency, category and limits.
- [ ] Do not promise Stripe support for the SDD B2B scheme.
- [ ] Retain approved obligation and accepted mandate mapping.
- [ ] Read current active/pending/inactive status before future use.
- [ ] Separate mandate usability from paid/settled/final state.
- [ ] Do not reuse card manual-capture assumptions for SDD.
- [ ] Re-read mandate status after a dispute.
- [ ] Preserve buyer rights and applicable scheme periods.
- [ ] Check settlement before the supported refund decision.
- [ ] Read actual Refund state; do not treat creation as cash received.
- [ ] Track merchant refund and bank credit independently.
- [ ] Do not claim local locks prevent bank disputes.
- [ ] Do not offer card-style evidence appeal or infer detailed reason from generic codes.
- [ ] Authorize any new payment separately; no customer/bank operations executed.

Official primary bodies accessed **2026-12-23 BJT**:

- **S1** [Stripe SEPA Direct Debit](https://docs.stripe.com/payments/sepa-debit): Core-only support, eligibility, refund/dispute behavior, mandate recheck and no fixed dispute-arrival interval.
- **S2** [European Payments Council SDD overview](https://www.europeanpaymentscouncil.eu/what-we-do/sepa-direct-debit): Core/B2B differences, refund rights and mandate responsibilities.
- **S3** [Stripe Mandate object](https://docs.stripe.com/api/mandates/object): actual usability states and single/multi-use scope.
- **S4** [Adyen SEPA chargebacks](https://docs.adyen.com/risk-management/chargeback-guidelines/sepa-chargebacks/): separate bank action after refund, no dispute management and limited/generic reason codes. Do not infer universal Adyen account support from this servicing page.

AI-assisted original architecture synthesis. Payments, legal and finance owners review actual scheme terms and servicing authority; none executed.
