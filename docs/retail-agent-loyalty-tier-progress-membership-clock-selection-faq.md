# 会员 Agent：跨年进度归零，不等于 VIP 会籍立即到期

[English](retail-agent-loyalty-tier-progress-membership-clock-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/study.html) · [SVG](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未改积分、tier、program、reward、checkout 或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：顾客问兑换积分/跨年后为何还保有 VIP，或新订单为何未升级。Agent 要分清**可花余额、合格活动、资格统计窗、已持有会籍期**。

- **Smile** points-based progress 看 earned，不是当前余额；兑换/到期/手动扣分不降低该进度。Calendar year 用 **UTC** 而非店铺时区，新获得 tier 保留至下一年结束。[1]
- **LoyaltyLion** qualification mode 与 rolling/calendar/lifetime 分开；refund 受配置及历史 cohort 影响，manual higher tier 有保护。[3]
- **Yotpo rebuilt Loyalty Tiers** 有明确 program cohort、store/threshold 范围和 refund 重评规则；不混 legacy，也不假设 lifetime 跨平台同义。[4]

应选现有 rule engine，不让模型按钱包猜 tier；客服连接限定 store/program/customer，解释资格不授权发奖或改全局阈值。

**资格/动态**：Smile VIP 为 Growth/Plus/Enterprise；LoyaltyLion Advanced/Plus 或 Classic add-on，指南更新 **2026-09-11**、有 **2026-06-16** refund-setting cohort；Yotpo 当前指南列 Premium/Enterprise 及 onboarding/migration 边界。[1][3][4] 未核验 1 月 1 日同日发布或生产计算。

## 2. 业务与架构师问答

### Q1：按当前余额算 VIP，或 BJT 零点强制归零行吗？

不行。Smile 看 qualifying earned points，兑换/积分到期不撤销 progress；manual additions 计入，manual removals 不减少。因此改 wallet 不等于中性的 tier correction。[1]

Calendar-year **progress** 于 January 1 UTC 重置，对应 **BJT 08:00**，不是 00:00。2026 年获得的 tier 保留至 2026 剩余及整个 2027，未来续资格活动另算。[1] 本班 BJT 凌晨不能提前强制降级。

引用的 Yotpo/LoyaltyLion 页没建立同样 UTC 基准；其部署精确时钟未证实就保留 unknown，不抄 Smile 时区。

### Q2：购买差不多，两位顾客为何进度不同？

先看类型、参与资格和实际 qualifying events。Smile points-based 的 delayed order points 要 released 才算，spend-based 则按 qualifying order status，没有这类 points delay；所引金额含 shipping/tax 及自身 discount 处理，不是随意 subtotal。[1]

参与也不同：Smile Shopify 可默认包括 guest，但相关账户体验兑积分需 online account/login；BigCommerce 仅 store-account customers，Shopify online participation 不管 POS。[5] 有订单不证明通用 loyalty membership。

LoyaltyLion 的 spend、points-earned、order-count 与 duration 独立；rolling 会籍按各自 clock。顾客花分，不会把历史 earned 指标当当前余额扣下去。[3]

Yotpo 当前 program 的 spend/order count 分店统计，shared earned points 可在参与店之间影响 points-based qualification；partial/full refunds 对 purchase count 也不同。[4] 不能拿集团钱包或另一店消费当一律有效 tier 证据。

### Q3：Agent 应加减分、移动 tier，还是改全局规则？

先解释真实状态，仅确有错误再审批纠正。Smile 激活后改 program 要 deactivate/change/reactivate，会重算客户 placements，不是单客修复。[2]

Refund exceptions 要读准确：LoyaltyLion **2026-06-16 后创建的 tiers** 默认开 refund recalculation 降级，早期配置需核；manual higher tier 不会因自动 refund/cancellation 降级。[3]

Yotpo 当前 **Lifetime** 仍可因 refund 降级，不同于所引 Smile lifetime 不降描述；Yotpo 以退款日的相关窗口重评，manual assignment 另有 period、reward 和不可逆限制。[1][4] 同词不等于同合同。

真要纠正，商户批准准确 native action/customer/period/reward 后果；entry 可发 reward，tier 与奖品各自读回。不为强行升 rank 造积分、不改 participation、不扣现金退款，也不把 loyalty update 当下单/收款。

## 3. 决策与资格架构

```mermaid
flowchart TD
    A[会员 Agent 收到跨年 VIP 问题] --> B[绑定 store program customer participation]
    B --> C[读 milestone progress window 与 held-tier expiry]
    C --> D{表面不一致原因}
    D -->|积分兑换| E[Earned progress 不等于可花余额]
    D -->|年界| F[核平台真实 clock 和 membership term]
    D -->|新订单退款| G[核 qualifying status pending 与 cohort]
    E --> H[解释权威当前 tier]
    F --> H
    G --> H
    H --> I{真错误且获批}
    I -->|否| J[不改积分或全局 program]
    I -->|是| K[准确 native correction 后读 tier/reward]
```

```mermaid
flowchart LR
    U[顾客或客服人员] --> A[会员 Agent]
    A --> C[控制面<br/>Store Program Customer Merchant approval]
    C --> S[Smile<br/>Earned milestones UTC calendar participation]
    C --> L[LoyaltyLion<br/>Qualification Duration Refund-setting cohort]
    C --> Y[Yotpo 当前 program<br/>Store thresholds 与退款重评]
    S --> E[资格数据面<br/>Qualifying events Window Held tier]
    L --> E
    Y --> E
    E --> W[可花钱包独立]
    E --> R[真实 tier benefits/reward records]
    R --> P[Native checkout eligibility/payment 另核]
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as 会员 Agent
    participant L as Native loyalty
    participant M as 商户 owner
    U->>A: 为什么 VIP 没变化
    A->>L: 读范围内 membership rules events expiry
    L-->>A: Balance progress held-tier 分开
    A-->>U: 解释时钟 待生效活动 保留会籍
    A->>M: 仅真实不一致才上报
    M-->>A: 批准有限纠正或不变
    A->>L: 仅获批的支持 native action
    A->>L: 回读 tier 与 entry reward
    A-->>U: 已核会员结果，不冒充订单付款
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Smile native milestones | 现有支持 VIP 店铺 | UTC、earned/balance、participation 差异 | Growth/Plus/Enterprise；Shopify/BigCommerce 有别 | 合同、活动读取、tier/reward 异常 |
| LoyaltyLion tiers | Spend/points/orders 与独立 duration | Rolling、refund cohort、manual 保护 | Advanced/Plus 或 Classic add-on；conditional Shopify-specific | 套餐、rule/cohort、纠正运营 |
| Yotpo rebuilt Loyalty Tiers | 符合当前 program 店铺 | Legacy/current、分店 spend、refund downgrade | Premium/Enterprise、onboarding/migration | 合同、多店映射、event/tier/reward 对账 |
| 现有 program 上的 Agent | 先解释资格而非任意修改 | 团队负责 customer/rule 绑定和纠正批准 | Native loyalty/commerce 各权威 | 模型、规则读取、case 与客服异常 |

未核验通用 `official_list_price`、复购提升或 tier-processing SLA；套餐资格不是实测运行成本。

## 5. 指标计划与可视化学习

计划案例：redeemed balance、earned progress、pending、BJT/UTC 跨年、会籍保留下一年、其他店消费、guest、refund cohort、获批 tier/reward correction。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确余额/进度/会籍解释 | `null` | `not_measured` |
| 获准纠正、意外发奖、P95 | `null` | `not_measured` |
| 通用每 VIP case 费用 | 未核验 | 不是 `official_list_price` |
| 时钟/资格案例与预算 | 架构示意 | `synthetic` |

`C_loyalty = 模型解释 + 范围内 rule/event 读取 + 商户例外审核 + native correction + tier/reward 对账`。发出积分不是留存收入。

[交互 H5](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/study.html) · [SVG](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/loyalty-tier-progress-membership-clock/index.html)。

## 6. 商业上线检查表

- [ ] 绑定 store/program/customer 与真实 participation。
- [ ] Wallet、earned progress、window、membership expiry 分开。
- [ ] Smile 用文档 UTC，不用 BJT 零点。
- [ ] 不将另一平台时区当相同。
- [ ] 读 held tier，不因 progress reset 强制降级。
- [ ] 核 pending/qualifying activity 和 milestone type。
- [ ] 保留多店 spend/points 范围差异。
- [ ] 核 Yotpo 当前/legacy program。
- [ ] 核 refund cohort 与 manual-tier protection。
- [ ] 不为单客改全局 program。
- [ ] 批准确纠正与发奖后果。
- [ ] Tier/reward 与 checkout/payment 分别回执。

### 官方证据

1. [Smile earned milestones、lifetime/calendar 与 UTC](https://help.smile.io/en/articles/4036321-understand-vip-tier-milestones)
2. [Smile VIP 配置与重算](https://help.smile.io/en/articles/4036300-configure-vip-settings.md)
3. [LoyaltyLion 9 月 11 日指南/6 月 16 日 cohort](https://help.loyaltylion.com/articles/building-tiers-how-they-work)
4. [Yotpo 当前 Loyalty Tiers cohort/store/refund](https://support.yotpo.com/docs/create-loyalty-tiers-program)
5. [Smile guest/platform/POS participation](https://help.smile.io/en/articles/4536631-configure-program-participation.md)

AI 辅助综合，未真实计算或修改客户 tier；loyalty operations 与 commerce owner 须核部署规则和顾客承诺。
