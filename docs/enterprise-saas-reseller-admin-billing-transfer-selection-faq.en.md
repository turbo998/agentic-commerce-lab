# SaaS reseller agents: delegated administration, purchasing and billing transfer differ

**Language**: English | [中文](enterprise-saas-reseller-admin-billing-transfer-selection-faq.md)  
**Shift**: December 21, 2026 · Round 28  
[H5](../reports/2026-12-21-commerce-selection/reseller-authority/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/reseller-authority/index.en.html)

## ① 📌 Conclusions

**Partner connected is not a sufficient commercial authority model.** Separate Microsoft GDAP/CSP transaction roles, Google purchase consent/Admin access and AWS billing responsibility. Revoking one does not cancel every contract, purchasing right or resource path.

| Case | Verified boundary | Design |
|---|---|---|
| Microsoft | GDAP expiry does not change subscriptions; termination not reseller termination | Separate operations/transaction roles and commercial offboarding |
| Google Workspace | Product-group consent, Admin access and Cloud Billing differ | Verify each transfer/access/billing result |
| AWS Billing Transfer | Effective-period consolidated billing responsibility, not computational-boundary change | Separate finance, views/monitoring and resource administration |

No actual tenants/subscriptions/roles/consents/invitations/orders. Savings/p95/fees/results unmeasured.

## ② 🎯 Q&A

### Q1: Does ending GDAP stop partner license purchases and existing subscriptions?

No. Current Microsoft FAQ says expiry does not change subscriptions, removal does not terminate reseller relationships, and fulfilling Partner Center orders does not require GDAP.[S1]

Its guidance separates service administration from purchase/quantity/cancel/scheduled-change roles. Relationship-assigned groups losing access does not cancel commercial contracts. GDAP and Azure Lighthouse also have independent paths; cross-region management is not cross-region transaction authorization.[S1]

Offboarding must separately define access removal, purchasing/renewal cessation and existing commitments. Do not hide residual authority behind one connected flag.

### Q2: Does a Google transfer authorization move all subscriptions, cloud billing and administrators?

No. Same-product-group subscriptions transfer together, while other groups may remain. New reseller purchase consent replaces the old group's consent. Associated Cloud Billing does not automatically transfer.[S2]

The new reseller can access Admin console unless access is removed. Generated authorization is not completed transfer. Google describes transfers as nonreversible; do not model an ordinary automatic rollback. This does not mean no future new transfer under applicable rules.[S2]

Bind customer/product group/old-new reseller/terms/plan/valid authorization/actual result.

### Q3: Is accepted AWS transfer immediate? Do different showback totals prove double charging?

No. Invitations have UTC acceptance deadlines and month-start effective dates. The source remains responsible for pre-transfer usage; effective-period bills move to the transfer account.[S3]

My view versus Showback/chargeback can show different totals, and pro forma can differ from invoices. Current docs also identify disabled source Cost Anomaly Detection alerts, CUR reconfiguration and credit-visibility changes.[S3][S4]

Billing transfer does not change each AWS Organizations computational boundary or establish universal resource authority. Google's transition month can likewise have bills for different periods, with plan-specific prepaid constraints.[S2] Reconcile sources/periods/views/currencies/invoices before alleging duplicates or issuing refunds.

## ③ 🧭 Architecture

Identify which responsibility is changing.

```mermaid
flowchart TD
    A["Enterprise SaaS/cloud partner agent"] --> B{"Business objective"}
    B --> M["Delegated operations/GDAP/workload roles"]
    B --> P["Reseller orders/contracts/budget"]
    B --> G["Workspace product-group transfer"]
    B --> F["AWS billing responsibility/period/view"]
    M --> V["Customer/object/role/relationship/expiry"]
    P --> V
    G --> V
    F --> V
    V --> R["Actual scoped approval, not connected flag"]
```

Administrative delegation is not commercial/funding authority.

```mermaid
flowchart LR
    Customer["Explicit customer objective"] --> Agent["Read-only assessment/scoped proposal"]
    Agent --> Roles["Native roles/relationships/consent"]
    Roles --> Ops["Applicable workload management"]
    Roles --> Commerce["Original orders/licenses/contract/budget approval"]
    Roles --> Transfer["Native transfer/effective dates"]
    Transfer --> Billing["Actual liability/period/cost views"]
    Billing --> Monitor["CUR/alerts/credits validation"]
    Commerce --> Ledger["Original order/renewal/invoice outcome"]
    Ops --> Audit["Per-customer audit/revocation"]
    Ledger --> Audit
    Monitor --> Audit
```

