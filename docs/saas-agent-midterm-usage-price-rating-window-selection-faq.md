# SaaS 扩容 Agent：“从今天升级”并没有定义历史用量如何计价

[English](saas-agent-midterm-usage-price-rating-window-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/study.html) · [SVG](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/architecture.svg)

> 来源检索：2026-12-31–2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未修改订阅、用量、发票、权限或收款。商业指标均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：客户成功 Agent 在周期中途建议增加席位或套餐用量。顾客接受前，要说清改变的是**未来服务、已消耗但未开票用量、额度授予、新发票还是产品权限**。

具体厂商差异：

- **Stripe flexible billing** 按用量**报告时**有效价格计费；classic 模式的价格切换行为不同，不能静默迁移模式。[1]
- **Chargebee UBB** 的中途 metered addon 改价，将新价用于**当前整个周期未开票超额用量**，包括此前用量；这不同于切换 prepaid plan 及按时间归属额度。[2]
- **Paddle usage beta** 的 meter `rate` 更改从修改时点向后适用，不重新计算已记录用量；但 rate 是用量到余额单位的换算，**不是超额发票的货币单价**。Beta 并不对 overage 收费。[3]

因此，“升级”不是足够精确的工具操作或客户批准。应复用已签约计费系统，以受控建议明确货币和额度影响。

**资格与动态**：Paddle usage 为 **early access (beta)**，sandbox 可用，live 需 waitlist，top-up 还需账号级开启。Chargebee manual-metered 与 automated-metered 迁移路径不同。[3][4] 未核验到 12 月 31 日或 1 月 1 日同日发布，不把当前文档、版本/模式要求当新上线公告。

## 2. 业务与架构师问答

### Q1：新的用量单价，一定只影响未来吗？

不是。Chargebee UBB 场景明确警告：周期中途修改 postpaid metered item 价格，会用新价重算本周期未开票用量。Prepaid plan 改价采用另一套按比例收费/credit 规则，单纯改价不重置额度 grant period。[2]

Agent 选 API 前应分类：改 metered 货币价、换 prepaid plan、改数量、覆盖 included quota，还是加 top-up。不能因为这些都能让仪表盘额度变大，就随意替换操作。

Stripe flexible 模式保留按报告时有效价归属的用量；其 classic 示例只计入切换当前价之后报告的用量。[1] 应保留真实发生/报告时间和价格/订阅项关联，不能假设厂商使用同一种时间定义，更不能操纵用量上报去兑现先前不准确承诺。

### Q2：额度变大，等于旧 overage 消失，或者席位已经付费了吗？

不普遍成立。Chargebee 区分 plan switch 与 included-entitlement 变化：换计划示例中，新 grant 覆盖新窗口，用真实 usage timestamp 归属回填用量；直接 entitlement override 则从当前 term 起点生效，不生成发票或 credit note。[2] 让利批准前必须说明差异。

Paddle top-up **不清除**已记录 overage，而是供新用量扣减。Beta 中 remaining 不为负，但后续用量仍记 overage；Paddle 既不阻止继续服务，也不收取该超额费，访问决策归应用。[3]

用量额度与 billing quantity 都不证明具名许可席位已经分配或实际开通；产品 entitlement 服务应读取真正已应用的获准变更，再按合同同步租户/席位访问。

### Q3：把升级做成“付款后生效”，就能保证收入和权限都不泄漏吗？

不能做无条件保证。Stripe pending-update invoice 可能含未结算 metered usage；指南说明在支付前过期时，这些用量会被丢弃，后续发票无法再计费。删除 metered price 还会触发额外用量忽略行为，并存在 flexible 模式限定例外。[5] 安全升级设计不仅要防止提前开权限，也要核验用量收入敞口。

Pending update、pending invoice item、paid invoice 和已应用订阅改变是不同状态；Stripe 还规定 applied-change 确认与 paused-subscription resume 的支付门例外。[5] 不能简化为“发票 paid 就开升级权限”。

将已认证租户管理员/顾客批准绑定到订阅项、操作类型、有效/报告窗口、已有未开票用量、额度影响、应付金额/币种及目标权限。追溯让利、核销或新增收款还需财务权限。Agent 提建议，计费与产品适配器执行窄范围操作；结果不明时先对账原订阅、发票和 grant，再重试变更或扣费。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[客户要求周期中途升级] --> B{实际商业操作}
    B -->|货币单价| C[核验计价窗口与历史未开票用量]
    B -->|计划或数量| D[核验额度 proration 和当前项目范围]
    B -->|Quota override| E[核验追溯额度与让利权限]
    B -->|Top-up| F[核验新增用量 grant 和支付]
    C --> G[解释历史用量及未来义务]
    D --> G
    E --> G
    F --> G
    G --> H[客户及有权财务批准]
    H --> I[执行支持变更并分别对账计费权限]
```

```mermaid
flowchart LR
    U[租户管理员与 CSM] --> A[Agent 扩容建议]
    A --> C[控制面<br/>操作 计价窗口 未开票敞口 Quota 批准]
    C --> S[Stripe<br/>模式 报告时价格 Pending update]
    C --> B[Chargebee UBB<br/>周期追溯改价或 grant 变更]
    C --> P[Paddle usage beta<br/>单位扣减与 top-up grant]
    S --> L[数据面<br/>用量事实 Grants 计价额 发票 支付]
    B --> L
    P --> L
    L --> E[合同约束产品权限与许可席位]
    L --> R[财务对账与客户解释]
    E --> R
    R --> C
