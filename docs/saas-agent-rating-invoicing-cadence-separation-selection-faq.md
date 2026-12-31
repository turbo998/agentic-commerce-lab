# SaaS 计费 Agent：每月开票，不一定要重置年度用量阶梯

[English](saas-agent-rating-invoicing-cadence-separation-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未改 price、subscription、cadence、threshold、credit 或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：客户成功 Agent 被要求每月出账、同时保留年度用量阶梯。获批变更要分清**rating window、开票节奏、收款**，不能把 annual 简单改成 monthly。

- **Orb cumulative invoicing** 明确较长价格评估周期与较短 invoice cadence 分开，但为**有限客户 beta**，需 account team 启用。[1]
- **Orb threshold invoicing** 按 usage-based 金额触发，不是日历，不替代固定月度 cumulative 开票。[2]
- **Stripe Billing thresholds** 默认到 billing period 结束才重置 tiers；改 `reset_billing_cycle_anchor` 会改变这一行为，不是消息通知偏好。[3]

准确合同和资格满足时选 native cumulative；threshold 用来提前开应收，不伪装成月度日程。开票频率不能推导月度可退订、现金退款或已付状态。

**资格**：Orb cumulative 是 limited beta；所引 Orb/Stripe 标准指南不证明具体合同包含。Stripe 为既有 Billing subscription threshold/API v1，不代表所有新 billing 产品同义。未核验 1 月 1 日同日发布或真实 rate calculation。

## 2. 业务与架构师问答

### Q1：Orb cumulative 到底保留了什么？

Price-level `billing_cycle_configuration` 决定 pricing window，`invoicing_cycle_configuration` 决定较短出账节奏。较长周期持续累计，每票是当前 cumulative rated amount **减去之前已开票**。[1]

**已开票不是已付款**。旧票未收的应收仍独立存在，不能把未付票从 cash outstanding 中扣掉后告诉客户债务消失。

`usage_breakdown` 的 quantity/service dates 是逐 invoice period，不是每行重复 year-to-date。对外同步也传 incremental period amount，不重复全年累计金额。[1] 把累计数每月写入 ERP invoice 会重复义务。

此 pricing window 本身也不建立合同 minimum commitment 或取消权，实际商业合同应与 price 配置并存。

### Q2：能直接开 threshold invoicing 代替吗？

仅客户批准这种不同结果时。Orb threshold 是正货币金额，按单 subscription 的 usage-based lines 评估，fixed fees 不触发，不同 subscription 分别看；后台评估可能生成超过精确 threshold 的票。[2]

Threshold invoice 是 billing period 重叠 **prefix**，不是互不相交用量段。平台减之前已票金额（`partially_invoiced_amount`），不是每张票重启 tiers；period-level discount/minimum 不在每次 threshold 重送。[2]

Threshold 绕过 reporting grace，未摄取用量可进后续 threshold/parent。Stripe 所引规则不同：late meter event 时间落在已创建 threshold invoice 覆盖段，不加入该票或之后票。[2][3] 不跨平台照搬 cutoff。

这些设置都不是 runtime spending cap，也不授权买更多 credits。本题是 **rating/invoice cadence**，不是预付钱包或准入闸。

### Q3：Stripe threshold 改动会怎样影响价格与 credit？

默认 anchor 不改，threshold invoices 之间保持 tiers；明确选择 reached-threshold reset anchor 时，会像自然 rollover 重置价格期/tiers。[3] 客户要提早收账，不一定批准丢掉累计阶梯进度。

Graduated 逐档单位分别算；volume 将达到的 rate 应用全部 quantity。Descending volume 下，更多用量可降低当前期 cumulative rated total。[3][4]

Stripe 为此组合文档化 negative lines、previously billed offsets；该示例期末多开差额转 customer balance，不自动现金退款或 merchant payout。[3]

绑定真实 customer/subscription、price model、period、已票金额和请求。Finance/customer 批准应覆盖真实周期/threshold 效果；实际票增量、credit、未收应收、付款分别对账。

## 3. 决策与计费时钟架构

```mermaid
flowchart TD
    A[Agent 被要求月票保留年度 tiers] --> B[读取合同 price window 和 invoice/payment]
    B --> C{想要哪种出账触发}
    C -->|日历且短于 rating window| D[符合 limited-beta 的 Orb cumulative]
    C -->|累计货币阈值| E[Orb 或 Stripe threshold]
    C -->|仅付款计划| F[另核支持的应收流程]
    D --> G[批准 rating window cadence 与真实条款]
    E --> G
    F --> G
    G --> H[获准 native configuration]
    H --> I[读真实增量票与 prior-invoiced offsets]
    I --> J[Credit 旧债 现金分别对账]
```

```mermaid
flowchart LR
    U[客户与 finance] --> A[计费 Agent 提案]
    A --> C[控制面<br/>Customer Subscription Contract Price Cadence批准]
    C --> O[Orb cumulative beta<br/>长 rating cycle 短 invoice cycle]
    C --> T[Orb threshold<br/>Usage-based monetary trigger]
    C --> S[Stripe Billing threshold<br/>Anchor 和 tier reset]
    O --> R[Rating 数据面<br/>Cumulative charges 与 prior invoiced]
    T --> R
    S --> R
    R --> I[真实 incremental invoice records]
    I --> E[ERP/accounting period mappings]
    I --> P[独立 collection/receivables]
    P --> V[商业对账]
```

```mermaid
sequenceDiagram
    participant U as 客户
    participant A as 计费 Agent
    participant F as Finance owner
    participant B as Native billing
    participant P as Collection
    U->>A: 每月开票保留年度 tiers
    A->>B: 读 price period cadence invoices 资格
    A->>F: 建议模型及准确 reset/cutoff 效果
    F-->>A: 与客户批准或保留原合同
    A->>B: 仅支持且获准配置
    B-->>A: 配置，不是已付票
    A->>B: 读真实票 periods quantities offsets
    A->>P: 另读付款与剩余应收
    A-->>U: 当前增量账款和真实未付/已付
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Orb cumulative invoicing | 长价格窗、固定较短出账 | Limited beta、逐期导出、prior-invoiced 扣除 | 账户资格、price-level 双周期 | 合同、累计 rating、周期票、ERP |
| Orb threshold invoicing | 按货币触发提前 usage invoice | 重叠 prefix、迟摄取、adjustments | 单 subscription，非单 price/credit burndown | 合同、票数、用量 offsets 对账 |
| Stripe Billing thresholds | 既有 metered Billing debt/usage 出账 | Anchor reset、tier model、严格迟报 cutoff | 实际 subscription/API/合同 | Billing/collection 合同、票、credits、异常 |
| 保留 rating 加独立收款计划 | 只需获批付款安排 | 本身不改定价，也非同款 cumulative invoice | 另核支持 receivables 路径 | Finance 审核、票、allocation/collection、客服 |

未核验通用 `official_list_price`、节省或手续费下降；即使总合同价格保留，票数增多仍影响操作/收款。

## 5. 指标计划与可视化学习

计划案例：年度 tiers/月票、beta 未启用、threshold 当 calendar、旧票未付、累计数重复导出、anchor 变、volume negative adjustment、迟用量、期末对账。

| 指标 | 值 | 证据类型 |
|---|---|---|
| Rating window/cadence/增量票正确性 | `null` | `not_measured` |
| 重复开票、应收恢复、P95 | `null` | `not_measured` |
| 通用 cadence-change 单价 | 未核验 | 不是 `official_list_price` |
| 计费时钟案例与预算 | 架构示意 | `synthetic` |

`C_cadence = 模型建议 + 合同/财务批准 + native rating/invoice + 增量导出 + credit/collection 对账`。厂商算例价格不是已核客户账单或 list price。

[交互 H5](../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/study.html) · [SVG](../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/rating-invoicing-cadence-separation/index.html)。

## 6. 商业上线检查表

- [ ] 绑定 customer/subscription、合同、真实 tier model。
- [ ] 分 rating window、invoice cadence、collection schedule。
- [ ] 核 Orb cumulative limited-beta 资格。
- [ ] 不静默拿 threshold 替代日历 cadence。
- [ ] 保留获批 tier window 和 anchor 行为。
- [ ] Already invoiced 不改称 already paid。
- [ ] 导出逐期 quantity/amount，不重复累计数。
- [ ] 保留 threshold 重叠 prefix/previous offsets。
- [ ] 用平台真实 late-event cutoff。
- [ ] 解释 graduated/volume 与负调整。
- [ ] Customer balance credit 不冒充现金退款。
- [ ] 票、credit、旧债、现金分别回读。

### 官方证据

1. [Orb cumulative beta、双周期和导出](https://docs.withorb.com/invoicing/cumulative-invoicing)
2. [Orb threshold、prefix 与 prior invoicing](https://docs.withorb.com/invoicing/threshold-invoicing)
3. [Stripe threshold、anchor、tier 和 cutoff](https://docs.stripe.com/billing/subscriptions/usage-based/thresholds)
4. [Stripe volume 与 graduated pricing](https://docs.stripe.com/subscriptions/pricing-models/tiered-pricing?locale=en-GB)

AI 辅助综合，未真实 rating、导出或收款；billing/finance owners 须核部署合同与资格。
