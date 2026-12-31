# Gift-service agents: recipient return rights do not transfer the purchaser's card or the entire order

[中文](retail-gift-recipient-return-benefit-authority-selection-faq.md) · [Shift catalog](research/2026-12-31-commerce-peer-index.en.md)

> Reviewed 2027-01-01 BJT in the 2026-12-31 shift. Post-holiday fashion/accessory/home returns. `synthetic`, outcomes `not_measured`; no actual orders, returns, gift cards or refunds.

## 📌 Executive selection

**Choose the merchant's supported gift program before adding agent translation or delegated service.** Purchaser, recipient, return initiator and beneficiary differ. A receipt/claim covers corresponding goods/quantities and outcomes, not purchaser data or payment credentials.

Loop recipients choose store credit/exchange, not original-payment refunds. Without original details, inquiry goes to merchant review, not instant refund. Gift Receipts can partition one order among multiple recipients; one receipt is not whole-order authority.[S1]

**Store credit is not one ledger type.** Loop automation creates Shopify gift cards without a new product order. Amazon.com's recipient path describes Amazon.com Gift Card refunds after receipt, no instant refund/direct exchange. Amazon evidence here is official indexed text; the full page returned503, so recheck current site/exceptions before production.[S2][S3]

## 🎯 Q&A: convenient recipient service without unauthorized cash or purchaser exposure

### Q1: Can the agent fill a buyer email and operate the whole order?

No. Use approved gift receipt/claim or merchant verification, not guessed purchaser details, broad order searches or profile rewriting. Loop's missing-details form awaits manual merchant action; confirmation means inquiry received only.[S1]

Bind merchant, original line/quantity, claim, actor, recipient contact/exchange destination and allowed outcomes. Authorized merchant delegation does not turn support into unlimited original-buyer financial authority.

### Q2: Does “refund” mean cash, account credit or gift card?

Clarify. Loop recipient rights do not authorize original-payment refunds or a new bank payout to approximate the requested outcome. Genuine original refunds and separate compensation need their own policy/authority.

Loop credit automation issues/emails a gift card. Missing email does not mean missing issuance: inspect the original return/asset and resend an existing approved benefit rather than issue another. Order notes alone do not prove current value/status/beneficiary; reconcile the native asset.[S2]

### Q3: May an out-of-stock exchange silently become credit, with guaranteed purchaser secrecy?

No universal guarantee. Loop's Automated Out of Stock can default gift flows to credit; without it, requests go to Needs Review. Disclose alternatives and preserve the recipient's conditions.[S1]

Current Loop documentation says gift returns are incompatible with Shopify native exchange because original-purchaser notifications cannot be prevented. Do not promise secrecy or assume one email switch bypasses that limitation. Choose an approved compatible flow or human handling, not silent global merchant changes.[S1]

## 🧭 Roles, outcome selection and benefit receipts

