# B2B 应付 Agent：草稿审批、资金扣款、ERP 导出与供应商到账分开

[English](b2b-payables-draft-approval-funding-export-vendor-delivery-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/payables-export-delivery/index.html)

## ① 摘要：ERP 付款可已导出，而供应商仍未收到

**创建权限、支付生命周期与会计导出分别管理。** Ramp 官方 ERP 指南说：合格非卡支付可在客户资金扣款后达到导出条件，此时 bill 仍 `OPEN`；账单及付款可在供应商到账前都导出。Bill Payments 指南另警告 `POST /bills` 创建**自动批准**账单，不同于草稿提交审批。“create bill”或“synced”都不能被当成无副作用草稿或供应商到账证明。[S1–S5]

**合成场景**：零售企业 AP 助手准备常规供应商发票、提交审核并向财务解释银行付款状态。架构既不能跳过公司审批，也不能等晚到的 delivery 标签才记录已经发生的清算账户事件。

本主题聚焦**对外应付创建、资金/导出/到账语义**，不同于前面买方收款后履约及企业卡清算主题。不研究卡项目、数字资产或密码内部机制。未操作bill、供应商银行账户、支付、ERP记录、消息或邮件。

官方正文访问日 **2026-12-23 BJT**；HTML只回页面壳后已读官方纯文本。需核 Bill Pay 启用、scope、实体资金账户、供应商/国家资格和会计提供商合同。独立 Payments API 标 **Beta**，本概念bill流程不依赖它。文档不是新GA或普遍生产许可。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标显式为 `null`，不是模型实测 benchmark。

## ② Q1 / Q2 / Q3：工具合同必须暴露商业副作用

### Q1：为什么 create bill 不等于安全准备草稿？

官方指南说 `POST /bills` 跳过draft，生成 `approval_status=APPROVED`，与支付 `status=OPEN` 分开，并嵌套payment details。政策要求付款前复核时，应创建draft并提交配置审批流。Developer API没有bill-approval endpoint；授权审阅人使用Ramp或具备相应Ramp MCP权限的支持接口。任意模型tool call不能被写成该审批决定。[S1][S2]

执行应付动作前核实体、发票唯一身份、vendor、真实payment account、金额/币种、到期日及PO/receipt匹配。相同PO-line ID只建立关联，不证明三方匹配成功，仍须比对数量、金额、历史bill及receipt。

Ramp 区分有付款账户的 **Bill Pay Vendor**、GL分类用 **Accounting Vendor** 及只读卡 **Merchant**。名称相近或同会计编码不是替换银行账户的权限；在正确实体/connection解析批准收款方/账户引用并存证。这是建议业务控制，不是新增账户验证产品。[S3]

### Q2：哪些日期和状态证明钱动了或供应商收到？

发票due date、支付initiation、请求/估计arrival及真实事件分开。指南说明 `payment_arrival_date` 是请求，不保证送达；非卡bill的 `payment_date` 排发起时间，错过cutoff/不可用日期会顺延。Same-day须账户开通及其他条件；日期字段不是SLA。[S2][S5]

对于合格的**非卡Ramp-managed payment**，funding reconciliation表示钱已离开客户资金账户；`is_payment_sync_ready=true` 可在vendor delivery前出现，而bill仍`OPEN`。`bank_debit_trace_id`只说明扣款已指示，不证明已cleared；`PAYMENT_PROCESSING`跨越多个阶段，不能替代文档readiness predicate。[S4]

Help Center说明ACH可在Ramp扣资金时于connected accounting provider标paid，而在供应商收到时于Ramp标paid。API指南进一步限定：`status=PAID`也包含人工付款/vendor credit，**不是普遍银行到账证明**。须按真实路径和证据解释，不把两系统标签强归一，也不把credit memo当现金。[S4][S5]

### Q3：ERP适配器如何发现并确认导出？

对 **API-managed accounting connection**，先导bill，用`BILL_SYNC`；再导付款，用`BILL_PAYMENT_SYNC`。先真实写ERP再报成功。Payment export是另一会计事件，不是又一笔费用；现金/清算科目和日期按财务政策，readiness字段不规定分录。Direct集成与Universal CSV能力不同，不默认都支持自定义API标同步。[S1][S4]

