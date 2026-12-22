# SaaS 合同变更与计费计划：哪个日期和操作真正生效？

[English](saas-contract-amendment-trigger-dates-billing-schedules-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/contract-trigger-schedules/index.html)

## ① 摘要：合同日期字段不一定控制实际计费

**分别管理已批准法律条款、服务生效证据和可执行计费配置。** Dynamics 365 Finance 明确说明，计费计划的 **Contract start date / Contract end date 仅供参考**。Zuora 区分合同生效、服务激活与客户验收触发日期，但订阅级 order action 使用各自动作专属日期。Stripe 计划 `release` 停止后续阶段调度并保留已有订阅，`cancel` 则可能立即取消关联订阅。名称相近的计划操作，商业后果并不相同。[S1–S6]

**合成场景**：企业 SaaS 客户团队同意未来生效的合同变更，但服务验收尚未完成。商业 Agent 需要把批准后的变更落实到正确未来状态，不能提前开始收费、抹掉历史应收，或误终止服务。

本主题研究**日期证据及合同变更到计费计划的映射控制**，不同于降配预览、付款与权益计算。未操作租户、客户、订阅、发票或支付。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业 KPI 均显式为 `null`，不是模型实测 benchmark。

官方正文访问日为 **2026-12-23 BJT**。实际可用性受许可产品、租户功能、费用触发配置和所固定 API 行为限制；Zuora Orders/Orders Harmonization 与旧 Subscribe-and-Amend 分别处理。文档观察不构成新发布、GA 日期或所有套餐资格声明。

## ② Q1 / Q2 / Q3：显式映射权限、日期与生命周期操作

### Q1：哪些日期可以证明应当开始收费？

先取得批准的合同变更版本、法律实体、客户、产品、价格、期限和生效条件。签署文件证明条款达成，不证明所要求的服务激活或验收已经发生；反过来，可编辑计费字段也不构成修改协议的法律权限。集成应保存协议引用，以及每一个业务日期的证据来源。

**D365 Finance** 的合同起止日期仅供参考；计费起止、明细、频率、部分期间分摊及生成发票才是计费流程配置。官方说明生成发票前可改频率，但该计划第一张发票生成后不能再改。不要承诺只改合同日期就执行了变更，也不能覆盖受限频率；不支持的变更交由财务批准的替换或调整流程处理。[S1]

**Zuora** 必填触发日期取决于租户设置与 charge trigger condition。未使用的激活/验收日期可能默认等于其他日期，因此日期相等**不证明独立客户验收**。创建订阅及产品级动作的相关触发日期可以决定费用开始时间；订阅级动作则使用 Term Start Date、Suspend Date、Resume Date、Cancellation Effective Date 或当前期限结束。必须先识别 action type，再映射通用 `effective_date`。[S3]

### Q2：如何避免未来变更被覆盖或错用？

使用应用侧变更记录，保存 `agreement_version`、`operation_kind`、`action_specific_date`、`date_source`、`timezone`、提供商当前状态及预期未来状态。这些是建议的集成字段，不是厂商通用原生 API 参数。保留服务期间和仅日期字段的语义，不要把每份合同日期机械转换成 UTC 零点。

**Stripe** phases 顺序执行，前一阶段结束必须衔接下一阶段开始；修改当前阶段时的 proration 与进入未来阶段的 proration 是两个控制。阶段值能覆盖计划默认值；阶段结束后，属性可能保留，直到后续修改。因此应用变更前须读取完整当前/未来计划，不能认为临时价格或 metadata 自动复原。[S5]

订阅已关联 Stripe schedule 时，官方建议通过 schedule API 修改：直接改订阅并非全部传播，且下一阶段可能覆盖修改。保留 subscription/schedule 关联、无关条目及未来条款。用应用侧版本约束和串行执行，冲突后重读；不要把应用审批/版本检查写成所有厂商原生 compare-and-swap 保证。[S5]

Zuora 同样区分已记录的 order-action 日期与后来订阅触发日期的更新。订单激活后不能任意重写其触发日期；version 1 和尚未出账的限制仍有效。查询实际订阅/动作版本，不把旧订单快照当作当前有效计费真相。[S3]

### Q3：移除计划就代表合同取消或已退现金吗？

