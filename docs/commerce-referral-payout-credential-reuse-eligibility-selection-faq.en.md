# Referral-bonus agents: a saved payment method is not an eligible payout destination or disbursement approval

[中文](commerce-referral-payout-credential-reuse-eligibility-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Earned referral bonuses and approved standalone compensation. `synthetic` cases, KPIs `not_measured`; no enablement, recipient/SetupIntent creation or payouts. Not a repeat of identity migration or generic settlement states.

## 📌 Executive selection

**Identify the obligation before choosing a money action.** Original refunds, credential reuse and new payouts are not one tool. Reuse asynchronously projects eligible PaymentMethods into PayoutMethods, initially disabled; enable the method, verify active recipient capability, and separately authorize disbursement.[S1][S2]

Current reuse supports US/EU/UK debit cards and US ACH bank accounts, not wallet-added cards, legacy Cards or Sources. A type present in the generic PayoutMethod schema does not establish support in this subfeature.[S1][S3]

**Creating a PayoutIntent is not necessarily drafting.** Default automatic confirmation can enter pending without another action. For review-before-send, explicitly choose manual and verify authority before creation. Availability must be checked by sender/API scope rather than the word Global.[S4]

## 🎯 Q&A: pay an existing member without wrong recipients or double payments

### Q1: Why not pay out directly to any saved payment method?

Inbound collection and outbound eligibility differ. Customer Accounts need recipient configuration/active capability; correlate asynchronous PayoutMethods through explicit alternative references, not email or last four digits. An ID is not eligible payments/transfers usage.[S1]

Reuse is restricted to the Stripe account that collected the credentials; organizational sharing does not extend that scope. India-based Stripe integrations are unsupported for reuse, a sender-account country restriction—not simply the recipient's location.[S1]

### Q2: Does a successful OutboundSetupIntent mean the bonus arrived?

No. It enables the payout method. An actual payout separately binds a financial account, recipient/method, amount/currency, fees/FX and authority. Available funding, destination eligibility and final payout/return state still need verification.[S1][S4]

Refunds reference an original Charge/PaymentIntent and return only to that original method. A referral bonus is not an original refund. Alternative payment after failed refund requires confirmed failure/returned funds and separate authority to prevent double payment; relabeling as refund is not a workaround.[S5]

### Q3: Does detaching a PaymentMethod guarantee immediate PayoutMethod invalidation?

The specialized guide says detachment archives the projection and makes usage ineligible. The retrieved generic object description says Stripe does not automatically archive PayoutMethods.[S1][S3] **This is a visible documentation scope/description discrepancy, not a measured immediate-revocation guarantee.**

Block new application proposals on detach/update and recheck current archived/restricted/usage and recipient capability before execution. Validate the applicable version in an approved sandbox. Whether an already-sent payout can be canceled/returned needs separate evidence; detachment does not establish recovery.

## 🧭 Obligation selection, method enablement and separate payout

[Interactive cases](../reports/2026-12-31-commerce-peer/study.html#payout-credential-reuse) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/payout-credential-reuse/architecture.svg)

```mermaid
flowchart TD
    A["Pay a member"] --> B{"Economic obligation?"}
    B -->|Original transaction refund| R["Charge/PaymentIntent refund path"]
    B -->|Approved bonus/compensation| C{"Eligible reusable PaymentMethod?"}
    C -->|Type/account/country qualify| D["Async projection → setup → current eligibility"]
    C -->|No| E["Separate secure recipient onboarding, not model credential collection"]
    D --> G["Active recipient + funding + explicit payout approval"]
    E --> G
    G --> P["Controlled payout flow → native readback"]
```

```mermaid
flowchart LR
    E["ERP/referral system: earned payable"] --> C["Control plane: beneficiary/amount/currency/budget/approval"]
    PM["Collected PaymentMethod"] --> PJ["Async PayoutMethod: collecting-account scope"]
    PJ --> S["Setup + current usage/restricted/archived"]
    A["Recipient configuration + active capability"] --> C
    S --> C
    C --> P["Stripe Global Payouts: funding and confirmation policy"]
    P --> L["Payout and return ledger"]
    L --> E
```

```mermaid
sequenceDiagram
    participant B as Business approver
    participant G as Control plane
    participant S as Stripe
    B->>G: Approve obligation and beneficiary
    G->>S: Retrieve explicitly related PayoutMethod
    S-->>G: Projection can be pending/disabled
    G->>S: Controlled method setup, verify actual outcome
    S-->>G: Setup result and usage
    G->>S: Check recipient active, funds, geography/currency and latest method state
    G-->>B: Exact payout, fees/FX and confirmation policy
    B->>G: Approve this payout revision
    G->>S: Explicit manual or already-authorized automatic policy
    S-->>G: Native payout status; setup is not arrival
```

## 📊 Execution-path matrix

| Path | Fit / integration | Eligibility/authority boundary | Cost/ecosystem |
|---|---|---|---|
| Global Payouts credential reuse | Existing supported PaymentMethod, less recollection | Configuration, collecting account, async projection, setup and active capability all required | Rail/FX/verification/state operation; numeric rates unverified |
| Hosted recipient onboarding | No eligible reusable destination | Sensitive details entered in hosted UI; API AccountLinks and Dashboard email flows have different lifetimes/rules | Less custom sensitive-form code, not exemption from country/method requirements [S2] |
| Original Refund | Genuine original-transaction return, not bonus | Original Charge/PaymentIntent, available balance and refund state; no arbitrary destination | Original processing fee need not return; exceptions separately reconciled [S5] |
| Other approved payout channel | Reuse/original channel unavailable | Independently verify recipient, contracts/tax/budget; no assumed identifier portability | Separate contracts/data handling; unknown is not a free fallback |

Hosted onboarding and reuse establish eligible destinations, not payment authority. Schema wallet coverage does not extend credential reuse to Apple Pay payment credentials.[S1][S3]

## 🧪 Coverage, friction, cost and seven-card report

Measure reusable-method coverage, recollection rate, completed payouts, wrong-recipient/double-payment errors and review load. Saved-card or setup success is not payout completion. Reduced forms may help conversion; none was measured here.

`C = payout/FX/rail terms + destination/identity checks + async projection/state handling + funding/budget operation + exceptions`. Separate bonus face value from platform fees. Existing credentials do not make total cost zero.

| Item | Status / provenance |
|---|---|
| Reuse coverage, payout success, P95, retention/referral lift | not_measured / JSON null |
| Supported types, disabled→eligible, active recipient | Official workflow, not executed |
| Detachment projection versus generic archive description | Unresolved scope discrepancy; versioned validation required |
| Numeric official_list_price | Not verified or invented |

[Seven cards](../reports/2026-12-31-commerce-peer/payout-credential-reuse/index.en.html) plan projection delays, disabled methods, wallet/account mismatch, detachment/restrictions and automatic creation semantics. No real account operations.

**Capability watch**: current guidance gives earliest supported preview version 2026-04-22, not a verified launch date. Schema/example dates do not establish same-day release or popularity; documentation differences remain explicit.

## 🛠️ Production review checklist

- [ ] Approve the real bonus/compensation liability; do not disguise it as a refund.
- [ ] Verify sender/mode/collecting account/customer/recipient/beneficiary mapping.
- [ ] Limit reuse to supported PaymentMethod types, not generic schema enums.
- [ ] Correlate async projection; setup success is not sent funds.
- [ ] Verify active recipient capability and current method usage/archived/restricted.
- [ ] Use explicit manual review when required; automatic creation is not a harmless draft.
- [ ] Bind amount/currency/fees/FX/funding source to approved revision.
- [ ] Recheck after detach/update; do not infer automatic recall of sent funds.
- [ ] Host sensitive collection and use least-privilege live keys; no credentials in models.
- [ ] Reconcile payouts/returns separately from refunds to prevent double payment.
- [ ] Validate specialized/generic documentation differences in an approved sandbox.

### Official sources

- [S1 · Credential reuse, projection, setup and detach](https://docs.stripe.com/global-payouts/credential-reuse)
- [S2 · Recipients, capabilities and hosted onboarding](https://docs.stripe.com/global-payouts/recipient-creation?dashboard-or-api=api)
- [S3 · Generic PayoutMethod object and archive description discrepancy](https://docs.stripe.com/api/v2/money-management/payout-methods/object?api-version=preview)
- [S4 · PayoutIntent availability and confirmation policy](https://docs.stripe.com/global-payouts/send-money)
- [S5 · Refunds and destination restrictions](https://docs.stripe.com/refunds)

Original AI-assisted study, not payment approval, fund arrival or compliance certification.