有意区分字段：`sync_status`为导出历史，`sync_ready=true`选择bill和/或payment候选，`is_payment_sync_ready`描述/筛选payment资格。指南说`sync_ready=false`或不传**不应用反向筛选**；`is_payment_sync_ready=false`却会选非ready。响应`status`对应列表筛选名`payment_status`。添加`payment_status=PAID`会缩小集合并有意延后合格`OPEN`资金扣款导出，不是加强readiness。

候选不是完整历史，也不保证导出成功；部分付款和提供商条件仍要查。`BILL_AND_PAYMENT_SYNCED`可以与`OPEN`并存，vendor delivery监控应在导出队列之外保留。ERP已写但确认响应丢失时，查原外部分录，重试同一支持的ack身份，不重试付款。

创建bill指南没有为`POST /bills`记录`idempotency_key`请求字段，不能发明。未知创建用应用业务唯一性，查询原vendor/invoice/bill证据；accounting-sync ack则确有自己的幂等键及ERP引用。这是不同操作合同。[S2][S4]

## ③ 三幅图：权限/状态决策、架构与授权/订单顺序

使用文字逻辑角色，不用自造服务图标。

### 应付动作和证据决策树

```mermaid
flowchart TD
    A["合成AP指令"] --> B{"准备、支付、导出或解释？"}
    B -->|准备审核| C["创建草稿并提交配置审批"]
    B -->|创建批准应付| D["要求明确权限匹配并核输入"]
    B -->|导出会计| E["分别读取bill和payment条件"]
    B -->|解释付款| F["读取资金及真实到账证据"]
    E --> G{"Bill已导出？"}
    G -->|否| H["唯一写bill，确认BILL_SYNC"]
    G -->|是| I["唯一写合格付款，确认BILL_PAYMENT_SYNC"]
    H --> I
    I --> J["继续独立监测供应商到账"]
    F --> K{"只有扣款或导出证据？"}
    K -->|是| L["不能声称供应商收到"]
    K -->|否| M["按实际路径说明到账状态"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["AP审阅人及财务"] --> A["Agent草稿和状态建议"]
        A --> P["发票、收款方、金额及权限校验"]
    end
    subgraph DP["应付数据平面"]
        P --> D["草稿与批准bill路径分开"]
        D --> R["Ramp Bill Pay生命周期"]
        R --> F["资金和供应商到账证据"]
        R --> Q["Readiness发现"]
        Q --> L["Bill/payment导出台账"]
        L --> O["ERP唯一入账outbox"]
        O --> E["ERP应付及支付/清算分录"]
        E --> K["已核实导出确认"]
        K --> L
        F --> X["到账及例外核对"]
        L --> X
    end
```

### 授权、应付与会计顺序

```mermaid
sequenceDiagram
    participant A as Agent
    participant H as 授权AP审阅人
    participant R as Bill Pay适配器
    participant L as 导出及义务台账
    participant E as ERP
    A->>R: 获准准备并提交草稿
    R-->>H: 配置的审核流程
    H->>R: 通过支持且授权的接口批准
    R-->>L: Bill身份和真实支付生命周期
    R-->>L: 合格资金扣款导出候选
    L->>E: 若尚未导出，唯一写bill
    E-->>L: 核实应付引用
    L->>R: BILL_SYNC确认
    L->>E: 唯一合格付款或清算记录
    E-->>L: 核实付款引用
    L->>R: BILL_PAYMENT_SYNC确认
    Note over R,L: 导出可完成，供应商仍待到账
    R-->>L: 后续真实到账或例外证据
    L-->>A: 分别说明批准、资金、导出和到账
```

## ④ 比较矩阵：选择工作流合同，不共用paid布尔值

| 路径/状态 | 适配 | 集成 | 风险及前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| 草稿创建/提交 | Agent准备需审核发票 | Draft身份、附件、匹配证据和配置审批 | 准备非批准；Developer API无批准endpoint | 审阅决定在授权支持接口 | 提取/集成、审核和修正 |
| POST /bills批准创建 | 上游真有批准应付权限 | 明确实体、vendor/account、发票和嵌套付款 | 自动批准，非无副作用draft；未知创建要核对 | Bill/payment流程，非文档存储 | 适用Bill Pay费、集成及例外 |
| 资金扣款readiness | 到账前记录合格对外资金 | is_payment_sync_ready、bill导出状态和真实路径 | 非通用到账；trace非已cleared；部分付款不同 | 会计资格，不是新支付或银行保证 | 清算对账、现金时点和财务 |
| API-managed bill/payment导出 | 自定义ERP连接 | 先bill、正确sync type、ERP引用和幂等 | 候选非必成功；不重复费用/支付；API/direct/UCSV不同 | 导出可以早于供应商到账 | ERP/许可、集成、ack和对账 |
| Paid/到账解释 | 供应商支持及资金可见 | 按路径的扣款/到账/人工credit证据 | PAID可含人工/credit；估计arrival不是SLA | 金融生命周期不同于ERP标签 | 支持、调查及合同例外成本 |

