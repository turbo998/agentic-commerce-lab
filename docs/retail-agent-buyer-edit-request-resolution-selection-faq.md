# 零售取消 Agent：把顾客请求标为已解决，不会自动移除订单商品

[English](retail-agent-buyer-edit-request-resolution-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/study.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/architecture.svg)

> 检索：2027-01-01 BJT，归属 2026-12-31 班次。`synthetic`，未执行顾客/订单/仓库/退款操作。商业结果与时延均为 `null / not_measured`。

## 1. 执行选型结论

**业务决策**：买家让 Agent 从混合订单中移除一件尚未履约商品。客服请求、商户决定、实际订单数量、仓库指令与退款必须分开。

Shopify **2026-10** 的决定性边界：`requestedOrderEditResolve` 只把请求改为 **RESOLVED**，**不修改订单或行项目**。实际 `orderEditCommit` 若移除全部请求数量，已经会解决该请求。手动 resolve 适用于商户用其他方式处理完，不是执行取消的捷径。[1][2]

- **Shopify 顾客原生请求**：用 `orderRequestEdit` 及请求生命周期记录意图，不能承诺商品已移除。[3]
- **Shopify 商户后端**：执行获准真实编辑，独立协调履约，再读实际数量和请求状态。[1][2]
- **Salesforce Order Management**：取消 preview/submit 语义及 allocation 资格不同，不能把 Resolve 与 Submit cancellation 当同一动作。[4][5]
- **Gorgias 等客服 Agent**：已连接的 Cancel order，不自动等于逐行请求/部分取消；必须核验真实动作和商户后端。[6]

**有日期的动态**：Shopify **2026-10-01** 公告为 `2026-10` 引入请求资源、顾客/Admin APIs 和三个生命周期 webhooks，并对照 `2026-07` 没有 API 可见请求记录的旧路径。[2] 这是已核验既往动态，不是 1 月 1 日新发布。

## 2. 业务与架构师问答

### Q1：顾客批准了什么，API 又真正做了什么？

买方请求绑定原订单、待移除行和数量。Customer Account mutation 成功建立 **REQUESTED**，仍待商户解决或拒绝。[3] 固定版本 reference 列出 `customer_write_pre_authenticated`，并要求 `customer_write_orders` 或对查询订单的 pre-authentication。应保留真实获准订单上下文；可选 email 参数不是身份凭据。

重试可用可选 `@idempotent`：相同 key/参数返回原请求，同 key 改参数返回错误。它只保护请求创建，不保护之后每个仓库编辑或退款。订单不可用、可编辑数量变化时按文档处理，不让模型猜新身份。[3]

商户 resolve 需要 `write_orders` 和员工 `edit_orders` 权限。关闭请求前，人工/服务必须确认实际已如何处理；只有 REQUESTED 请求可手动 resolve。[1]

### Q2：REQUESTED 会自动停仓吗？RESOLVED 等于每件都被移除了？

两者都不能假设。公告说应用可利用请求可见性暂停履约，而 hold 是另一个有自己授权与回执的动作。[2][7] 必须明确 WMS/3PL 接口；请求若在配货或发货后到达，应转商户复核，不是假装包裹已拦住。

保留请求数量、真实移除数量、原订单/履约引用。商户可能用另一种流程处理，因此 RESOLVED 本身不证明某次行编辑、仓库确认或资金结果。`orderEditCommit` 或人工处理后重读实际订单。[1]

在适用商业与运营结果明确前，Agent 应说“已申请移除”。Webhook 或客服票据更新成功，不是完整订单快照，也不是现金退款回执。

### Q3：为什么通用 cancel 适配器不能只返回一个布尔值？

Salesforce 文档中的 Cancel Items 针对**未 allocated、未 fulfilled** 项目，创建 change order 并更新数量/总额；指南描述已 capture 的多余资金会退款，但不产生 credit memo。这与仅关闭 Shopify 请求完全不同。[4]

Salesforce Preview 不执行取消；`changeBalances` 符号与 change-order 相反，`totalExcessFundsAmount`/`totalRefundableAmount` 又覆盖**整个 order summary**，不只本次取消。[5] Agent 不能把显示的整单金额作为这件商品的退款再付一次。

使用提供方 preview 和提交，绑定同一顾客/商户批准范围。Gorgias 文档说明已连接应用会真实修改，条件/顾客确认可配置，而默认 playground 可模拟成功但不执行。[6] 应在获准测试环境验证后端真实操作，不能把模拟聊天成功当取消正确。

## 3. 决策与交易架构

```mermaid
flowchart TD
    A[顾客要求移除一件未履约商品] --> B{操作路径}
    B -->|Shopify 顾客| C[创建买方编辑请求]
    C --> D[商户校验当前可编辑数量]
    D --> E[真实订单编辑或其他获准处理]
    E --> F[读取订单数量和请求状态]
    B -->|Salesforce OM| G[核验 allocation 并预览取消]
    G --> H[批准并提交原生取消]
    B -->|客服动作| I[核验具体部分或整单动作]
    I --> D
    F --> J[独立仓库与财务回执]
    H --> J
```

```mermaid
flowchart LR
    U[顾客] --> A[Agent 解释有界移除]
    A --> C[控制面<br/>订单 行 数量 身份 同意 商户权限]
    C --> S[Shopify<br/>请求生命周期与真实编辑分开]
    C --> F[Salesforce OM<br/>预览与取消提交]
    C --> G[Gorgias<br/>已核验连接应用动作]
    G --> S
    S --> O[数据面<br/>实际订单行与数量]
    F --> O
    O --> W[仓库或 3PL 确认]
    O --> P[退款或支付调整证据]
    W --> R[范围内完成账本]
    P --> R
    R --> C
```

