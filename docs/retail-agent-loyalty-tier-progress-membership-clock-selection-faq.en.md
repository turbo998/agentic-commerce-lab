# Loyalty agents: a new-year progress reset is not the same as VIP membership expiry

[中文](retail-agent-loyalty-tier-progress-membership-clock-selection-faq.md) · [Shift catalog](research/2026-12-31-commercial-agent-selection-index.en.md) · [Study](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/architecture.en.svg)

> Retrieved 2027-01-01 BJT, 2026-12-31 shift. `synthetic`; no points, tier, program configuration, reward, checkout or payment was operated. KPIs/latency: `null / not_measured`.

## 1. Executive selection conclusions

**Business scenario**: A shopper asks a loyalty agent why redeemed points or the new year did not remove VIP status—or why a new purchase has not upgraded it. The agent must separate **spendable balance, qualifying activity, qualification window and held membership period**.

- **Smile** points-based progress uses earned points, not current balance. Redemption/expiry/manual removal do not lower that progress. Calendar-year rules use **UTC**, not the store timezone, and a newly earned tier lasts through the following calendar year.[1]
- **LoyaltyLion** separates qualification mode from rolling/calendar/lifetime duration. Refund behavior depends on settings and tier history; manually placed higher tiers have separate protections.[3]
- **Yotpo's rebuilt Loyalty Tiers** has a specific program cohort, store/threshold scope and refund re-evaluation rules. Do not mix it with the legacy VIP guide or assume “lifetime” is identical across vendors.[4]

Choose the existing program's actual rule engine, not a model's inferred tier from wallet balance. An account representative's access must be scoped to the correct store/program/customer; eligibility explanation does not authorize reward grants or changing program-wide thresholds.

**Qualification/update**: Smile VIP is Growth/Plus/Enterprise. LoyaltyLion tiers are Advanced/Plus or Classic add-on; its guide was updated **September 11, 2026** and documents a **June 16, 2026** refund-setting cohort. Yotpo's current guide lists Premium/Enterprise and the rebuilt-program onboarding/migration boundary.[1][3][4] No January 1 same-day release or production tier calculation was verified.

## 2. Business and architect Q&A

### Q1: Can the agent infer VIP from points balance or reset it at BJT midnight?

No. Smile's points milestone uses qualifying earned points; redeeming or expiring points does not undo progress. Manual additions count, while manual removals do not reduce it. A wallet correction is therefore not a neutral substitute for a tier correction.[1]

Calendar-year **progress** resets at January 1 UTC. That boundary is **08:00 BJT**, not 00:00 BJT. A customer who reached a tier during 2026 retains it for the rest of 2026 and all of 2027, while requalification activity for a later period is tracked separately.[1] Do not force early demotion during this shift's first BJT hours.

The cited Yotpo/LoyaltyLion pages do not establish the same UTC basis. Keep their exact tenant/date basis unverified until documented for the deployment; do not copy Smile's clock across vendors.

### Q2: Why can two customers with similar purchases progress differently?

Read feature type, membership and actual qualifying events. In Smile points-based mode, delayed order points do not qualify until released; in spend-based mode, qualifying order status contributes without that points delay. The cited spend calculation includes shipping/tax and its own discount handling—not an arbitrary subtotal.[1]

Participation matters too. Smile's Shopify configuration can include guests by default; guests need an online account/login to redeem through the relevant account experience. BigCommerce permits store-account customers only, and the Shopify online participation setting does not govern POS.[5] An order record alone does not establish one universal loyalty-membership rule.

LoyaltyLion supports spend, points-earned or order-count qualification, independent from duration. Rolling memberships use the customer's own membership clock; current redeemable balance does not fall as an earned-history tier metric simply because points were spent.[3]

Yotpo's current program scopes spend/order counts to each store, while shared earned points can contribute across participating stores. Its handling of partial versus full refunds also differs for purchase counts.[4] Do not use a group-wide wallet or another store's spend as universal proof of tier eligibility.

### Q3: Should the agent adjust points, move the tier, or change global settings?

First explain the real state and escalate only a genuine correction. Smile program-setting changes after activation require deactivation/change/reactivation and recalculate placements. That is not a one-customer repair.[2]

Refund exceptions must be read accurately: LoyaltyLion's refund-triggered lower-tier setting is on by default for tiers created after **June 16, 2026**; earlier configurations need verification. Manual higher-tier placement is protected from automatic refund/cancellation downgrades.[3]

Yotpo's current **Lifetime** can still downgrade due to refunds, unlike the cited Smile lifetime no-downgrade description. Yotpo re-evaluates against the refund date's relevant window, and current manual assignment has separate duration, reward and irreversibility restrictions.[1][4] A shared word is not a shared contract.

If a merchant approves a correction, bind the exact native action, customer, period and reward consequences. Tier entry can have rewards; read the actual tier and reward result separately. Do not mint points just to force a rank, switch program eligibility, reduce a cash refund, or claim a loyalty update means purchase/payment completion.

## 3. Decision and eligibility architecture

```mermaid
flowchart TD
    A[Loyalty Agent asked about new-year VIP] --> B[Bind store program customer and participation]
    B --> C[Read milestone mode progress window and held tier expiry]
    C --> D{Reason for apparent mismatch}
    D -->|Redeemed points| E[Earned progress differs from spendable balance]
    D -->|Calendar boundary| F[Verify actual provider clock and membership term]
    D -->|New purchase/refund| G[Check qualifying status pending points and cohort settings]
    E --> H[Explain authoritative current tier]
    F --> H
    G --> H
    H --> I{Genuine correction approved}
    I -->|No| J[No points or program mutation]
    I -->|Yes| K[Exact native correction then tier/reward readback]
```