## ⑤ 成本与收益：公开费率不是合成用量或实测结果

[七卡就绪报告](../reports/2026-12-22-commerce-selection/payables-export-delivery/index.html)为合成研究；`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。草稿/paid/export用例未执行。

**官方价目表单列**：S5列standard ACH **USD 0.59/笔**，**2026-06-01**起生效，对符合条件既有客户有文中三个月宽限；same-day ACH **USD 10/笔**，domestic wire **USD 15/笔**，SWIFT-USD **USD 20/笔**。使用 **Ramp Checking Account**支付时上述合格方法费可豁免。须核当前账户/方法资格及实际合同；这是访问到的公开价目，不是客户报价、普遍免费承诺或实测账单。

- `C_list_methods = 0.59 × 非豁免standard_ACH笔数 + 10 × 非豁免same_day_ACH笔数 + 15 × 非豁免domestic_wire笔数 + 20 × 非豁免SWIFT_USD笔数`，按所引USD价目。笔数未指定，不强制为零；其他适用费用另计。
- `C_total = 实际适用方法费 + 平台集成 + 审批审核 + ERP导出 + 资金到账对账 + 例外`。
- `Unreconciled_funding = 已确认资金扣款 - 按政策应对应的ERP记录`，按支付身份、金额和币种核对，不是通用分录公式。
- `B_net = 已核实节省工作 + 已核实避免重复成本 - 增量成本 - 已核实损失`；未测ROI、到账成功率或模型延迟。

官方价、合成假设和真实发票分开。公开到账估计/cutoff不是本研究实测；失败/退回等未知费不为零。

## ⑥ 上线清单与官方来源

- [ ] 启用Bill Pay，核scope、实体和真实资金账户。
- [ ] 工具合同区分准备草稿与自动批准创建。
- [ ] 保留审阅人权限，不把API创建当审核。
- [ ] 检查发票唯一性、金额、币种、PO/receipt数量及历史bill。
- [ ] 分离Bill Pay Vendor、payment account与Accounting Vendor。
- [ ] 分开due、initiation、requested arrival和actual delivery。
- [ ] Trace ID或processing summary不当cleared证据。
- [ ] 解释PAID前分类managed非卡、人工、credit和卡路径。
- [ ] 先bill后payment，使用独立正确sync type。
- [ ] 理解sync_ready与is_payment_sync_ready的false/省略语义。
- [ ] 有意决定PAID筛选是否应延后OPEN资金扣款导出。
- [ ] 保留ERP引用，核实过账后才ack成功。
- [ ] 未知创建和丢失ack先核对，不重复支付。
- [ ] 在瞬时ready候选集外继续监控供应商到账。
- [ ] 公开价目与真实豁免资格分别应用。
- [ ] 规划部分付款、人工credit、未知创建及先导出后到账；未执行不写通过。

官方一手资料，访问日 **2026-12-23 BJT**：

- **S1** [Ramp官方Bill Pay指南](https://docs.ramp.com/llms-guides/bill-pay.txt)：批准/支付、草稿/批准路径及Beta/API边界。
- **S2** [Ramp官方Bill Payments指南](https://docs.ramp.com/llms-guides/bill-payments.txt)：自动批准、草稿提交、请求日期、匹配和未知创建恢复。
- **S3** [Ramp官方data relationships](https://docs.ramp.com/llms-guides/data-relationships.txt)：Merchant、Bill Pay Vendor、Accounting Vendor及显式关联。
- **S4** [Ramp官方ERP integration指南](https://docs.ramp.com/llms-guides/erp-integrations.txt)：扣款与到账、readiness筛选、导出顺序及ack合同。
- **S5** [Ramp付款方式和时点](https://support.ramp.com/bill-payment-methods-and-timelines/)：资金/会计与供应商收到、公开费率/生效日、豁免和条件估计。

AI 辅助原创综合，无源文批量复制或金融操作。应付权限、收款方修改、会计和客户通信需责任人复核。