```

```mermaid
sequenceDiagram
    participant U as 有权客户
    participant A as CSM Agent
    participant C as 商业控制
    participant B as 计费提供方
    participant E as 产品权限
    U->>A: 从今天升级
    A->>C: 结构化操作建议
    C->>B: 读取模式 项目 未开票用量 grants 发票
    B-->>C: 当前计价与额度事实
    C-->>U: 历史用量影响 未来价格 额度与收款
    U->>C: 批准具体支持操作
    C->>C: 检查财务让利与收款权限
    C->>B: 执行原有界操作
    C->>B: 重读已应用变更 发票 grant
    C->>E: 仅同步合同允许的已应用权限
    E-->>C: 实际开通证据
    C-->>U: 分别解释计费 额度 支付和权限
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Stripe flexible Billing | 既有 Stripe 用量体系；保留价格归属与模式 | 报告时价格；pending expiry 可能影响用量；不能迁回 classic | Billing/Payments，加自有权限与用量事实账本 | Billing/处理合同、事件/计价运维、对账和异常 |
| Stripe classic 存量 | 合适时保留已验证行为 | 切价语义不同，不能假设 flexible 的用量保留 | 显式模式/版本；迁移需复核 | 原运营加迁移评估，不假定免费等价 |
| Chargebee UBB | Prepaid 计划加 postpaid overage 与明确 grants | Metered 改价可追溯未开票整期；quota override 与换计划不同 | Live enablement/metered 迁移前提；计费和额度配置 | 合同 Billing/UBB、用量处理、support-enabled 功能及财务复核 |
| Paddle usage early access | 预付额度与获准 beta top-up | 不收 beta overage、不自动阻止服务、不支持 prorated plan change；meter rate 非货币价 | Sandbox/live waitlist 和账号开关；应用执行访问控制 | 平台/交易合同、余额/事件集成和人工 |
| CSM Agent 加受控计费/产品适配器 | 跨系统商业解释 | 团队负责租户范围、操作分类、批准与未知结果恢复 | 不向模型暴露广权计费秘密 | 模型、适配器/状态/观测、产品同步和运营 |

未核验统一 `official_list_price`；厂商教程套餐金额是示例，不是平台当前费用或给此客户的报价。

## 5. 指标计划与可视化学习

计划案例：变更前未开票 overage；相同措辞对应改价或 quota override；延迟真实用量归属；升级未支付过期；Paddle 耗尽后 top-up；计费已生效但产品开通失败。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 追溯改价意外 / 可计费用量丢失 | `null` | `not_measured` |
| 已收扩容收入、留存、P95 | `null` | `not_measured` |
| 统一每变更厂商费 | 未核验 | 不是 `official_list_price` |
| 案例与运维预算 | 架构示意 | `synthetic` |

`C_change = 模型/建议 + 提供方/计价集成 + 用量/grant 对账 + 产品同步 + 获准异常`。已售席位、已给 quota、已计 overage、发票和已收现金分开统计；升级被接受不是已实现收入。

[交互 H5](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/study.html) · [SVG](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/metered-upgrade-rating-window/index.html)。合成控制不授权真实 quota、发票、扣费或席位分配。

## 6. 商业上线检查表

- [ ] 区分改价、计划/数量、quota override 和 top-up。
- [ ] 读取实际厂商、billing mode、租户/顾客和项目范围。
- [ ] 保留真实用量发生/报告时间和价格归属。
- [ ] 解释哪些已消耗未开票用量将重算或被额度抵消。
- [ ] 区分货币单价与 Paddle 单位扣减 rate。
- [ ] 核验 Chargebee grant 窗口和追溯 override 影响。
- [ ] 计入 Stripe pending expiry/删除项目的用量敞口。
- [ ] 核验 beta/live/合同和迁移条件，不静默改模式。
- [ ] 不承诺 Paddle beta 超额收款或自动运行时阻断。
- [ ] 取得客户与相关财务明确批准。
- [ ] 分别核验已应用计费、grants、发票/支付与产品开通。
- [ ] 重试变更或收款前对账原结果。

### 官方证据

1. [Stripe classic/flexible 行为比较](https://docs.stripe.com/billing/subscriptions/billing-mode/compare)
2. [Chargebee UBB 周期中途变更场景](https://www.chargebee.com/docs/billing/2.0/usage-based-billing/mid-term-subscription-changes-ubb)
3. [Paddle usage 与 early-access 边界](https://developer.paddle.com/build/usage-based-billing/)
4. [Chargebee UBB 开启/迁移 FAQ](https://www.chargebee.com/docs/billing/2.0/usage-based-billing/usage-based-billing-faqs)
5. [Stripe pending updates，尤其 metered items](https://docs.stripe.com/billing/subscriptions/pending-updates)

AI 辅助综合，未运行用量计价测试或商业 API。Chargebee 页面有示意算例，本文未将示例价格或不一致示例日期当合同规则。须财务、计费与产品权限负责人复核。
