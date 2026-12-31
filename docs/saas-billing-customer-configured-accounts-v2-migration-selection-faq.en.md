# SaaS billing identity: acct_ can represent a customer, not merchant authority or a new subscription

[中文](saas-billing-customer-configured-accounts-v2-migration-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Enterprise SaaS renewal/service agents and ERP billing identity. `synthetic` architecture, outcomes `not_measured`; no preview enablement, account creation, customer migration or payments.

## 📌 Executive selection

**Customer→Account is an identity/event-contract migration, not replacing cus_ with acct_.** Accounts v2 customer, merchant and recipient configurations provide different functionality. An Account may have multiple configurations, but its prefix establishes neither capabilities nor SaaS workspace permissions.[S1][S2]

Supported integrations use `customer_account` to reference customer-configured Accounts while retaining v1 Billing/Payments endpoints. A response can contain both customer references; do not create another customer or subscription merely because two formats appear.[S1]

**Availability is scoped**: Accounts v2 is GA for Connect/Global Payouts, public preview for other Stripe users; preview callers require a preview version. Ordinary SaaS must not use Connect's GA label to bypass its own preview/compatibility assessment.[S1]

## 🎯 Q&A: avoid duplicate invoices and false churn after “new accounts”

### Q1: Are cus_ and acct_ in one response two paying parties?

Not necessarily. Official compatibility responses return both. Preserve confirmed platform mappings to existing customers/contracts rather than forking ledgers by prefix or blindly merging distinct businesses by email.[S1]

A proposed application key includes Stripe context, sandbox/live, business tenant/paying entity, native type and related references. Workspace administrator, payer, subscription owner and merchant privileges remain separate. Customer configuration grants none of the other business rights.

### Q2: Does missing subscriptions or invoice_credit_balance mean zero?

No. Account has no subscriptions array; use the Subscriptions API with customer/customer_account and complete pagination/status filtering. Its default excludes canceled subscriptions, so a first/default page is not full history.[S1][S3]

Some functions still use acct_ in `/v1/customers/{id}` paths, including cash balances and balance transactions. Missing v2 properties do not establish financial zero. `defaults.currency` does not apply to the customer configuration; a displayed default USD must not rewrite invoice/credit currencies.[S1]

Some v2 properties return **include-dependent null**, irrespective of actual values. Dependency is **endpoint-specific**. Request the required identity/configuration; an unrequested configuration is not proof of no capability or closure.[S4]

### Q3: Can opting out or account.created follow ordinary new-customer/closure flows?

No. Associated Account.created records Account creation, not the original customer's start date. Mapping is not fully lossless: address validation, tax configuration and custom-field limits need review. Preserve actual business tenure so renewal segmentation does not turn old customers into new ones.[S1]

Preview enablement changes hosted Checkout/Dashboard customer creation and synchronizes existing Customers. Opt-out does not reverse existing associations. Preview excludes cloning, organization-wide customer/payment-method sharing and third-party tax integrations. Agents must not toggle settings or create replacement Customers and recharge to “repair” compatibility.[S1]

Accounts emit thin events; account creation and customer configuration are separate events. Subscription actions still use v1 subscription events. Account closure alone must not silently decide every contract, debt and service entitlement.[S1][S5]

## 🧭 Selection, identity separation and ledger readback

[Interactive cases](../reports/2026-12-31-commerce-peer/study.html#customer-account-migration) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/customer-account-migration/architecture.svg)

```mermaid
flowchart TD
    A["SaaS customer identity"] --> B{"Existing supported Customer integration sufficient?"}
    B -->|Yes, no new configuration need| C["Retain v1; no forced migration for a new object name"]
    B -->|Account functionality required| D["Check scoped GA/preview and feature gaps"]
    D --> E{"Unsupported sharing/tax needs?"}
    E -->|Yes| F["Resolve compatibility/contracts before preview"]
    E -->|No, approved pilot| G["Map references → mixed APIs → event/ledger acceptance"]
```

```mermaid
flowchart LR
    U["Tenant / payer / user role"] --> P["Business control plane: contract/change authority"]
    P --> M["Confirmed Customer ↔ customer-configured Account mapping"]
    M --> A["Accounts v2: identity/configuration/include"]
    M --> B["v1 Billing: subscription/invoice/balance paths"]
    A --> E["Thin account events"]
    B --> S["v1 subscription events"]
    E --> L["One business ledger/ERP projection"]
    S --> L
    L --> P
```

```mermaid
sequenceDiagram
    participant C as Renewal / service agent
    participant G as Business authority service
    participant A as Stripe Accounts
    participant B as Stripe Billing
    C->>G: Specified customer/contract query or change proposal
    G->>A: Supported version; actual customer configuration/include fields
    A-->>G: Account and confirmed mapping; unrequested is not zero
    G->>B: Correct customer_account/compatible v1 paths
    B-->>G: Subscriptions, invoices, balances and pagination/status
    G->>G: Compare original history/contract and verify authority
    G-->>C: Verified result or explicit gap; no automatic duplicate customer/subscription
    Note over A,B: Account and subscription event contracts remain distinct
```

## 📊 Implementation-path matrix

| Path | Fit / ecosystem | Integration/operations | Risk/compatibility | Cost |
|---|---|---|---|---|
| Retain Customers v1 | Stable existing SaaS billing without migration need | Existing IDs, events and contracts; monitor applicable support | New API does not require rebuilding customers; verify actual rights | Existing operation/contracts; numeric costs unverified |
| Customer-configured Accounts v2 | Approved configuration model with gaps assessed | Preview/version, parameters, include, mixed APIs and thin/v1 events | Created is not tenure; missing is not zero; opt-out not association rollback | Migration, dual read/reconciliation, tax/rights review and exceptions |
| Isolated pilot/adapter | Phased multitenant SaaS migration and stable ERP business key | Sandbox first, explicit mapping, event replay and ledger comparison | Business key is not email/prefix; one contract must not create two subscriptions | Dual operation/testing separately budgeted, not assumed cheaper |

Not every Billing endpoint has a v2 replacement. Mixed namespaces are supported; v2 pagination/include/idempotency are not v1 parsing semantics.[S5]

## 🧪 Retention data, cost and seven-card report

Compare subscriptions, balance/currency, invoice links, tax, authority and tenure for the **same business payer/contract**, not equal counts of cus_ and acct_ objects. More representations do not imply more customers/revenue.

`C_migration = identity/parameter adapter + data/tax review + dual events + ledger comparison + sandbox tests + human exceptions`. No verified numeric migration fee or actual metering; no invented official_list_price.

| Metric | Status / provenance |
|---|---|
| Retention lift, duplicate invoicing, migration P95, actual cost | not_measured / JSON null |
| Mapping/missing-field behavior | Official contracts, not migrated customer results |
| Rollback or organization payment-method sharing | Not inferred from object existence; preview restrictions apply |
| Measurement dataset | No real or sandbox customer operations |

[Seven cards](../reports/2026-12-31-commerce-peer/customer-account-migration/index.en.html) plan dual-reference deduplication, missing subscriptions, include-dependent null and persistent associations after opt-out. No fabricated migration pass rate.

**Capability watch**: current customer-configured Account/preview effects verified; first release and daily popularity not established. Example API-version dates are not product launch dates or tenant-access evidence.

## 🛠️ Production migration checklist

- [ ] Verify scoped GA/preview; no unauthorized account-wide enablement.
- [ ] Inventory unsupported sharing, cloning and third-party tax integrations.
- [ ] Bind payer/contract, platform context, mode and confirmed mapping; no email-only merges.
- [ ] Use customer_account/compatible paths, not prefix substitution or duplicate customers.
- [ ] Separate configurations, merchant capabilities, application roles and subscription authority.
- [ ] Distinguish unrequested include, absent container, actual null and financial zero.
- [ ] Read complete filtered/paginated subscriptions, invoices, balances, currencies and tax.
- [ ] Preserve original tenure; Account.created does not trigger new-customer discounts.
- [ ] Validate thin Account and v1 subscription events together; deduplicate business effects.
- [ ] Opt-out is not association rollback; exception migrations need an approved ledger-preserving plan.

### Official sources

- [S1 · Customer-configured Accounts, mappings and preview limitations](https://docs.stripe.com/accounts-v2/use-accounts-as-customers)
- [S2 · Account object and applied configurations](https://docs.stripe.com/api/v2/core/accounts/object)
- [S3 · Subscription list customer_account, pagination and status](https://docs.stripe.com/api/subscriptions/list)
- [S4 · Endpoint-specific include-dependent null](https://docs.stripe.com/api-includable-response-values)
- [S5 · API v2 namespaces, versions, pagination and events](https://docs.stripe.com/api-v2-overview)

Original AI-assisted architecture study, not account migration, tax advice or payment authority.
