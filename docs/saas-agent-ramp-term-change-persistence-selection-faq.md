# 阶梯合同 Agent：改 term，不会自动移动 ramp dates，也不等于报价已保存

[English](saas-agent-ramp-term-change-persistence-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/study.html) · [SVG](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未改 context、quote/order、term、ramp、发票或付款。KPI/时延：`null / not_measured`。

## 1. 执行选型结论

**业务场景**：客户希望延长/延后 ramped SaaS deal，同时保留商定价量节奏。Term header 或返回 context 变化，不证明商业时间线已真正生效。

- **Salesforce Create/Update Ramp Deal** 返回更新 **context**，指南要求随后以该 context ID 调 Place Sales Transaction 才应用变化。[1][2]
- **Place Sales Transaction** 先 commit quote header，再处理 configuration/pricing/components；后续失败**不会**回滚 header。有 quote ID 仍可能内容不完整。[3]
- **Zuora** 明确改 subscription term **不自动更新 Ramp Interval start/end**；延长期教程还独立更新 ramp 加新区间。[4][5]

应选支持的 lifecycle、批准每个受影响 interval，再对账实际保存条款。本题是**变更与持久化**，不是通用 ramp 定价、SSP 或首年开票。

**版本/资格**：Salesforce 示例 v68.0，ramp 从 62.0、Place 从 63.0 available；这是 API availability，不是发布日期或 org license 证明。Zuora 需 Orders/Ramps access 和相应设置。[1][2][3][4][6] 未核验 1 月 1 日同日发布或真实 term extension。

## 2. 业务与架构师问答

### Q1：Draft sale 与现有合同都能用同一个 ramp update 吗？

不能。Salesforce Update 支持 quantity/discount，且描述 trial/custom segment 的 date change 用于**initial sale、assetization 前**；不是随意移动已签年度 segment 的通用权利。[2]

Line-ramp API 只针对 line，group ramp 走 Place 的 `groupRampActions`。[1][2] 先识别 quote/order/asset 生命周期及 line/group 模型。

Place 还明确不支持**创建** amendment/renewal/cancellation quote/order，需用相应 native operations 作为入口。[3] 所引 initial-sale 流程没建立全部现有合同 amendment 路径；所需组合未核实就保留 unknown，交 revenue owner。

客户及获准 deal desk 应批准具体日期、数量、折扣、trial 和未来义务，而非一句延长合同。Salesperson API permission 不代替重大条款接受。

### Q2：Ramp API 成功并返回 context，报价就完整了吗？

尚未。Create/Update 都要求用返回 context ID 走 Place。[1][2] Context output 与已保存 quote 内容是不同证据。

保存本身也非通用 all-or-nothing：header 先提交，之后价格/配置/组件失败不回滚。恢复前读原记录及 lines/groups，不能因为第一次响应不完整就新建另一张 quote。[3]

Salesforce 还要求**同一 transaction** 的 Place 请求逐个发，不同 transaction 可并发；两个 Agent 改同 deal 需有序更新并重核批准，不是独立重叠 save。[3]

向客户发送/接受前，核实际保存 intervals、pricing/configuration 和商业文档；API 可估税，或示例 skip tax，都不证明完整应付总额。

### Q3：Zuora term 延长，会自动补新增 ramp period 吗？

不会。指南说明改 term 不自动改 interval dates；官方教程延长 term 后还更新 ramp，加新 interval。[4][5] 批准必须明确旧区间固定、移动还是新增、价格如何，不能从 end date 推断。

核 Orders/Ramps access、设置；引用 Ramps 限 12 intervals/50 rate plan charges。CPQ X 另有设置与限制，不可与 Salesforce line/group 等同。[4][6]

Metrics 又是另一边界：带 account-level discounts 可建 order，但**不生成 Ramp Metrics**；这些 discount 不支持所引 preview/ramp-metric operations。缺 metrics 不是零合同价值，也不证明 order 失败。[4]

实际 subscription term、ramp dates/charges、accepted commercial version、billing 分别对账。Ramp 已保存不证明开票/付款，延长 term 也不授权无限改未来 seats/price。

## 3. 决策与合同变更架构

```mermaid
flowchart TD
    A[Agent 被要求延长或延后 ramp deal] --> B[读取 quote asset term intervals 批准]
    B --> C{Lifecycle 和 native model}
    C -->|Salesforce initial line ramp| D[支持的 context update 后必要 persistence]
    C -->|Salesforce group 或 existing asset| E[核 group/amendment 路径，不泛用 line]
    C -->|Zuora Orders ramp| F[Term 与明确 interval changes]
    D --> G[批准准确商业时间线]
    E --> G
    F --> G
    G --> H[获准有序 native change]
    H --> I[读真实 header lines groups intervals]
    I --> J{匹配批准范围}
    J -->|否或部分| K[对账原记录，不重复建 quote]
    J -->|是| L[文档 billing payment 分别回执]
```

```mermaid
flowchart LR
    U[客户与 deal desk] --> A[Revenue Agent 提案]
    A --> C[控制面<br/>Customer Deal Version Lifecycle Interval批准]
    C --> S[Salesforce<br/>Line/group context 后支持的持久化]
    C --> Z[Zuora Orders<br/>Term change 加明确 ramp intervals]
    S --> R[真实 quote/order 数据面<br/>Header Components Pricing Intervals]
    Z --> R
    R --> V[商业时间线与文档核验]
    V --> B[Billing invoice operations]
    B --> P[真实付款与应收]
    R --> E[原记录部分状态恢复]
    E --> A
```

```mermaid
sequenceDiagram
    participant U as 客户
    participant A as Revenue Agent
    participant H as Deal desk
    participant P as Native quote/billing
    U->>A: 延长 term 并保留商定 ramp
    A->>P: 读 lifecycle 和所有受影响 intervals
    A->>H: 准确日期价量和支持路径
    H-->>A: 批准明确商业版本
    A->>P: Context update 或 native term/interval
    P-->>A: Context 或可能部分保存
    A->>P: 必要时获准 persistence
    A->>P: 回读原 header components intervals
    P-->>A: 真实保存时间线与例外
    A-->>U: 确认生效范围，不冒充开票付款
    A-->>H: 部分状态恢复或最终证据
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Salesforce initial-sale line ramp | 支持的 draft quantity/discount/trial/custom-date | Context 不是保存，lifecycle/date 限制 | Revenue Management 能力与 org/API 资格 | 合同、context/pricing、有序保存及组件读回 |
| Salesforce group/现有合同路径 | Native group 或相应 amendment 入口 | 不等同 line；generic place 不创建 amendment | 核实际 group/asset workflow，否则 unknown | 功能合同、生命周期集成、人工例外 |
| Zuora Orders/Ramps | 明确 term/interval 变更 | Term 不自动移日期；限额；discount metrics 可缺 | Orders/Ramps 开启，CPQ X 另配 | 合同、区间/order、billing/metric 对账 |
| 受控 Revenue Agent adapter | 现有跨系统 deal desk | 团队负责版本批准绑定和部分状态恢复 | Native CRM/billing 各权威 | 模型、状态、有序变更、quote-billing 异常 |

未核验通用 `official_list_price`、准确率或报价加速；按 deal/affected interval 预算，不只 chat。

## 5. 指标计划与可视化学习

计划案例：assetization 前后日期变化、line/group 错配、context 未保存、header 成功 lines 失败、并发修改、term 延长但 interval 未变、超限、account-discount order 无 metrics。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 批准与实际商业时间线一致 | `null` | `not_measured` |
| 部分状态恢复、重复 quote、P95 | `null` | `not_measured` |
| 通用每 ramp change 单价 | 未核验 | 不是 `official_list_price` |
| Deal-change 案例与预算 | 架构示意 | `synthetic` |

`C_change = 模型建议 + lifecycle/批准 + context/pricing + 有序持久化 + interval/billing 对账`。缺商业 metrics 仍 unknown，不补零。

[交互 H5](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/study.html) · [SVG](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/ramp-term-change-persistence/index.html)。

## 6. 商业上线检查表

- [ ] 绑定 customer/deal/version 与 initial/existing-asset。
- [ ] 批准明确 interval/date/quantity/discount。
- [ ] Salesforce line/group 路径分开。
- [ ] 尊重 initial-sale 日期变更范围。
- [ ] 用正确 amendment/renewal 入口，不支持组合保留 unknown。
- [ ] 返回 context 后走必需支持的 persistence。
- [ ] 同一 transaction 有序修改。
- [ ] Header/components 部分失败恢复原记录。
- [ ] Zuora term/interval 分开读取。
- [ ] 核 Ramps 资格设置与真实限额。
- [ ] 保留缺 metrics 与 discount preview 限制。
- [ ] 商业文档、invoice、payment 分别核验。

### 官方证据

1. [Salesforce Create Ramp：context 与 line/group](https://developer.salesforce.com/docs/revenue/revenue-management/guide/connect-resources-create-ramp-deal.md)
2. [Salesforce Update Ramp：lifecycle/date 条件](https://developer.salesforce.com/docs/revenue/revenue-management/guide/connect-resources-update-ramp-deal.md)
3. [Salesforce Place：串行和部分持久化](https://developer.salesforce.com/docs/revenue/revenue-management/guide/connect-resources-place-sales-transaction.md)
4. [Zuora Ramps：日期不自动改、限额及 metrics 缺失](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/ramps-and-ramp-metrics/overview-of-ramps-and-ramp-metrics)
5. [Zuora term extension 明确更新 ramp](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/ramps-and-ramp-metrics/terms-and-conditions-of-ramp-deals-changes)
6. [Zuora CPQ X 前提与创建限制](https://docs.zuora.com/en/zuora-cpq/manage-subscriptions/advanced-cpq-x-functionalities/ramp-deals-in-cpq-x/create-ramp-deals)

AI 辅助综合，未独立复现真实合同变更/财务计算；RevOps 和 billing owners 须批准实际 lifecycle support。
