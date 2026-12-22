# SaaS计费智能体：不同项目周期共享订阅生命周期，但不一定共用发票

[English](saas-mixed-interval-item-period-invoice-failure-domain-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/mixed-interval-lifecycle/index.html)

## ① 结论：年付访问和月度用量可以共享取消及催收影响范围

**合并计费周期前先选订阅的商业失败域。** Stripe flexible billing可在一个订阅放不同周期的recurring项目；项目账期对齐时合并发票，分离时分别开票。但取消覆盖所有项目，dunning也作用于订阅整体，即使失败发票只含其中一项。[S1]

**合成场景：** B2B SaaS销售年费基础访问加月度计量用量。智能体需分别解释各项服务期及发票，并判断合同是否允许共享取消/恢复生命周期；订阅对象少，不证明客户义务更简单。

本题是**混合周期分组及共享生命周期范围**，不是此前合同修订触发日期、通用挽留preview或用量上报。未操作订阅、迁移、发票、付款、取消或权限。

官方正文访问于**2026-12-23 BJT**。Mixed interval要求**flexible billing mode**及文档API基线**2025-06-30.basil或以后**。指南说不能用Checkout Sessions创建，customer portal也不能对此类订阅应用retention coupon。Mode默认值受API版本与Dashboard配置影响；不从版本号推定发布日期、通用GA、SLA或费率。需核真实账户、API/SDK、价格周期、收款路径及合同。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标为`null`。架构就绪研究，不是模型实测benchmark。

## ② Q1 / Q2 / Q3：项目节奏、订阅状态与访问政策分开

### Q1：一个混合周期订阅是否只有一个续费日和一张发票？

不是。应读取各subscription item的`current_period_start`、`current_period_end`及真实发票行服务期。Stripe说明项目直接跟踪自身账期，不能依靠一个共享顶层周期。来源示例/旧集成可能含顶层周期字段，应核实际固定版本schema，而非假定其仍为权威。[S1]

月度用量项目可续期但年度访问项目并未续费，对齐时又可合票。不能因月度发票出现就再次计年度基础费，也不能从月度行结束日期授予完整年度服务。需保留item身份、价格/版本、单位、interval/count、服务期及发票行关系。

周期组合有限制，各项目必须是最短周期的受支持倍数。指南列出支持/不支持组合与等价关系；自然月/年不是随意固定秒数。不能按每月相同天数平均验证，要以供应商支持检查和真实期间为准。

### Q2：把订阅设为下期结束取消，能只停止月度用量吗？

不能。取消subscription或schedule会取消**全部**项目。旧`cancel_at_period_end`默认最早item结束，无法单独表达客户想取消哪项。S1给出`cancel_at`的`min_period_end`、`max_period_end`、`max_billed_until`或明确时间戳；应按批准商业结果选择并读回日期，选日期仍是取消整个订阅，不是仅一个item。[S1]

S3另述flexible customer portal安排取消时使用当时最大item结束日期，之后item账期变动不会自动跟随修改明确cancel_at。不能把portal路径与旧的最早周期标志当等价。客服要展示哪些产品何时停止，不能用“到期”掩盖差别。

删除单个item是另一授权更新，有proration/未开票用量影响。Flexible可能对移除项目生成用量invoice item；schedule转换时点和`proration_behavior`影响开票。须审实际preview、期间用量及结果发票，不能当无害标签清理。只批准某一项目变动，不授权取消整包。[S3]

### Q3：共享催收、迁移和访问政策如何影响选型？

指南说明只有一套dunning；单个item发票支付失败可按配置的取消/unpaid/past-due处理影响整个订阅。不能因为发票分开，就承诺催收也逐项隔离；也不能说第一次失败必然立刻停全部访问，重试设置和当前状态仍重要。[S1]

年度/月度产品若要求独立取消、续费或合同处理，应评估分开订阅并由应用显式协调。这不是自动隔离现金、客户余额、税或收款政策的保证。若分组，服务权限/grace应遵真实合同和权威事件，不能制造续费或静默撤销仍负有义务的服务。

Classic迁移flexible是**单向**，官方说不能迁回。`2025-09-30.clover`及以后API新建默认变flexible；Dashboard默认另配，改默认不会迁移既有订阅。变更集成前显式设置mode并审核行为差异。Mode迁移成功不代表mixed-interval Checkout Session或不支持portal coupon突然可用。[S2][S3]

Trial/resume需看真实item和收款状态。S1记载unchanged anchor加无proration恢复时，部分恢复期间可不计费；重置anchor则可能等待恢复发票。不能只从`active`推定产生新付款或服务边界；这里只研究文档行为，未实际测试。

## ③ 三张图：分组决策、生命周期架构与授权顺序

逻辑角色采用文字标注，不虚构厂商图标。

### 订阅分组决策树

```mermaid
flowchart TD
    A["年度基础加月度用量提案"] --> B{"接受共享取消及dunning？"}
    B -->|否| C["评估分开订阅并显式协调"]
    B -->|是| D{"Flexible、API及周期组合受支持？"}
    D -->|否或未知| H["审核或选受支持替代，不静默迁移"]
    D -->|是| E{"创建和自助路径受支持？"}
    E -->|否| H
    E -->|是| F["保留各item账期及真实发票行"]
    F --> G["Preview准确item或整订阅动作"]
    G --> I["分别核共享生命周期及合同访问"]
    C --> I
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["商业控制平面"]
        C["客户合同及产品生命周期政策"] --> A["智能体分组或变更提案"]
        A --> V["范围、mode、周期及权限验证"]
    end
    subgraph DP["计费与服务数据平面"]
        V --> S["受支持订阅适配器"]
        S --> P["逐item服务期账本"]
        P --> I["真实发票及行账本"]
        I --> R["付款及共享恢复配置状态"]
        S --> L["订阅级取消状态"]
        P --> E["合同感知访问及grace政策"]
        R --> E
        L --> E
        I --> F["财务对账及客户解释"]
        E --> F
    end
```