[Interactive cases](../reports/2026-12-31-commerce-peer/study.html#gift-recipient-return) · [Text-labeled architecture SVG](../reports/2026-12-31-commerce-peer/gift-recipient-return/architecture.svg)

```mermaid
flowchart TD
    A["Gift return/exchange request"] --> B["Merchant/channel, scoped claim and line quantities"]
    B --> C{"Supported program?"}
    C -->|Eligible Loop gift flow| L["Recipient credit/exchange; missing details → review"]
    C -->|Amazon.com consumer gift return| M["Current native self-service/policy; no invented public execution API"]
    C -->|Unsupported/privacy/compatibility conflict| H["Owned merchant CX handoff"]
    L --> D["Confirm asset/outcome, recipient/destination and notices"]
    M --> D
    D --> R["Policy-specific return/review → native benefit and order verification"]
```

```mermaid
flowchart LR
    P["Original purchaser/transaction"] --> O["Line quantities/refundable policy"]
    G["Recipient / current actor"] --> C["Control plane: claim scope and permitted outcomes"]
    O --> C
    C --> R["Native gift-return program"]
    R --> I["Logistics/merchant processing"]
    I --> B["Gift card/credit or exchange benefit"]
    B --> N["Correct beneficiary, delivery/redemption state"]
    R --> L["One return/benefit ledger"]
    N --> L
```

```mermaid
sequenceDiagram
    participant G as Recipient
    participant A as Service agent / control
    participant M as Merchant / native program
    G->>A: Gift, scoped item and preferred outcome
    A->>M: Authorized claim/review; necessary lines/policy only
    M-->>A: Outcomes, compatibility and notice constraints
    A-->>G: Specific credit asset or exchange, not generic cash
    G->>A: Confirm outcome and allowed alternatives
    A->>M: Authorized submission or human handoff, no buyer rewrite
    M-->>A: Return/processing and native benefit reference
    A->>M: Verify asset/order, amount/beneficiary and notification
    A-->>G: Actual state; inspect before duplicate issuance
```

Processing order depends on merchant policy; no universal instant issuance or logistics milestone is implied.

## 📊 Platform/execution matrix

| Path | Fit/access | Recipient outcome/authority | Integration/TCO/limits |
|---|---|---|---|
| Loop gift program + governed agent | Configured owned merchant, translation/delegated service | Receipt subset, credit/exchange, no recipient original-payment refund | Review, inventory/notices, gift-card reconciliation; feature availability is not zero cost [S1][S2] |
| Amazon.com consumer flow | Native self-service/human handoff by current site/exceptions | Indexed rule: recipient gift-card refund after receipt, no instant/direct exchange; not globalized | No execution API verified; Business Ordering API is not a consumer-return substitute; full policy fetch failed [S3] |
| Original purchaser refund | Actual buyer/merchant-authorized original refund | Financial rights do not transfer with gift claim | Reconcile existing gift benefits/quantities to prevent double payment |
| Human merchant CX | Missing evidence, compatibility/privacy or price complexity | Scoped claim/policy/outcome only, no owner escalation | Measure labor/resolution; inquiry receipt is not issuance |

Loop and Klaviyo notifications can duplicate inquiry emails when both enabled. Duplicate emails do not establish two returns/credits.[S1]

## 🧪 Experience, retention and cost

Measure correct-role/outcome completion, wrong cash, duplicate credit, misdirected notices, OOS complaints and review. Credit face value is not automatically retained revenue; redemption, liabilities, returns/shipping and service costs remain.

`C = platform terms + claim verification + logistics/processing + exchange stock/price differences + credit reconciliation + notices + human exceptions`. Use native refundable bases for discounts/tax/shipping and separate goodwill.

| Item | Status/provenance |
|---|---|
| Completion/retention, P95, erroneous/duplicate issuance and actual cost | not_measured / JSON null |
| Loop rights, compatibility and asset representation | Official full text, not configured |
| Amazon.com rules | Official indexed excerpts; full page503, current locale/exceptions unverified |
| Numeric official_list_price | Unverified; credit value is not an API fee |

[Seven cards](../reports/2026-12-31-commerce-peer/gift-recipient-return/index.en.html) plan subset receipts, missing-details inquiries, outcome rights, OOS alternatives, native-exchange notices and duplicate emails. No actual gift/account/money operations.

**Capability watch**: current program/compatibility verified; Loop body says Edited without a proven first-release date. Retrieval dates do not establish a same-day launch/popularity or developer API availability.

## 🛠️ Production checklist

- [ ] Separate actor, buyer, claim, recipient/beneficiary and original line quantities.
- [ ] Use authorized verification, not guessed buyer details or whole-order access.
- [ ] Clarify credit/exchange/refund rather than arbitrary cash interpretation.
- [ ] Preserve receipt subsets and prevent competing claims for the same quantity.
- [ ] Approve price differences/alternatives/new payment separately; no inherited purchaser card.
- [ ] Verify gift/native-exchange compatibility and notification/privacy limits.
- [ ] Evidence inquiry/label/logistics/processing/issuance/delivery/redemption separately.
- [ ] Inspect original return/asset before another card/refund after missing/duplicate emails.
- [ ] Protect gift-card codes/links as value credentials outside model/public logs.
- [ ] Reconcile original refunds and benefits; cancellations/recovery/compensation separately authorized.
- [ ] Recheck current site/item/time policy; uncertainty goes to review, not false success.

### Official sources

- [S1 · Loop gift rights, receipts, OOS and notification/compatibility](https://help.loopreturns.com/en/articles/1911041)
- [S2 · Loop automation using Shopify Gift Card API](https://help.loopreturns.com/en/articles/1910081)
- [S3 · Amazon.com official indexed policy; full fetch503](https://www.amazon.com/gp/help/customer/display.html?nodeId=T2Rh6odB3yl9wtTRnf)

Original AI-assisted study, not returns, issuance, refunds or privacy guarantees.
