# SaaS 挽留 Agent：带日期的单订阅赠送，不等于整客户促销

[English](saas-agent-scheduled-feature-concession-scope-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未改赠送、产品、订阅、排程、访问或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：挽留 Agent 只为**一项订阅**建议临时 premium reporting，不能把有限批准变成永久 item-price override，或覆盖该客户其他订阅的 promotion。

- **Chargebee** 支持 **non-metered** subscription-level dated override；item-price 是另一层，**没有 start/expiry dates**。[1][2][3]
- **Stigg promotional entitlements** 属于 customer，计算指南明确影响该客户**所有订阅**；指定客户不等于指定单订阅。[4][5]
- **Recurly** 所引指南是 recurring plan/item **grantors**，未建立等价的日期化单客赠送；定义/关联更新立即体现在后续 API，不能当范围受限的挽留优惠。[6]

合同只允许单订阅/固定期时选对应 native dated override；整客户 promotion 要批准更广范围。新 paid addon、trial、discount 都是另一商业操作，不能随手替代。

**资格/动态**：当前 Recurly 文档更新于 **2026-06-09**，明确 Starter/Pro 不含 Entitlements，需核合同。Chargebee/Stigg 也需核 site/product 能力，不假设全套餐包含。未核验 1 月 1 日同日发布或生产行为。

本题是**赠送范围、日期与优先级**，不是已付续费后恢复、Stripe summary、tenant-seat-RBAC 或 feature-flag 排障。

## 2. 业务与架构师问答

### Q1：Chargebee 哪种 override 真有到期时间？

**Non-metered** whole-subscription override 可永久/限期，并支持 scheduled start/end。Draft feature 不可 scheduled，start 须早于 expiry 且不能相同。[1][3]

Item-price override 可定制某订阅内 plan/addon 值，但**无 start/expiry**；metered included usage 走相关 subscription item-price，而不是 whole-subscription scheduled override。[2][3]

因此不能写到任意叫 override 的对象就承诺“临时”。审批前必须绑定 native layer、具体 subscription、feature kind 与实际 period。

所引 Chargebee UI 修改 schedule 要移除重建，没有证明通用 atomic edit。保留旧/新排程，按真实支持操作获得批准，不能承诺无中断替换。[3]

### Q2：到期后，是恢复 Agent 当初记下的 catalog 值吗？

有其他当前 override 时不是。Chargebee active non-metered subscription override 优先于 item-price；移除前者后，已有的**最新 item-price override**生效，而不是旧 global catalog default。[2]

如果赠送期间 account manager 又重新谈了底层合同，Agent 应承诺移除指定临时赠送，不把后续商业权利覆盖成历史快照。

Chargebee 说明 non-metered entitlement 本身不影响 invoices，应用执行访问另计。[1] 赠送权不等于折扣、收款、退款或取消订阅权。

到期读取目标 schedule/override 及结果 level；不能盲写零、全局删 feature，或为结束单个优惠取消整个订阅。

### Q3：同一个赠送 adapter 能直接用于 Stigg/Recurly 吗？

不能，作用范围和业务效果需翻译。Stigg 支持 customer 的 preset/custom period 或 lifetime promotion，以及客户可见设置；计算指南说影响所有该客户订阅，并在相关来源中取较慷慨 entitlement。[4][5] 低值 promotion 不能作为 restrictive cap。

若只批一项订阅，未核到真实 scoped model 或明确扩大批准前，不应发 customer-wide promotion；也不应为躲过范围限制另造客户身份。

Recurly 把 entitlement 关联 recurring Plan/Item grantors；当前指南定义/关联改动立即生效，删除也立即永久，且明确 Starter/Pro 排除。[6] 它没有在引用模型中建立等价的 private dated promotion；需评审支持的商业设计，不发明日期字段，不用删 entitlement 模拟一个赠送到期。

读取真实 native concession 回执/期间，再核获批 benefit 与到期。客服对话顺利或 API accepted，不证明续费、收款或全部合同义务已改变。

## 3. 决策与赠送架构

```mermaid
flowchart TD
    A[Agent 建议临时功能优惠] --> B[绑定单订阅 feature period approver]
    B --> C{Native grant model}
    C -->|Chargebee non-metered| D[带日期 subscription override]
    C -->|Chargebee item-price| E[无日期，不是同一临时操作]
    C -->|Stigg promotion| F[整客户范围需更广批准]
    C -->|Recurly grantor| G[目录关联不是文档化私有日期赠送]
    D --> H[批准准确范围与真实支持排程动作]
    E --> H
    F --> H
    G --> H
    H --> I[获准有限变更与 native receipt]
    I --> J[到期仅移除目标赠送，再读当前 level]
```

```mermaid
flowchart LR
    U[客户与挽留人员] --> A[赠送提案]
    A --> C[控制面<br/>Customer Subscription Feature Period Approval]
    C --> B[Chargebee<br/>Non-metered schedule 与底层 overrides]
    C --> S[Stigg<br/>Customer promotion 与 generous calculation]
    C --> R[Recurly<br/>Plan 或 Item grantor 设计]
    B --> D[赠送数据面<br/>准确 native change 和有效期]
    S --> D
    R --> D
    D --> P[获批 feature benefit]
    D --> E[目标到期及当前 level 回读]
    E --> L[商业优惠审计]
    P --> L
```

```mermaid
sequenceDiagram
    participant U as 客户
    participant A as 挽留 Agent
    participant H as 商业 owner
    participant B as Native concession system
    U->>A: 仅此订阅临时 reporting
    A->>B: 读取 feature kind 范围和 override 层
    A->>H: 准确 native target 起止与剩余权利
    H-->>A: 有限操作或明确更广批准
    A->>B: 仅支持且获准的赠送
    B-->>A: 真实 override/promotion 和日期
    A-->>U: 确认范围，不冒充续费付款
    A->>B: 到期读目标优惠及当前底层 level
    B-->>A: 剩余有效 benefit
    A-->>H: 到期回执与未决商业异常
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Chargebee non-metered subscription override | 单订阅带日期功能优惠 | Feature 状态、schedule 重建、最新底层值 | 获批 subscription 范围、实际 site 能力 | 合同、批准/排程、生效期与到期审核 |
| Chargebee item-price override | 订阅单项值/计量 included usage | 无日期，不等于 timed whole-subscription benefit | Item-price/subscription 配置 | 配置、重算、异常运营 |
| Stigg customer promotion | 限期或 lifetime 整客户 benefit | 所有订阅范围；generous rule 不是限制器 | 专门权益服务，不替代 billing ledger | 合同、scope 批准、promotion/expiry |
| Recurly recurring grantors | 产品/plan 派生 feature packaging | 引用模型非 private dated override；删除立即 | 当前套餐资格和获批 recurring-product 设计 | 合同、目录变更、支持的赠送设计 |

未核验通用 `official_list_price`、挽留提升或 expiry SLA；预算算真实赠送运营，不只模型消息。

## 5. 指标计划与可视化学习

计划案例：non-metered 排程；把 item-price 误当带日期；Draft feature；schedule 重建；底层合同值变化；多订阅只批一项；误选 lifetime；到期但不取消订阅。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 准确 subscription/customer 范围与日期 | `null` | `not_measured` |
| 到期/底层 level 正确率、P95 | `null` | `not_measured` |
| 通用每次赠送费用 | 未核验 | 不是 `official_list_price` |
| Offer/schedule 案例与预算 | 架构示意 | `synthetic` |

`C_concession = 模型建议 + 范围批准 + native schedule/promotion + 到期审核 + 异常恢复`。未测续费提升或已付款后的访问恢复。

[交互 H5](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/scheduled-feature-concession-scope/index.html)。

## 6. 商业上线检查表

- [ ] 提案前绑定 customer 与 intended subscription。
- [ ] 批准确 feature kind、native layer、period 与 expiry。
- [ ] Chargebee non-metered schedule 与 item-price 分开。
- [ ] 核 feature 资格及日期有效性。
- [ ] Schedule removal/recreation 按真实操作处理。
- [ ] 记录当前底层 override，不只 catalog default。
- [ ] 到期仅移除获批赠送并重读当前 level。
- [ ] 不为结束单个优惠取消整个 subscription。
- [ ] 核 Stigg 全订阅范围和 lifetime 选项。
- [ ] Promotion 不冒充未经核验的 restrictive cap。
- [ ] 核 Recurly plan/grantor，不编 private date 字段。
- [ ] 赠送、改价、续费、付款、退款权分开。

### 官方证据

1. [Chargebee non-metered subscription entitlements](https://www.chargebee.com/docs/billing/2.0/entitlements/subscription-entitlements)
2. [Chargebee item-price 优先级与无日期](https://www.chargebee.com/docs/billing/2.0/entitlements/item-price-entitlements-overrides)
3. [Chargebee 日期限制和排程重建](https://www.chargebee.com/docs/billing/2.0/entitlements/scheduling-entitlements-overrides)
4. [Stigg customer promotion、custom period/lifetime](https://docs.stigg.io/documentation/managing-customers-and-subscriptions/customers/managing-customers-promotional-entitlements.md)
5. [Stigg 计算及全订阅范围](https://docs.stigg.io/documentation/managing-customers-and-subscriptions/entitlements/entitlement-calculation)
6. [Recurly 当前 grantor 模型与套餐资格](https://docs.recurly.com/recurly-subscriptions/docs/entitlements)

AI 辅助综合，未真实赠送、到期或续费；product/commercial owners 须核验部署合同与范围。