### 授权、项目账期与共享恢复顺序

```mermaid
sequenceDiagram
    participant H as 商业责任人
    participant A as 智能体
    participant L as 项目义务账本
    participant B as 计费适配器
    participant E as 服务政策
    H->>A: 授权分组及产品具体生命周期意图
    A->>B: 读取mode、item期间、发票与支持路径
    B-->>L: 真实item及subscription事实
    A->>H: 预览范围、日期与共享取消/催收影响
    H->>L: 批准准确受支持动作
    L->>B: 授权item更新或整订阅动作
    B-->>L: 结果及真实发票/item/订阅状态
    B-->>L: 后续具体发票支付或重试结果
    L->>E: 合同范围及权威共享生命周期事实
    E-->>L: 真实访问/grace结果
    L-->>A: 分开解释服务期、发票、恢复与访问
```

## ④ 对照矩阵：分组是生命周期决策，不只是发票排版

| 路径 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本基础 |
|---|---|---|---|---|---|
| 一个flexible混合周期订阅 | 产品明确共享生命周期 | 支持周期、item期间、真实合票/分票 | 一个取消/dunning域；Checkout Sessions不能创建 | 订阅分组，不是独立产品恢复 | Billing、集成、恢复与服务政策 |
| 分开订阅 | 合同需独立取消/续期 | 跨订阅客户/产品/订单协调 | 不自动隔离现金/税/credit；避免重复开通 | 应用显式协调产品包 | 更多对象、流程及对账 |
| Classic订阅 | 既有同周期集成 | 需要时显式classic | 不支持mixed；新对象默认可能变 | 兼容模式，不含flexible专属能力 | 既有适配及迁移规划 |
| Item移除/更新 | 获准单产品变化 | 准确item、preview、用量/proration与读回 | 不是整订阅取消；可产生未开票用量工作 | 项目计费效果，不是任意豁免合同 | 审核、发票修正与支持 |
| Portal/整订阅取消 | 批准停止整包 | 真实路径、明确日期及客户解释 | Portal与旧最早到期不同；coupon有限制 | 全项目生命周期，不是只停月费 | 自助集成及例外支持 |

## ⑤ 成本与收益：发票和项目事件是不同运营用量

[七卡就绪报告](../reports/2026-12-22-commerce-selection/mixed-interval-lifecycle/index.html)保持`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。未执行订阅、催收、迁移或访问案例。

- `C_total = 适用Billing与支付条款 + 项目期间集成 + 发票对账 + 恢复运营 + 合同感知访问 + 迁移支持`。
- `发票量 = 观察窗口实际生成发票`，不是订阅数乘臆造统一续费因子。
- `Access_obligation(item,time) = 合同与当前权威状态`，不是“最新发票paid”或“全部项目在最短周期结束”。
- `B_net = 已验证人工或错误节省 - 增量成本 - 已验证损失`；未实测留存、收款增益、模型延迟或ROI。

**官方价目表单列：** 未验证此分组决策的Billing/支付/实施数字价格。教程金额是示例，不是厂商当前费用或客户报价。合成用量/价格/事件数未指定，缺失成本不为零。

## ⑥ 上线清单与官方来源

- [ ] 明确产品能否共享取消和催收。
- [ ] 核实际mode、API/SDK和支持周期组合。
- [ ] 保留自然周期，不把月粗略换成固定秒。
- [ ] 使用item期间及发票行，不假定共享续期。
- [ ] 支持合票/分票，不重复计年度费用。
- [ ] 核真实创建路径，不假设Checkout支持mixed。
- [ ] 检查portal retention coupon及取消路径限制。
- [ ] 整订阅取消前展示全部产品及准确日期。
- [ ] 区分移除item与取消整subscription/schedule。
- [ ] Preview未开票用量/proration并读回发票。
- [ ] 真实shared retry/unpaid/past-due/cancel测试另行授权。
- [ ] 权限/grace绑定真实合同和权威状态。
- [ ] 单向迁移与新对象默认变动分别审。
- [ ] 不因默认变化就迁移全部既有对象。
- [ ] 核trial/resume期间，不把active当新收款。
- [ ] 保留未知结果和重试身份；此处无真实测试。

官方一手正文，访问于**2026-12-23 BJT**：

- **S1** [Stripe mixed-interval API指南](https://docs.stripe.com/billing/subscriptions/mixed-interval.md?dashboard-or-api=api)：item期间、发票分组、共享取消/dunning、周期验证、trial和限制。
- **S2** [启用flexible billing mode](https://docs.stripe.com/billing/subscriptions/billing-mode)：版本、API/Dashboard默认、单向迁移及既有订阅。
- **S3** [Classic与flexible比较](https://docs.stripe.com/billing/subscriptions/billing-mode/compare)：原扣款proration、用量移除、portal取消及其他集成差异。

AI辅助原创架构综合。计费、合同及服务访问决定须由商业/财务责任人审核。