**不代表。** Stripe `release` 立即停止后续阶段调度，但保留已有订阅；`cancel` 立即取消已有的活动关联订阅。cancel API 的 `invoice_now` 和 `prorate` 默认均为 `true`，因此未开票用量和分摊可能产生额外计费动作；release 的 `preserve_cancel_date` 也应明确审阅。两者都不替代法律终止批准、贷项政策或已核实的客户退款。[S6][S7]

D365 终止区分 **Bill remaining / Adjust schedule / No adjustment**，以及 credit adjustment、credit note 和 no credit。“Terminate with refund”步骤描述预览、处理及负数计费明细，本身不证明钱已到客户银行。保留金融义务，另行核对真实支付动作。[S2]

**文档歧义须保留**：S2 步骤描述 Adjust schedule 立即把 schedule 设为 Terminated，而字段表描述 line 为 Last billing。可能涉及不同对象层级，但正文没有建立可统一归一化的完整顺序。上线前分别读取 header、line、生成单据和实际租户行为，不发明一个通用 cancelled 布尔值。已有应收、收入递延与服务权限继续走各自批准流程。

## ③ 三幅图：日期决策、系统架构与合同变更顺序

图中使用有文字标签的逻辑角色，不用自造厂商图标。

### 日期与动作决策树

```mermaid
flowchart TD
    A["合成的已批准SaaS合同变更"] --> B{"协议和日期证据完整？"}
    B -->|否| C["暂停并交商业负责人"]
    B -->|是| D{"要改变什么？"}
    D -->|仅合同参考信息| E["记录条款，不推断计费已变"]
    D -->|费用或未来阶段| F["解析charge触发和可执行计划"]
    D -->|期限或终止| G["使用动作专属日期及财务政策"]
    F --> H{"允许修改且版本一致？"}
    H -->|否| I["批准的调整或替换流程"]
    H -->|是| J["执行批准计划并重读状态"]
    G --> K["区分release、cancel、贷项与现金"]
    J --> L["核对计费单据，独立处理权限"]
    K --> L
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["客户及客户负责人"] --> D["已批准协议库"]
        D --> A["Agent提出映射"]
        A --> P["法务、财务及服务审批"]
    end
    subgraph DP["计费数据平面"]
        P --> V["日期、动作与版本校验"]
        E["激活及验收证据"] --> V
        S["提供商当前计划和发票"] --> V
        V --> L["合同变更到执行动作台账"]
        L --> O["串行变更outbox"]
        O --> B["D365、Zuora或Stripe适配器"]
        B --> R["重读与单据核对"]
        R --> L
        R --> F["应收、贷项与收入复核"]
        R --> X["独立批准的服务权限流程"]
    end
```

### 授权与合同到计费顺序

```mermaid
sequenceDiagram
    participant C as 商业负责人
    participant A as Agent
    participant P as 政策和日期校验
    participant B as 计费适配器
    participant L as 变更台账
    participant F as 财务和服务负责人
    C->>A: 已批准变更版本及生效条件
    A->>P: 拟执行动作、日期及来源证据
    P->>B: 读取计划、动作版本和已有发票
    B-->>P: 当前状态及功能限制
    alt 缺少必需验收或变更不支持
        P-->>C: 暂停，补证据或批准调整方案
    else 可执行且获准
        P->>L: 保存唯一批准变更及目标状态
        L->>B: 执行厂商专属操作
        B-->>L: 返回结果和计划引用
        L->>B: 重读实际状态及生成单据
        B-->>F: 计费和贷项证据
        F->>F: 对应收对账，另行批准服务权限动作
    end
```

## ④ 比较矩阵：选择计费模型，不互换日期字段

| 路径 | 适配 | 集成 | 风险与前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| D365 Finance recurring contract billing | ERP 主导计费、开票和递延 | 计费明细、组、计划、发票及终止/贷项选项 | 合同日期仅参考；首票后频率受限；header/line 状态分开 | Finance 许可和配置；ERP 贷项不是银行退款或法律终止 | 许可、配置、集成、财务操作、单据调整 |
| Zuora Orders / Orders Harmonization | 产品/动作级订阅变更 | action type、charge trigger、订阅版本与必需日期 | 默认日期不等于验收；旧 amendment 与 Orders 不混用 | 产品费用日期不同于期限/暂停/取消日期；Revenue 另有会计期间约束 | 合同平台范围、动作集成、会计与例外 |
| Stripe subscription schedules | 顺序的未来价格、数量及配置阶段 | 关联计划、阶段覆盖、proration 和重读 | 直接改订阅可能被覆盖；release/cancel 不同；终票与用量影响 | 计费编排，不是 CLM 签名或验收系统 | 适用 Billing/支付合同、集成、计划变更和收款操作 |
| 协议主导人工例外 | 不支持的追溯变更或验收争议 | 保留协议和有效状态，财务批准调整 | 审核较慢；不静默改历史或提前停服 | 跨系统控制流程，不是新增厂商功能 | 审阅、修正、对账和已核实损失 |