Enumerate residual paths rather than declare all offboarding complete.

```mermaid
sequenceDiagram
    participant Customer
    participant Agent
    participant Admin
    participant Commercial
    participant Billing
    Customer->>Agent: Define access/purchasing/billing goals
    Agent->>Admin: Actual delegation/groups/independent roles
    Agent->>Commercial: Reseller/transaction roles/orders/commitments
    Agent->>Billing: Transfer/effective periods/actual views
    Agent-->>Customer: Separate proposals and retained obligations
    Customer->>Admin: Approve scoped revocation with admin continuity
    Customer->>Commercial: Separately approve commercial treatment
    Customer->>Billing: Approve finance/monitoring transition
```

## ④ 📊 Selection matrix

| Relationship | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| GDAP/CSP | Microsoft partner customers | Customer/groups/roles/app consent/transaction roles | Delegation not reseller contract/budget | Licenses/identity/operations/support/order reconciliation |
| Workspace reseller | SaaS transfer/licenses | Super admin/product group/plan/new reseller/access | Authorization not completion, Cloud Billing separate | Commitments/prepaid constraints/new plans/operations |
| AWS transfer | Multi-organization/MSP finance | Management accounts/invitation/effect/views/monitoring | Finance not compute migration; pro forma not invoice | Billing Conductor charges documented, rates unverified |
| Shared agent control | Multiple providers | Customer/product/relationship/role/expiry isolation | Read success not every write permission | Tools/control/events/evidence/recovery |

All costs unmeasured. These are different authority/billing layers, not equivalent payment protocols. Orders, renewals, cancellations and liability need applicable contracts/budget/native approval.

## ⑤ 🧪 Permission/TCO plan and seven cards

```text
Plan:expired GDAP with reseller intact/operations-only/Lighthouse
     /partial groups/expired authorization/Cloud Billing not moved
     /accepted before effective date/pro-forma difference/CUR-alert loss
Bind=provider+customer/product/organization+relationship+roles/scopes
    +order/contract approval+effective period+actual invoice/view
TCO=old commitments/prepaid impacts/new plan+identity/integration
   +migration/finance+platform charges+monitoring/audit/recovery
Actual savings/revocation coverage/migration success/p95/fees:not_measured
```

GDAP expiry is not cancellation, authorization is not transfer, and view differences are not savings. AWS console setup requires Billing Conductor with its charges; API availability does not remove monitoring/finance requirements.[S3]

[H5](../reports/2026-12-21-commerce-selection/reseller-authority/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/reseller-authority/index.en.html) are synthetic readiness, no actual tenant/order/financial trials.

**Current watch**: Current GDAP FAQ, Google body updated December18 and AWS transfer docs read. Update dates are not launch dates or popularity measures.

## ⑥ 🛠️ Launch checklist

- [ ] Separate access, purchasing, renewals/cancellations and billing goals.
- [ ] Separate GDAP groups from Partner Center transaction roles.
- [ ] Ending GDAP does not establish commercial/subscription cancellation.
- [ ] Check app consent/actual roles/independent Lighthouse paths.
- [ ] Management geography is not transaction territory.
- [ ] Verify product groups/new-old purchase consent.
- [ ] Verify Admin access and Cloud Billing separately.
- [ ] Distinguish generated/valid authorization from completed transfer.
- [ ] No fabricated rollback or loss of necessary customer administrators.
- [ ] Finance approves commitments/prepayments/new plans/split periods.
- [ ] Verify AWS invitation/UTC deadline/effective period.
- [ ] Label My/showback/pro-forma/invoice/currency.
- [ ] Test CUR/alerts/credit visibility after transition.
- [ ] Read success does not establish purchasing/revocation/transfer writes.
- [ ] Authorize actual customer/order/role/transfer/charges separately.

**Official sources, accessed December22 BJT**

- [S1 Microsoft GDAP FAQ](https://learn.microsoft.com/en-us/partner-center/customers/gdap-faq)
- [S2 Google transfers](https://support.google.com/a/answer/7643791?hl=en), body updated December18; tracking parameters omitted.
- [S3 AWS transfer](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/orgs_transfer_billing.md)
- [S4 AWS billing views](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/orgs_transfer_billing-view-account.md)

AI-assisted architecture research, no actual tenant/order/funds actions; verify deployment authority/contracts/costs. No invented service icons.