```mermaid
sequenceDiagram
    participant U as 顾客
    participant A as Agent
    participant C as 商户控制
    participant O as 订单平台
    participant W as 仓库
    participant P as 财务记录
    U->>A: 移除选定未履约一件
    A->>C: 准确订单行 数量和同意
    C->>O: 支持时创建范围内请求
    O-->>C: REQUESTED 和请求 ID
    C->>W: 独立获准停止或复核指令
    C->>O: 执行支持的真实订单变更
    C->>O: 重读数量和请求解决状态
    C->>W: 验证物理履约结果
    C->>P: 读取真实退款或剩余义务
    C-->>U: 分别说明请求 订单 仓库和资金
```

## 4. 平台与路径选型矩阵

| 路径 | 适用性 / 集成投入 | 风险与可靠性 | 生态与责任 | 费用及 TCO 单位 |
|---|---|---|---|---|
| Shopify Customer Account 2026-10 request | 顾客原生逐行移除意图 | REQUESTED 非移除；可选请求幂等不等于端到端执行 | 顾客/pre-auth 订单上下文；商户仍决策 | 应用/API/运行、商户复核和请求状态 |
| Shopify Admin 编辑/请求/履约适配器 | 真实订单与仓库协同 | 手动 Resolve 只改请求；commit/readback 和独立 hold 权限 | 商户员工/app scopes，OMS/WMS/3PL | 编辑/履约操作、状态、退款对账和异常 |
| Salesforce Order Management | 已签约 OM，preview/submit 流程 | Allocation 限制；退款值为整单聚合；资金影响依厂商 | OM add-on 与支持 editions；合格服务身份/动作 | 合同 OM/Flow/Agent、集成与财务复核 |
| Gorgias AI Agent 加 Shopify | 客服入口与已核验连接动作 | 整单取消不同于逐行请求；模拟 playground 不等于执行 | AI Agent 订阅与连接 Shopify 应用 | Helpdesk/AI 合同、workflow/API 与升级人工 |

未核验统一 `official_list_price`、处理耗时或节省比例。应按商业状态迁移选择，而非匹配工具名字。

## 5. 指标计划与可视化学习

计划案例：手动解决但订单行未变、部分/全部请求移除、配货发货竞态、重复请求重试、单件意图被映射成整单取消、本次动作之外还有其他可退款。

| 指标 | 值 | 证据类型 |
|---|---|---|
| 正确移除数量 / 意外整单取消 | `null` | `not_measured` |
| 停仓成功、退款成功、P95 | `null` | `not_measured` |
| 统一每取消费用 | 未核验 | 不是 `official_list_price` |
| 生命周期案例与 H5 预算 | 示意 | `synthetic` |

`C_case = 入口/模型 + 请求/订单集成 + 仓库协同 + 资金对账 + 异常`。退款本金与逆向物流另计；请求已解决不等于测得一次取消成功。

[交互 H5](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/study.html) · [SVG](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/architecture.svg) · [七卡](../reports/2026-12-31-commerce-selection/buyer-edit-request-resolution/index.html)。

## 6. 商业上线检查表

- [ ] 绑定原订单、所选行/数量、顾客上下文与同意。
- [ ] 区分 REQUESTED、手动 RESOLVED 和实际移除数量。
- [ ] 使用支持的请求幂等，后续操作身份另管。
- [ ] 不用手动 Resolve 代替订单编辑。
- [ ] 停仓/3PL 协同有独立权限与确认。
- [ ] 配货、履约、数量变化后重读资格。
- [ ] 真实 commit 后核验请求状态，不假设还需重复关闭。
- [ ] 保留 Salesforce preview 符号和整单退款范围。
- [ ] 不把整单客服动作替换逐行意图。
- [ ] 区分模拟 Agent 测试与获准真实后端测试。
- [ ] 重复编辑/退款前先对账原尝试。
- [ ] 订单、实物履约与资金分别报告。

### 官方证据

1. [Shopify 2026-10 requestedOrderEditResolve](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/requestedOrderEditResolve)
2. [Shopify 10 月 1 日买方编辑请求公告](https://shopify.dev/changelog/posts/new-apis-for-buyer-requested-order-edits)
3. [Customer API 2026-10 orderRequestEdit](https://shopify.dev/docs/api/customer/2026-10/mutations/orderRequestEdit)
4. [Salesforce Cancel an Order Item](https://help.salesforce.com/s/articleView?id=om_cancel_order_items.htm&language=en_US&type=5)
5. [Salesforce 取消预览动作](https://help.salesforce.com/s/articleView?id=platform.flow_ref_elements_om_actions_cancel_ois_preview.htm&language=en_US&type=5)
6. [Gorgias 真实动作与测试语义](https://helpcenter.gorgias.com/en-US/allow-ai-agent-to-perform-actions-567325)
7. [Shopify 2026-10 独立 fulfillment hold](https://shopify.dev/docs/api/admin-graphql/2026-10/mutations/fulfillmentOrderHold)

AI 辅助综合。Salesforce 静态抓取为 Loading，已在隔离 headless Edge 读取正文，未使用登录服务。部署行为需商户、仓库和财务负责人核验。
