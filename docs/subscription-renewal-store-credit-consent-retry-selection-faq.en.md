# Subscription renewal: ineligible credit can use backup payment; failed credit is a different branch

[中文](subscription-renewal-store-credit-consent-retry-selection-faq.md) · [Seven cards](../reports/2026-12-31-commerce-peer/subscription-store-credit-retry/index.en.html) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2026-12-31 BJT. Retail replenishment and retention; original `synthetic` cases, commercial KPIs `not_measured`. No contracts, balances, billing attempts or charges created.

## 📌 Executive selection

**Inapplicable store credit and a failed store-credit payment are different branches.** An eligible Shopify renewal applies credit first and uses backup payment for the remainder. Zero balance, currency-account mismatch or other ineligibility can leave the ordinary full backup payment path. But `STORE_CREDIT_PAYMENT_FAILED` explicitly means no credit taken and no backup method charged for that attempt. It is not permission for an agent to charge the card separately.[S1][S2]

Selling plans and individual contracts have independent `allowStoreCredit` settings, default false. Changing a plan **does not update existing contracts**. Customers must explicitly opt in to using credit for future renewals; the Customer Account API field is read-only, not an update operation.[S1][S3]

This study uses API `2027-01` documentation. Verify shop enablement, actual API/webhook versions, scopes and error codes; neither Beijing midnight nor an older generic error proves a financial terminal state.

## 🎯 Q&A: distinguish consent, payment attempts and retries

### Q1: Does retention credit automatically offset every subscription next month?

No. Granting credit and authorizing its use for future renewals differ. Contracts retain individual settings. A cycle with a contract edit requires both edited-contract and main-contract permission; a schedule-only edit does not create an edited contract.[S1]

Eligibility also depends on merchant enablement, a credit account in contract currency, balance, items and supported backup method. The guide lists vaulted cards including Apple Pay/Google Pay, PayPal and Shop Pay. Unsupported methods, gift-card lines and fixed-plan lines can prevent credit use. A true setting is not a guarantee of actual consumption this cycle.[S1]

### Q2: If concurrent subscriptions compete for one balance, may the agent generate a fresh key and retry?

Separate **retransmission of the same request** from **a new attempt after a known failure**. For timeout/unknown outcome, preserve the original key and read the original attempt; do not generate keys to try your luck. After confirmed failure and retry authorization, a fresh key creates a new attempt using the current balance; it can still fail.[S2][S4]

A successful `subscriptionBillingAttemptCreate` response can contain `PendingState`. Inspect the state union for pending, success, action-required and failed. Receiving an ID is not receiving funds. Map `contract + cycle + attempt` to its key; check `originTime` when selecting a cycle so another cycle is not mistaken for recovery.[S4]

### Q3: Why should an agent not delete future edits to withdraw credit permission?

The documented off-switch is false followed by commit. Current/upcoming billing-cycle contract edits can block the update with `CONTRACT_HAS_FUTURE_EDITS`. Deleting edits also removes skips and billing-date changes; the guide requires recording and reapplying them.[S1]

**Withdrawing credit permission does not approve removal of skips or rescheduling.** Have an authorized workflow preserve, verify and restore the customer's choices. Without reliable recovery, explicitly escalate rather than silently clean up state for API success.

## 🧭 Payment, control-plane and recovery diagrams

