# Commercial financial agents: data consent, cash visibility and payments

**Language**: English | [中文](business-financial-data-consent-payment-initiation-selection-faq.md)  
**Shift**: December21,2026 · Round5  
[H5](../reports/2026-12-21-commerce-selection/financial-data/workbench.html) · [Cards](../reports/2026-12-21-commerce-selection/financial-data/index.en.html)

## ① 📌 Conclusions

**Linked accounts/balance access do not authorize or reserve a payment.** Keep cash visibility read-only; payment mandates/approval/services remain separate.

- Stripe permissions/async refresh/status/as_of matter.[S1][S2]
- Plaid Auth/Transactions differ from Transfer; pending/posting uses remove/add.[S3][S4]
- Current TrueLayer new integrations use UK Data v3, not Payments consent.[S5]
- ERP preserves currencies/states/freshness; no automated credit/investment decisions.

No actual financial accounts connected. Accuracy/cash/payments/p95/TCO `not_measured`.

## ② 🎯 Q&A

### Q1: Balance1000/payment900: execute?

Not sufficient. Synthetic balance has currency/type/as_of; current ignores unposted items, available is not a reservation.[S2]

Refresh/webhook can fail; balances can be null/stale. Check actual status, not active/cached data as current funds.[S2] Unknown consent/data never expands scope.

### Q2: Pending100 plus posted110 equals210 expense?

No. Plaid removes pending and adds a new posted ID, possibly on different pages; linking may be absent and amounts change.[S3] Apply added/modified/removed/cursor consistently; posted can change later. No forced matching of unknown records.

### Q3: Why payment consent/reconnection after data sharing?

Data access is not debit POA. Plaid Transfer has authorization/risk/create steps; approved can include unknown-risk rationale, not settlement guarantee.[S4]

TrueLayer expired/revoked connections need a new journey; reconfirmation is documented in development. v1/v3 flows differ.[S5] Users complete official bank authentication, never giving passwords/OTP to agents.

## ③ 🧭 Architecture

Choose read-only needs first.

```mermaid
flowchart TD
    A["Cash visibility/reconciliation"] --> B{"Data product"}
    B -->|Stripe| C["FC permissions/refresh"]
    B -->|Plaid| D["Data/sync"]
    B -->|Eligible TrueLayer| E["Data v3 connection"]
    C --> F["Controlled read-only ledger"]
    D --> F
    E --> F
    F --> G{"Payment needed?"}
    G -->|Yes| H["Separate payment authority"]
    G -->|No| I["Retain read-only scope"]
```

Grounding is not money authority.

```mermaid
flowchart LR
    U["Actual data consent"] --> C["Connection/scope"]
    C --> R["Refresh/sync/time"]
    R --> L["Currency/state/updates"]
    L --> A["Agent explanation"]
    A --> P["Separate purchase/payment approval"]
    P --> T["Original transfer/PSP"]
    T --> E["Bank/ERP reconciliation"]
```

Errors do not manufacture fresh balances.

```mermaid
sequenceDiagram
    participant Agent
    participant Consent
    participant Data
    participant Buyer
    participant Pay
    Agent->>Consent: Required scopes/accounts
    Consent->>Buyer: Official consent/authentication
    Buyer-->>Consent: Actual decision
    Consent->>Data: Authorized refresh/sync
    Data-->>Agent: Status/as_of/currency/updates
    alt Unknown data/consent
        Agent-->>Buyer: Explicit unknown/reconnect, no payment
    else Separate payment approval valid
        Agent->>Pay: Bounded proposal
        Pay-->>Agent: Actual money state
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| FC | Stripe merchants | Registration/permissions/refresh | Active not fresh; data not purchase mandate | Data/refresh/payment/operations |
| Plaid | Supported accounts | Link/Item/sync/Transfer eligibility | Auth not POA; different IDs; approval not zero risk | Products/calls/Transfer/review |
| TrueLayer | Current UK Data v3 | Connections/scopes/hosted UX | Data not Payments; version/regulation | Contracts/data/payment |
| ERP/custom | Enterprise visibility | Sources/currency/time/access | Frameworks grant no payment rights | Models/tools/DB/review |

All actual fees unmeasured. Verify accounts/regions/products, not global bank-count marketing.

## ⑤ 🧪 Illustration/cost

Synthetic matched pending100 removed/posted110 added: posted110, not210. Unknown linkage remains unknown; no actual financial data used.

```text
Plan revoked consent/failed-stale refresh/currencies/pagination/modified posted
TCO = data/calls + payment rails + compliance/storage/operations + review
Refresh latency, bank as_of and settlement are different
Balances/forecasts/matching/payment success: not_measured
```

[H5](../reports/2026-12-21-commerce-selection/financial-data/workbench.html)/[cards](../reports/2026-12-21-commerce-selection/financial-data/index.en.html) are declared architecture, not financial-model tests.

**Daily watch**: Current v3/UK/developing-reconfirmation and refresh/sync boundaries verified; no December21 launch/popularity claim. Do not copy v1 country coverage into v3.

## ⑥ 🛠️ Checklist

- [ ] Minimal correct data scopes/accounts.
- [ ] Data consent/POA/purchase approval distinct.
- [ ] User handles bank credentials/OTP.
- [ ] Actual refresh/status/as_of/availability.
- [ ] Balance types/currencies/null/stale separate.
- [ ] Complete sync/cursor updates.
- [ ] No forced unknown linking/double counting.
- [ ] Explicit expired/revoked reconnection.
- [ ] Product/version/region/regulatory eligibility.
- [ ] Approved/created/settled/receipt distinct.
- [ ] Original bank/ERP events auditable.
- [ ] No private data/research or credit/investment decisions.

**Official sources, accessed December22 BJT**

- [S1 FC](https://docs.stripe.com/financial-connections/fundamentals?locale=en-GB)
- [S2 Balances](https://docs.stripe.com/financial-connections/balances?locale=en-GB)
- [S3 Transactions](https://plaid.com/docs/transactions/transactions-data/)
- [S4 Transfer](https://plaid.com/docs/transfer/creating-transfers/)
- [S5 Data v3](https://docs.truelayer.com/docs/enable-your-users-to-connect-their-bank-account)
- [v1 comparison](https://docs.truelayer.com/docs/data-api-basics)

AI-assisted architecture, not banking/payment/financial advice or regulatory certification.