```mermaid
flowchart LR
    U[Shopper or support staff] --> A[Loyalty agent]
    A --> C[Control plane<br/>Store Program Customer Merchant approval]
    C --> S[Smile<br/>Earned milestones UTC calendar and participation]
    C --> L[LoyaltyLion<br/>Qualification Duration Refund-setting cohort]
    C --> Y[Yotpo current program<br/>Store thresholds and refund re-evaluation]
    S --> E[Eligibility data plane<br/>Qualifying events Window Held tier]
    L --> E
    Y --> E
    E --> W[Spendable wallet kept separate]
    E --> R[Actual tier benefits and reward records]
    R --> P[Native checkout eligibility and payment separate]
```

```mermaid
sequenceDiagram
    participant U as Shopper
    participant A as Loyalty agent
    participant L as Native loyalty program
    participant M as Merchant owner
    U->>A: Why did VIP not change?
    A->>L: Read scoped membership rules events and actual expiry
    L-->>A: Balance qualifying progress and held tier separately
    A-->>U: Explain clock pending activity and retained membership
    A->>M: Escalate only an actual mismatch
    M-->>A: Approve exact limited correction or no change
    A->>L: Supported authorized action only if approved
    A->>L: Read actual tier and any entry reward
    A-->>U: Verified loyalty result, no assumed order/payment
```

## 4. Platform/path selection matrix

| Path | Fit / integration effort | Risk and reliability | Ecosystem / ownership | Fee and TCO units |
|---|---|---|---|---|
| Smile native milestones | Existing supported Smile VIP store | UTC calendar, earned-versus-balance and participation distinctions | Growth/Plus/Enterprise; Shopify/BigCommerce participation differs | Contract, scoped activity reads, tier/reward exception work |
| LoyaltyLion tiers | Spend/points/orders with separate durations | Rolling membership, refund-setting cohort and manual protection | Advanced/Plus or Classic add-on; conditional tiers Shopify-specific | Plan/add-on, rule/cohort review and correction operation |
| Yotpo rebuilt Loyalty Tiers | Supported current-program stores | Legacy/current distinction; store-scoped spend; refund-based downgrade | Premium/Enterprise and onboarding/migration qualification | Contract, multi-store mapping, event/tier/reward reconciliation |
| Agent over existing program | Explain eligibility before changing anything | Team owns customer/rule binding and exact correction approval | Native loyalty and commerce remain authoritative | Model, rule retrieval, case state and customer-service exceptions |

No uniform `official_list_price`, measured repeat-purchase lift or tier-processing SLA was verified. Plan inclusion is not a measured operating cost.

## 5. Measurement plan and visual study

Planned cases: redeemed balance, earned progress, pending points, BJT versus UTC new year, membership retained into next year, different-store spend, guest participation, refund-setting cohorts and approved tier/reward correction.

| Measure | Value | Evidence class |
|---|---|---|
| Correct balance/progress/held-tier explanation | `null` | `not_measured` |
| Authorized corrections, unintended rewards and P95 | `null` | `not_measured` |
| Universal per-VIP-case charge | Unverified | Not `official_list_price` |
| Clock/qualification cases and budgets | Architectural | `synthetic` |

`C_loyalty = model/explanation + scoped rule/event reads + merchant exception review + native correction + tier/reward reconciliation`. Do not count issued points as retained revenue.

[Interactive H5](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/study.en.html) · [SVG](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/architecture.en.svg) · [Seven cards](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/index.en.html).

## 6. Commercial launch checklist

- [ ] Bind store/program/customer and actual participation eligibility.
- [ ] Keep wallet, earned progress, window and membership expiry separate.
- [ ] Use Smile's documented UTC year, not BJT midnight.
- [ ] Do not assume another provider uses the same timezone.
- [ ] Verify actual held tier rather than demote on progress reset.
- [ ] Read pending versus qualifying activity and milestone type.
- [ ] Preserve multi-store spend/points distinctions.
- [ ] Verify current versus legacy Yotpo program.
- [ ] Inspect refund-setting cohort and manual-tier protections.
- [ ] Do not change global program settings for one case.
- [ ] Approve exact native correction and reward consequences.
- [ ] Read tier/reward and checkout/payment as separate outcomes.

### Official evidence

1. [Smile earned milestones, lifetime/calendar terms and UTC](https://help.smile.io/en/articles/4036321-understand-vip-tier-milestones)
2. [Smile VIP configuration and placement recalculation](https://help.smile.io/en/articles/4036300-configure-vip-settings.md)
3. [LoyaltyLion tiers, September 11 guide and June 16 cohort](https://help.loyaltylion.com/articles/building-tiers-how-they-work)
4. [Yotpo current Loyalty Tiers, cohort/store/refund rules](https://support.yotpo.com/docs/create-loyalty-tiers-program)
5. [Smile participation across guests, platforms and POS](https://help.smile.io/en/articles/4536631-configure-program-participation.md)

AI-assisted synthesis. No real customer's tier was calculated or changed; loyalty operations and commerce owners must confirm deployed rules and consumer commitments.
