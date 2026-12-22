# SaaS服务补偿：发票调整、替代用量额度与现金退款是不同义务

[English](saas-invoice-balance-credit-grant-restoration-refund-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/credit-ledger-destinations/index.html)

## ① 结论：贷项通知单不会补回原用量额度

**先确定补偿去向，再授权服务补偿。** Stripe将客户发票余额、billing credit grant和客户现金余额分开。Credit note调整已定稿发票；`credit_amount`增加的是发票余额，不是用量额度。Refund退回已收付款，完成与否看实际状态。Credit note不恢复已使用grant；符合条件的发票作废则会恢复原grant，但仍受过期规则约束。[S1–S4]

**合成场景：** B2B SaaS客服智能体为错误计费的服务周期提出补偿，该发票部分由用量额度抵扣、部分由银行卡支付。财务决定减免债务、退钱、留未来发票抵扣，还是补发用量额度。一个“给客户credit”的通用工具或单一余额数无法表达这些义务。

本题是**销售方补偿去向与额度恢复核算**，不是此前供应商AP贷项应用、用量上报或零售储值退款主题。未创建或修改客户、额度、发票、付款，也未发送邮件。

官方正文访问于**2026-12-23 BJT**。须核实真实Stripe账户、发票/支付模型、固定API/SDK版本、币种、税务及商业合同。将既有发票余额指定抵扣某张open发票的能力明确为**Public preview**；页面要求写入和读取都用`2026-11-18.preview`，并注明无需账户报名。该版本号不是发布日期、通用GA或其他API适用性的证据。本研究不推定新发布或SLA。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标显式为`null`。这是架构就绪研究，不是模型实测benchmark。

## ② Q1 / Q2 / Q3：把商业结果绑定到自己的账本

### Q1：发票余额、billing credits与现金余额为什么不能混用？

发票余额是面向同币种发票的不可变调整账本，默认在下一张发票定稿时、税额及billing credits之后应用。负调整给予抵扣，正调整增加应收；它不是银行入金账户。Checkout Session启用`invoice_creation`生成的发票不适用该发票余额。[S1]

Credit grant用于通过Meters上报的metered订阅项目，还受币种、生效/到期时间、可用额和价格适用范围约束；在折扣后、税和发票余额前应用。按席位licensed项目、一次性发票项目及旧Usage Records不会因称为“credit”就获得资格。Billing credits不能当礼品卡、储值钱包或替第三方商户支付。[S4]

客户cash balance记录银行转账入金；`customer_balance`支付方式使用的是现金余额，而非发票调整或grant。出资退款的商家Stripe余额又是另一余额。应保留客户/账户/模式/币种及原始对象，不把这些金额汇成一个“可花钱包总额”。

### Q2：如何纠正部分由grant支付的发票，而不重复补偿？

先对真实发票原行preview credit note，核对`pretax_credit_amounts`、货币`total`、原税/折扣处理和历史退款/贷项。Grant归属份额可能降低贷项的货币总额；不能按原行减少总额全退现金后，又补发同一grant份额。[S1–S3]

Credit note先减少剩余债务，本身不记录付款。超过剩余债务的部分是`post_payment_amount`，退款、发票余额和外部调整分配之和必须与之相等。已退款时应关联原refund，不再发第二笔。`out_of_band_amount`仅记录外部调整，不会执行或证明外部银行转账。[S2]

若政策承诺补回用量出资份额，需要**另建替代grant**，显式确定类别、适用价格、生效与到期时间；原grant仍已消耗。仅credit note或refund都不会恢复它。相反，作废符合条件的未收款/open发票会恢复原grant应用；若grant已过期，恢复后立即过期。不能既依赖原额恢复、又意外多发一份。已付款发票不能走未付款作废路径。[S1][S4]

Open发票被credit减至零可变为`paid`，但没有新付款。分别报告发票结清、真实退款完成和grant可用余额。Dashboard贷项指南写open/paid，程序化指南还提到uncollectible；需按具体端点/版本/状态验证，不能推定界面完全等价。待处理中的发票付款可能阻止credit操作。[S2][S3]