未建立厂商 SLA、法律等价性或通用数值成本优势。

## ⑤ 成本与收益：计划改变的是义务，不只是未来 API 调用

[七卡就绪报告](../reports/2026-12-22-commerce-selection/contract-trigger-schedules/index.html)为合成架构研究。`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。日期冲突与动作重放用例仅规划，未执行。

- `C_total = 许可平台范围 + 集成 + 协议映射 + 变更审核 + 发票贷项调整 + 对账 + 例外处理`。
- `AR_close = 期初应收 + 有效发票 - 已应用贷项 - 已分配收款 - 已批准核销`。取消未来计划不自行删除历史应收。
- `Net_change_obligation = 批准的剩余合同对价 - 先前有效已开票对价 - 批准贷项`，须按实际合同、税务和会计政策评估，不是通用收入确认公式。
- `B_net = 已核实避免的提前收费成本 + 已核实节省人工 - 增量成本 - 已核实损失`。未测节省、延迟、采用率或成功率。

**官方价目表单列**：本轮未核实或引用任何数值许可、Billing、合同变更或支付费率；应按实体、产品和合同取价。官方价格、合成用量和真实账单分别标注，未知费用不为零。合同日期、phase 边界及会计期间不构成处理 SLA。

## ⑥ 上线清单与官方来源

- [ ] 合同变更绑定正确实体、客户、产品和批准协议版本。
- [ ] 分离签署、生效、激活、验收、期限及发票日期。
- [ ] 保留独立验收证据，不信任默认相等日期。
- [ ] 先确定 action type 和 charge trigger，再选择生效日期。
- [ ] 检查仅日期、时区及服务期间边界语义。
- [ ] 规划前读取当前订阅/计划版本及已有发票。
- [ ] 不把 D365 参考合同日期当计费控制。
- [ ] 遵守 D365 首票后频率和租户功能限制。
- [ ] 保留 Stripe 计划关联、阶段覆盖及无关未来条款。
- [ ] 分别审阅当前更新和阶段转换 proration。
- [ ] 显式批准 release/cancel 及最终开票和用量影响。
- [ ] 分读 D365 header/line/单据状态，不自造归一状态。
- [ ] 分别核对贷项、现金退款、应收、递延和服务权限。
- [ ] 规划并发变更、缺验收、跨阶段及未知响应；未执行不写通过。

官方一手资料，访问日 **2026-12-23 BJT**：

- **S1** [D365 Finance 创建计费计划](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/sb-billing-schedules)：参考合同日期、计费控制、续约限制和审计。
- **S2** [D365 Finance 终止计费计划](https://learn.microsoft.com/en-us/dynamics365/finance/accounts-receivable/terminate-billing-schedule)：终止类型、贷项，以及明确保留的 header/line 措辞差异。
- **S3** [Zuora 订单、订阅与变更日期](https://docs.zuora.com/en-us/zuora-billing/subscriptions-and-orders/common-subscription-information/order-subscription-and-amendment-dates)：触发默认值、动作日期和版本限制。
- **S4** [Zuora 通过创建订单修改期限条款](https://docs.zuora.com/en/zuora-billing/subscriptions-and-orders/orders/order-actions-tutorials/updating-terms-and-conditions-of-subscriptions-by-order-creation)：订单式变更上下文；教学例子不是法律验收证据。
- **S5** [Stripe subscription schedules](https://docs.stripe.com/billing/subscriptions/subscription-schedules)：顺序阶段、覆盖、proration 和直接更新关系。
- **S6** [Stripe release schedule](https://docs.stripe.com/api/subscription_schedules/release)：保留已有订阅。
- **S7** [Stripe cancel schedule](https://docs.stripe.com/api/subscription_schedules/cancel)：立即取消关联订阅与终票/proration 选项。

AI 辅助原创综合，无源文批量复制或真实交易。法务、财务和生产决定需责任人复核。
