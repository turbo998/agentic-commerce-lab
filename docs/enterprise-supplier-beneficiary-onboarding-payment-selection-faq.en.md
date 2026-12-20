# Supplier payment agents: beneficiary checks, bank changes and approval

**Language**: English | [中文](enterprise-supplier-beneficiary-onboarding-payment-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round26  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/beneficiary/index.en.html)  
**Evidence**: Official capabilities + synthetic states; actual checks/payments/failures/TCO `not_measured`.

## ① 📌 Conclusions

**Created recipient, valid bank, matching name, business approval and receipt are five states.** Agents explain, not impersonate customer risk acceptance.

- Airwallex VERIFIED is account validity, not name match; inspect LOCAL-region details.[S1]
- Wise validation/verification vary by currency; required customer acceptance is explicit.[S2]
- Dynamics protects configured bank fields/workflows, with separate import behavior.[S3]
- Connect balance payout is not arbitrary supplier transfer; configuration/readiness/funds differ.[S4]

**Capability watch**: Current Wise2026Q4 confirmations can bind quotes and names obey privacy/currency rules. Airwallex current Australia coverage is Upcoming, not worldwide checks.[S1][S2]

## ② 🎯 Q&A

### Q1: Does HTTP success/VERIFIED authorize transfer?

No. Airwallex can have mismatched names/types under VERIFIED. Wise created resources may need acceptance; format validation is not bank identity.[S1][S2]

Usable outcomes needing no acknowledgement may follow existing risk policy; don't force all cases manual. Required acceptance cannot be an LLM-default true. Procurement/amount/currency/account version remain separate.

### Q2: Can an old Approved status authorize new bank details?

No. Dynamics protected changes apply after approval; Approved,pending changes distinguishes current approved versus proposed values.[S3]

Policy may permit the old approved account, avoiding needless disruption. Do not pay pending new details or overwrite masters from invoices. Bind actual payment to selected account version/approval.

### Q3: Does enabled workflow protect all imports or make Connect equivalent?

No. Create/update/protected fields differ. Data-entity updates can allow without approval, reject protected changes or create proposals; proposals do not auto-start workflow.[S3]

Connect payout controls depend on dashboards/regions/products. Pending hasn't left Stripe, transit is submitted, paid/failed/canceled differ.[S4] Account IDs/readiness are not purchasing approval.

## ③ 🧭 Architecture

Choose funds model/coverage.

```mermaid
flowchart TD
    A["Enterprise/platform payments"] --> B{"Funds model"}
    B -->|Supplier transfer| C["Wise/Airwallex regional checks"]
    B -->|ERP approval| D["Vendor bank workflow"]
    B -->|Connected balance| E["Connect configuration/region/access"]
    C --> F["Account version/payment approval"]
    D --> F
    E --> F
    F --> G["Idempotent execution/funds readback"]
```

Separate names, masters and money.

```mermaid
flowchart LR
    S["Supplier change request"] --> V["Format/account/name checks"]
    V --> C["Required customer risk acceptance"]
    C --> M["Authorized master/version"]
    M --> P["Purchasing/payment approval"]
    P --> T["Bounded transfer/payout"]
    T --> R["Actual funds state"]
    R --> E["ERP/reconciliation/exceptions"]
```

Do not fabricate risk acceptance.

```mermaid
sequenceDiagram
    participant Agent
    participant Verify
    participant Customer
    participant Finance
    participant Pay
    Agent->>Verify: Supported details/version
    Verify-->>Agent: Outcome/check scope/acceptance requirement
    alt Customer acceptance required
        Agent->>Customer: Discrepancy/risk explanation
        Customer-->>Agent: Actual choice, not default acceptance
    end
    alt Required acceptance missing or invalid data
        Agent-->>Customer: No payment; correction/rejection
    else Acceptance conditions/data valid
        Agent->>Finance: Masters/version/purchasing approval
        Finance-->>Pay: Authorized scope
        Pay->>Pay: Account/amount/idempotency checks
        Pay-->>Agent: Actual status, not created as paid
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Airwallex | Supported LOCAL transfers | Validate/verify/details/transfer | Validity not name guarantee; Australia Upcoming | Checks/FX/transfer/review |
| Wise | Supported recipients/currencies | Requirements/confirmation/quote | Currency-specific checks; explicit acceptance | Fees/FX/operations |
| Dynamics | Supplier masters | Fields/create/update/import/workflow | Current approved versus pending/import rules | ERP/integration/review |
| Connect | Platform balance payouts | Accounts/access/region/products | Not generic transfer; readiness not receipt | Connect/payout/FX/operations |
| Custom | Multi-ERP/providers | Versions/approval/ledger | AI/frameworks not bank/customer authority | Tools/governance/recovery |

All costs unmeasured. Existence checks are not universal ownership/name verification.

## ⑤ 🧪 Synthetic states/cost

Created recipient, PARTIAL_FAILURE, required acceptance true, accepted false: no automatic transfer. Actual customer acceptance/correction and business approval resolve it.[S2]

```text
Payment = business approval + account version + checks/required acceptance + amount/currency
Technical ready != approval != actual paid
TCO = checks/FX/transfers + ERP/operations/review + evidenced recovery
Unknown outcome/name is not invented success
```

[Cards](../reports/2026-12-20-commerce-selection/beneficiary/index.en.html) contain no actual banks/KYB/payments.

## ⑥ 🛠️ Checklist

- [ ] Validation/name verification/business approval distinct.
- [ ] Check type/regions/currencies/details.
- [ ] Actual required customer acceptance.
- [ ] Existing policy for usable/no-acceptance cases.
- [ ] No invoice-to-master bank overwrite.
- [ ] Approved old/pending new version distinct.
- [ ] Create/update/import/protected fields verified.
- [ ] Actual proposal submission/approval.
- [ ] Connect model/region/payout access verified.
- [ ] Account/amount/approval/idempotency rechecked.
- [ ] Created/pending/transit/paid/failed distinct.
- [ ] No real bank/identity data in reports/models.

**Official sources, retrieved December21,2026 BJT**

- [S1 Airwallex](https://www.airwallex.com/docs/payouts/beneficiaries/verify-a-beneficiary-account).
- [S2 Wise](https://docs.wise.com/guides/product/send-money/recipients/recipient-verification).
- [S3 Dynamics](https://learn.microsoft.com/dynamics365/finance/accounts-payable/vendor-bank-account-workflow).
- [S4 Connect](https://docs.stripe.com/connect/manage-connected-account-payouts?locale=en-GB).

AI-assisted architecture, not banking/KYB/legal/payment acceptance; verify eligibility/fees/policies.