### Q3：能把既有发票抵扣指定给某张open发票，再撤销吗？

官方Public preview允许`type=applied_to_invoice`，但目标必须为合格open发票、无pending付款，客户/账户/模式/币种匹配，且既有可用发票抵扣足够。应用请求和发票读取都需文档指定preview版本及支持的SDK。请求中的正整数**消耗**已有credit；省略type反而创建普通调整。Preview读取的已应用余额为负值，不可跨合同照搬正负号。[S1]

每次有意应用都要有持久操作身份。超时用**相同请求、相同key**重试；确实新授权的应用即使发票/金额相同，也要新身份。构造变更请求前重读余额和发票。页面未提供独立unapply API；反向调整不会撤回已应用credit。作废合格发票可恢复已用发票抵扣，但它取消整张发票，绝不是无害回滚按钮。

按关联历史分别核对发票余额、grant、credit note和refund。出现grant恢复交易，不代表到期后仍能消费。官方未承诺为手动应用新增webhook类型，架构不能依赖臆造事件。

## ③ 三张图：去向决策、账本架构与授权顺序

以下是文字标注的逻辑角色，不使用虚构厂商图标。

### 补偿去向与纠正决策树

```mermaid
flowchart TD
    A["已授权SaaS补偿提案"] --> B{"客户预期结果？"}
    B -->|纠正已定稿发票| C["预览原行及grant归属"]
    B -->|未来合格用量| D["明确新增或替代grant"]
    B -->|使用银行入金| E["现金余额支付或退款路径"]
    C --> F{"债务还是付款后货币份额？"}
    F -->|债务| G["Credit note减少剩余应收"]
    F -->|付款后| H["选择退款、发票余额或外部记录"]
    C --> I{"还需恢复已用额度？"}
    I -->|是| D
    I -->|否| J["不虚构grant恢复"]
    H --> K["核实实际去向，避免重复利益"]
    D --> K
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        A["客服智能体提案"] --> F["财务批准结果、金额和范围"]
        F --> V["账户、币种、发票与历史操作验证"]
    end
    subgraph DP["计费数据平面"]
        V --> P["Credit note预览与分配"]
        P --> C["发票及贷项历史"]
        P --> I["发票余额账本"]
        P --> R["退款生命周期"]
        V --> G["单独授权替代grant账本"]
        B["客户银行转账现金余额"] --> X["独立现金对账"]
        C --> L["补偿义务账本"]
        I --> L
        R --> L
        G --> L
        X --> L
        L --> E["ERP与客户解释"]
    end
```

### 授权、贷项与额度恢复顺序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant H as 财务审核人
    participant L as 补偿账本
    participant S as 计费适配器
    A->>H: 提议结果及原发票证据
    H->>L: 授权去向和grant恢复政策
    L->>S: 基于当前状态预览原行贷项
    S-->>L: 货币总额、grant归属与资格
    L->>L: 核验既有退款、grant和精确分配
    L->>S: 按授权货币去向创建credit note
    S-->>L: 贷项与关联交易身份
    opt 单独授权补发用量额度
        L->>S: 按明确范围和期限创建替代grant
        S-->>L: 新grant身份和实际可用额
    end
    L->>S: 分别读取退款、发票余额和grant历史
    S-->>L: 真实完成、处理中或例外证据
    L-->>A: 分别解释义务，不将paid当新现金