[Interactive renewal branches and budget calculator](../reports/2026-12-31-commerce-peer/study.html#subscription-store-credit-retry) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/subscription-store-credit-retry/architecture.svg). Unknown inputs remain unknown; no payments are created.

```mermaid
flowchart TD
    A["Renewal due"] --> B{"Actual contract permits credit and conditions qualify?"}
    B -->|Inapplicable| C["Ordinary full backup payment under contract"]
    B -->|Eligible| D["Create one billing attempt"]
    D --> E{"Actual attempt state"}
    E -->|Pending / action required| F["Read back or customer challenge; no extra charge"]
    E -->|Success| G["Verify native order and finances"]
    E -->|STORE_CREDIT_PAYMENT_FAILED| H["Neither rail charged; authorize any new attempt"]
    E -->|Other/generic failure| I["Handle actual error; do not infer no-charge guarantee"]
```

```mermaid
flowchart LR
    A["Agent: retention proposal"] --> C["Control plane: consent/contract/cycle/retry policy"]
    C --> P["Plan eligibility + independent contract setting"]
    C --> Q["Attempt ledger: key / ID / state"]
    P --> S["Shopify renewal orchestration"]
    Q --> S
    S --> B["Store credit"]
    S --> M["Supported backup method"]
    S --> R["Native order and financial readback"]
    R --> E["ERP/service projection and exception queue"]
```

```mermaid
sequenceDiagram
    participant U as Customer
    participant C as Control plane
    participant S as Shopify
    U->>C: Explicitly opt into credit for future renewals
    C->>S: Calculate → verify effective setting → commit
    C->>S: Attempt(cycle, key-A)
    S-->>C: ID / pending, not success
    Note over C,S: Timeout retransmission retains key-A; read original attempt
    S-->>C: Failed + STORE_CREDIT_PAYMENT_FAILED
    C->>C: Record neither charged; verify retry policy/current contract
    C->>S: Authorized new attempt(cycle, key-B)
    S-->>C: Can succeed, require action or fail again
    C->>S: Read native order/finances; prevent duplicate fulfillment
```

## 📊 Balance-mechanism selection matrix

| Mechanism | Business fit / ecosystem | Integration/operations | Risk and ledger boundary | Fees / API cost |
|---|---|---|---|---|
| Shopify credit + subscription | Retail subscription retention and credit offset | Plan/contract/edited-cycle consent and attempt monitoring | Ineligibility differs from failed payment; no-charge guarantee belongs to the explicit code | Numeric fees unverified, `not_measured`; face-value credit is not an API fee |
| Shopify backup only | Existing renewal where credit is disabled/inapplicable | Preserve contracted route and customer challenge | Do not bypass platform with an agent-side charge after credit failure | Separate payment/platform terms and exception effort |
| Stripe customer credit / invoice balance | Invoice-adjustment ledger in Stripe billing | Currency, balance transactions and invoice mapping | Not bank cash or a billing credit grant; not Shopify's allow flag | Separate credit liabilities, collections and service fees; numeric fees unverified |
| Stripe customer cash balance | Bank-transfer funds and invoice payments | Actual funding, currency and balance readback | Represents received funds; a normal credit adjustment is not cash funding | Bank/platform/reconciliation terms unverified numerically |

Stripe distinctions use [S5]. These mechanisms are not interchangeable adapters for Shopify store-credit APIs. Global availability, fee superiority and success rates are not established.

## 🧪 Retention, ledger and cost measurement

`C = platform/app + payment fees + credit-liability operation + event/idempotency storage + human exceptions + compensation`. Retention credit face value is an economic-cost/liability concern, not interchangeable with refunds or processing fees. Evaluate retention net of promotion cost, refunds and complaints, not successful attempt count alone.

| Metric | Result / definition |
|---|---|
| Renewal success, retention lift, P95, cost per successful renewal | `not_measured` / JSON `null` |
| Duplicate charge or fulfillment for one cycle | `not_measured`; needs sandbox and ledger comparison |
| Explicit STORE_CREDIT_PAYMENT_FAILED meaning | Official guarantee, not our fault-injection result |
| Numeric official_list_price | Not verified in this round; not invented |

[Seven cards](../reports/2026-12-31-commerce-peer/subscription-store-credit-retry/index.en.html) plan concurrent balance changes, older generic errors, withdrawal with future edits, and same-key retransmission versus new-key attempts. No fabricated pass rate and no assumption that all failures mean no charge.

**Capability watch**: permission announced 2026-11-19; specific error code announced 2026-12-16. The latter states versions `2026-04`–`2026-10` return `PROCESSING_ERROR`, earlier ones `UNEXPECTED_ERROR`.[S2][S3] No 2026-12-31 launch or popularity leadership established.

## 🛠️ Production risk checklist

- [ ] Record credit grants, customer consent, contract settings and actual consumption separately.
- [ ] Recheck each contract after plan changes; do not treat read-only portal display as a write.
- [ ] Verify currency, backup support, merchant setting and edited cycles; no guaranteed offset promise.
- [ ] Match error codes to API/webhook versions; generic errors do not establish neither rail charged.
- [ ] Pending/action-required does not create another charge; preserve keys on retransmission and read back.
- [ ] New attempts require known failure, exact cycle mapping, authorized retry and stop limits.
- [ ] Preserve/reapply skips and rescheduling during consent withdrawal; no unapproved deletion.
- [ ] Reconcile orders, credit transactions, external payment and ERP separately; deduplicate fulfillment.
- [ ] Test balance competition and unknown outcomes in approved shops; no unmeasured success claims.

### Official sources

- [S1 · Use store credit with subscriptions](https://shopify.dev/docs/apps/build/purchase-options/subscriptions/store-credit)
- [S2 · STORE_CREDIT_PAYMENT_FAILED, 2026-12-16](https://shopify.dev/changelog/posts/new-store-credit-payment-failed-error-code-for-subscription-billing-attempts)
- [S3 · allowStoreCredit, 2026-11-19](https://shopify.dev/changelog/posts/subscriptions-now-support-store-credit-with-allowstorecredit)
- [S4 · subscriptionBillingAttemptCreate, 2027-01](https://shopify.dev/docs/api/admin-graphql/2027-01/mutations/subscriptionBillingAttemptCreate)
- [S5 · Stripe credit versus cash balance](https://docs.stripe.com/invoicing/customer/balance)

Original AI-assisted architecture research; accountable teams must verify shop permissions, customer consent and accounting.
