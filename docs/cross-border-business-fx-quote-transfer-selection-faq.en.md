# Cross-border business payments: FX quotes, recipient net and transfer authority

**Language**: English | [中文](cross-border-business-fx-quote-transfer-selection-faq.md)  
**Night**: 2026-12-20 → 2026-12-21 BJT · Round28  
[Catalog](research/2026-12-20-commercial-agent-selection-index.en.md) · [Cards](../reports/2026-12-20-commerce-selection/fx-transfer/index.en.html)  
**Evidence**: Official capabilities + synthetic rates/amounts; quotes/FX/receipts/TCO `not_measured`.

## ① 📌 Conclusions

**Guaranteed rate is not two guaranteed amounts or bank credit.** Constrain payer total and supplier net with fees/expiry.

- Wise display quotes cannot create transfers; use authenticated objects/recipients/options/expiry.[S1]
- Air FX Quotes guarantee requested-period rates but notional amounts can be indicative; conversion/wallet/transfer differ.[S2][S3]
- Connect cross-border has region/agreement conditions, not arbitrary global supplier transfer.[S4]
- Control services approve both currencies/fee side/recipient version.

**Capability watch**: Air actual payer/net fields can remain tentative during approval until scheduled. Wise distinguishes marketing/transfer quotes and sent from bank credit.[S1][S3][S5]

## ② 🎯 Q&A

### Q1: Target90EUR/budget100USD/rate.9: enough?

Not necessarily. Synthetic fee2 deducted within100 leaves98×.9=88.20—not a universal vendor formula or actual quote.

Use provider payer total/net. Air default fees go to payer; beneficiary fees change net, and one amount side determines the other.[S3] Target90 does not authorize source-cap overrun.

### Q2: Does rate lock permit arbitrary changes after approval?

No. Air quote notionals/fixed side can change at conversion; rate guarantee is not both original amounts.[S2]

Wise guide describes30-minute authenticated quotes, but actual quote/rate expiry/options/funding rules are authoritative, not sample dates or universal TTLs.[S1] Changes need updated actual amounts and scope, not display-to-transfer stitching.

### Q3: Is sent/payout paid reconciled?

Keep provider semantics. Wise sent is normal-flow terminal, not guaranteed bank credit, and can return.[S5] Wallet conversion is not recipient transfer.[S2][S3]

Connect paid/pending/transit are its own states, not other providers' guarantees.[S4][S6] Reconcile originals/net/returns/ERP; unknown money does not justify a second transfer.

## ③ 🧭 Architecture

Choose funds model/net target.

```mermaid
flowchart TD
    A["Cross-border business payment"] --> B{"Model"}
    B -->|Fixed send/receive| C["Wise auth quote/recipient"]
    B -->|FX/supplier transfer| D["Air amounts/fee side"]
    B -->|Connected balance| E["Eligible Connect payout"]
    C --> F["Payer cap/net/expiry"]
    D --> F
    E --> F
    F --> G["Approval/idempotency/reconciliation"]
```

Quotes, conversion, transfers and receipts differ.

```mermaid
flowchart LR
    C["Contract/net target"] --> Q["Quote/fees/payin"]
    R["Verified recipient/version"] --> Q
    Q --> A["Payer/recipient approval"]
    A --> F["FX/conversion"]
    F --> T["Transfer/payout"]
    T --> B["Actual bank/network state"]
    B --> E["Returns/refunds/ERP"]
```

Both currency constraints matter.

```mermaid
sequenceDiagram
    participant Agent
    participant Quote
    participant Finance
    participant Pay
    participant ERP
    Agent->>Quote: Recipient/source cap/target net/fees
    Quote-->>Agent: Executable object/amounts/expiry
    Agent->>Finance: Complete proposal
    Finance-->>Pay: Bounded approval
    Pay->>Pay: Expiry/amounts/recipient/original state
    alt Invalid/unknown
        Pay-->>Agent: No execution; requote/human
    else Valid
        Pay->>Quote: Bounded conversion/transfer
        Quote-->>Pay: Actual status
        Pay->>ERP: Original funds/net reconciliation
    end
```

## ④ 📊 Matrix

| Path | Fit | Integration | Boundary | TCO |
|---|---|---|---|---|
| Wise | Supported sender/recipient | Auth quote/options/recipient/status | Display not executable; sent not credit guarantee | Actual fees/tax/FX/operations |
| Air FX | Commercial rate locking | Quotes/conversions/funding | Rate not notionals; wallet not receipt | Validity pricing/conversion |
| Air Transfers | Supplier payments | Schema/fee side/approval | Payer/net; tentative approval amounts | Transfer/FX/review/returns |
| Connect | Eligible platform settlement | Regions/agreement/balance | Not all-country self-serve; own statuses | Regional payouts/FX |
| Custom | Multi-ERP/providers | Two-currency caps/quotes/ledger | Arithmetic not actual quote/authority | Models/tools/DB/recovery |

All actual costs unmeasured. No invented cheapest/fastest rank or double-added included fees.

## ⑤ 🧪 Synthetic net/cost

Budget100USD, within-budget fee2USD, synthetic.9EUR/USD yields88.20, short1.80 of90. Not market rates/list prices.

```text
Illustration net = (100-2)*.9 =88.20
Actual execution uses provider payer/net/fee responsibility
Separate source debit/target credit/FX/ERP liability
TCO = platform/FX/transfer/tax + operations/review + evidenced recovery
```

[Cards](../reports/2026-12-20-commerce-selection/fx-transfer/index.en.html) have no live FX/transfer/p95 tests; estimates are not receipt.

## ⑥ 🛠️ Checklist

- [ ] Payer cap/recipient net explicit.
- [ ] Auth executable quote, not display.
- [ ] Recipient/version/current checks.
- [ ] Fees/tax/payin/net auditable.
- [ ] No double-added included fees.
- [ ] Rate/amount/funding/expiry distinct.
- [ ] Reapprove changed/tentative amounts.
- [ ] Conversion not recipient receipt.
- [ ] Preserve provider status semantics.
- [ ] Original transfers/returns/ERP.
- [ ] No duplicate unknown-money transfers.
- [ ] Synthetic versus unmeasured clear.

**Official sources, retrieved December21,2026 BJT**

- [S1 Wise](https://docs.wise.com/guides/product/send-money/quotes).
- [S2 Air quotes](https://www.airwallex.com/docs/transactional-fx/get-started/choose-your-fx-solution/quotes).
- [S3 Transfers](https://www.airwallex.com/docs/payouts/transfers/create-a-transfer).
- [S4 Connect](https://docs.stripe.com/connect/connect-cross-border-payouts?locale=en-GB).
- [S5 Wise states](https://docs.wise.com/guides/product/send-money/tracking/transfer-statuses), indexed.
- [S6 Payouts](https://docs.stripe.com/connect/manage-connected-account-payouts?locale=en-GB).

AI-assisted architecture, not financial advice/live rates/payment guarantees. Verify terms/fees.