```

## ④ 对照矩阵：去向、资格与撤回语义决定选型

| 机制 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本基础 |
|---|---|---|---|---|---|
| Credit note | 不替换原单的已定稿发票纠正 | 原行preview、历史贷项/退款、付款前后拆分 | 减债不是现金；grant归属改变货币总额 | 发票凭证，不是通用储值 | 税务/会计审核及贷项运营 |
| 发票余额调整 | 未来同币种发票抵扣 | 不可变customer balance交易 | 默认下次定稿应用；反向调整不撤销已用额 | 不是现金/grant；Checkout生成发票有排除 | 负债管理及对账 |
| 指定open发票应用 | 消耗既有发票credit抵扣目标 | 写/读preview版本、正负号及操作身份 | 无pending付款、余额足够、无独立unapply | Preview合同，不是通用GA或Dashboard行为 | Preview适配、支持及恢复 |
| 替代billing grant | 恢复明确承诺的未来合格用量 | 单独grant、适用范围、币种、日期和可用额 | Credit note不恢复；已过期恢复额不可用 | Meter订阅项目，不是第三方钱包/席位credit | 实际grant义务、服务消耗及到期运营 |
| Refund/外部调整记录 | 退回已收资金或记录外部返还 | 原payment/refund身份、状态及外部对账 | Pending不是到账；外部记录不是转账；避免重复 | 支付方式和地区规则仍适用 | 真实处理/FX/退款条款及例外 |

## ⑤ 成本与收益：额度出资和货币份额分别保留

[七卡就绪报告](../reports/2026-12-22-commerce-selection/credit-ledger-destinations/index.html)中`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。规划用例未执行。

对**无税/折扣的合成概念案例**，设`L`为原合格行价值、`G`为其已应用grant份额、`X`为授权行减免额。比例示意为`G_restore_candidate = X × G / L`及`Monetary_candidate = X - G_restore_candidate`。它们**不是生产计费公式**：必须用实际preview、舍入、历史贷项和税/折扣规则；未知输入保持未知。

- `post_payment_amount = 新退款 + 关联既有退款 + 发票余额credit + 外部调整记录`，按实际贷项适用项计算。关联refund不是再次付钱。
- `C_total = 适用平台与支付成本 + 集成 + 财务税务审核 + 对账 + 例外 + grant实际增量服务成本`。
- 返还现金、发票credit负债与替代grant义务分别追踪；把名义额直接加进平台费可能重复核算经济成本。
- `B_net = 已验证节省工作与错误成本 - 增量成本 - 已验证损失`；未实测恢复率、模型准确率、延迟或ROI。

**官方价目表单列：** 本题未验证纠正工作流的数字费率。需另取账户/地区/支付方式对应的Invoicing、Billing、支付和退款合同。合成金额不是厂商价格，未知费用不为零。

## ⑥ 上线清单与官方来源

- [ ] 明确选择减债、未来发票credit、替代用量credit或现金返还。
- [ ] 区分发票、grant、客户现金和商家Stripe余额。
- [ ] 绑定客户/账户/模式/币种及原发票/payment身份。
- [ ] 分配货币前preview原行并检查grant归属。
- [ ] 合并考虑历史贷项及直接退款，避免重复补偿。
- [ ] 付款后分配之和等于真实post-payment金额。
- [ ] 将out-of-band视为记录，另核资金证据。
- [ ] 单独批准替代grant范围、类别、生效和到期时间。
- [ ] 区分发票作废恢复原grant与创建替代grant。
- [ ] 到期及并发定稿后核可用额，不只看账本余额。
- [ ] 仅在需要指定open发票抵扣时固定preview写/读和SDK。
- [ ] 保留正负号合同及重试/新操作的持久身份。
- [ ] 不将反向调整或发票作废当无害unapply替代。
- [ ] 如实解释credit结清和pending退款，不声称产生新现金。
- [ ] 核实真实界面/状态/税务资格，并由财务负责审核。

官方一手正文，访问于**2026-12-23 BJT**：

- **S1** [Stripe客户发票余额](https://docs.stripe.com/billing/customer/balance)：独立余额、preview应用、撤回边界及grant/贷项生命周期示例。
- **S2** [创建credit note API](https://docs.stripe.com/api/credit_notes/create)：付款前后分配、关联退款与请求合同。
- **S3** [开具credit note](https://docs.stripe.com/invoicing/dashboard/credit-notes)及[程序化贷项](https://docs.stripe.com/invoicing/integration/programmatic-credit-notes)：原行纠正、pending付款及货币/grant边界。
- **S4** [Stripe billing credits](https://docs.stripe.com/billing/subscriptions/usage-based/billing-credits)：资格、定稿、到期、禁止用途及作废/贷项不同恢复语义。

AI辅助原创综合，未执行财务操作或客户沟通。财务、税务及合同解释需责任人审核。
