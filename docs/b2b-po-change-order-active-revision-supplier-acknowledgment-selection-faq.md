# B2B采购智能体：PO变更提案、已实施版本与供应商确认是不同事实

[English](b2b-po-change-order-active-revision-supplier-acknowledgment-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/po-revision-acknowledgment/index.html)

## ① 结论：编辑change order不会直接替换下游生效PO

**每个动作都绑定真实生效文档和实际确认流程。** Oracle Procurement 26D在变更创建/审批期间保留当前已批准文档，变更过程真正应用新版本前，下游仍以原文档为准。仅内部控制变更不产生供应商可见revision；另有opt-in特性允许正式供应商ack前收货/开票。[S1–S4]

**合成场景：** 企业采购助理为零售办公室用品提议改交付日期或剩余数量，必须解释草稿、内部批准、供应商沟通/回复和实施的区别，不涉及工业维护。

本题是**既有PO版本权限与供应商回复**，不是call-off承诺上限、RFQ授标、服务里程碑或零售改订单补款。未操作PO、change order、ack、消息/邮件、收货、发票或付款。

官方正文访问于**2026-12-23 BJT**。Oracle来源明确为**26D**，提前交付确认行为是**opt-in且仅PO**。D365对照依赖真实change management、workflow及vendor collaboration配置。文档不是新GA/首发、生产启用、供应商法律同意或SLA。

`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标为`null`。仅架构就绪研究，不是模型实测benchmark。

## ② Q1 / Q2 / Q3：显式记录版本与回复来源

### Q1：Oracle提议变化何时成为下游事实？

S1说明，创建/审批期间已批准文档仍是收货、发票、协议sourcing的来源；所需批准、接受及验证完成后才应用新版本。模型生成PDF、提交变更、批准通知或供应商建议，本身都不是已实施revision。

Oracle在implementation时再次验证；若信息不再有效，会取消该change order并通知发起者，而非盲目应用过时输入。应记录原PO/revision、change ID、旧/新值、审批/回复证据及真实实施结果。并发收货、开票或另一版本可影响有效性；先核原生结果，再提新方案或重试未知工作。[S2]

应区分供应商可见的产品/服务、排期、支付条款与内部资金成本中心等控制属性。Oracle仅内部变更不发供应商、不增加外部文档revision，但保留历史。Revision没变不代表没有内部财务变化，也不能用“内部”标签隐藏对外条款变更。[S3]

### Q2：没有ack是否一定阻止收货和开票？

没有通用答案。Oracle的**Allow Delivery on Purchase Orders That Are Pending Supplier Acknowledgment**可在批准/签署后使合格订单Open，不等正式ack即可处理ASN、收货和发票。它改变执行门槛，不证明供应商明确接受每项条款。[S4]

Opt-in切换时点重要：文档说**已在Pending Supplier Acknowledgment中的既有**PO/change order仍须ack才能实施，不能假设开特性就追溯放开。Opt-in后Required Acknowledgment变Yes/No并映射旧选项，新建需确认订单也不能再用此前的同一spreadsheet任务。

**Orders Pending Acknowledgment** infolet对初始订单与后续revision谓词不同：初始单出现正式ack **或** ASN/收货/发票就不再按未确认跟踪；后续revision则看最新版正式ack。Infolet清空不是不可变供应商接受证明，正式确认与运营活动须分开保留。

指南允许买方代表供应商ack，也允许采购人员录线下回复；需保留动作人、渠道、时间及底层供应商证据，应用录出的状态不是独立供应商发言。此opt-in下buyer-managed transportation的ack也不再自动更新promised ship date，应读取真实schedule，不虚构新承诺。[S2][S4]

### Q3：D365确认或取消能按Oracle implementation理解吗？

不能。D365未启用change management时PO创建即可Approved；启用后通常Draft，并走Request change/reapproval规则。Approved不是所有场景下“人工已审”的证明，外部review、确认及workflow都受配置影响。[S5]

D365 pro-forma confirmation只生成报告，不生成确认journal；真实确认存版本并可执行启用的订单/预算检查。供应商拒绝后可仍是external review，但已有拒绝理由/修改建议；不能用“还在external review”推定无回复，也不能把报告当正式确认。

部分交付行在Draft修改原数量受限，文档规定delivery remainder处理；取消仅覆盖合格的未登记/未收货/未开票剩余量，change-managed取消仍需完成workflow。不能删已确认订单、压减已收货/开票义务，或拆单绕reapproval凑模型总额。实际原生控制与责任采购审核决定操作，不是跨厂商状态名称翻译。[S5]

## ③ 三张图：变更权限、版本架构与订单顺序

文字表示逻辑角色，不用虚构产品图标。

### 版本与执行资格决策树

```mermaid
flowchart TD
    A["既有PO变更提案"] --> B["读取真实生效版本与下游活动"]
    B --> C{"仅内部控制属性？"}
    C -->|是| D["原生内部审核及历史，不虚构供应商revision"]
    C -->|否| E["对外变更流程"]
    E --> F{"实际ack特性及切换状态？"}
    F --> G["按真实配置核批准、回复及实施"]
    D --> G
    G --> H{"原生implementation成功？"}
    H -->|否或未知| I["保留真实生效版本，核对或审核"]
    H -->|是| J["读取生效文档与剩余义务"]
    J --> K["分别解释正式接受与执行资格"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["采购控制平面"]
        U["授权申请人及采购人"] --> A["智能体字段差异提案"]
        A --> P["范围、当前版本、workflow及预算政策"]
    end
    subgraph DP["版本化采购数据平面"]
        P --> C["原生变更草稿及审批"]
        C --> S["支持的供应商沟通及回复记录"]
        S --> V["原生实施重新验证"]
        C --> V
        V --> D["真实生效PO与变更历史"]
        D --> R["授权收货及开票资格"]
        R --> L["剩余数量及财务义务"]
        S --> H["正式ack来源"]
        D --> H
        L --> H
        H --> E["真实买方/供应商状态解释"]
    end
```

### 授权、供应商回复及实施顺序

```mermaid
sequenceDiagram
    participant A as 智能体
    participant B as 授权采购人
    participant E as 采购ERP
    participant S as 供应商回复渠道
    A->>E: 读取生效revision、剩余量及特性配置
    E-->>A: 真实文档和下游状态
    A->>B: 旧/新属性及商业范围提案
    B->>E: 授权原生变更流程
    E->>E: 验证并路由内部审批
    opt 真实流程要求对外沟通或ack
        E->>S: 经授权渠道发送批准的拟议条款
        S-->>E: 接受、拒绝或修改提案及来源
    end
    E->>E: 实施时再次验证
    alt 无效或未确定结果
        E-->>B: 真实失败/取消/待办变更，不是新生效条款
    else 原生实施完成
        E-->>B: 生效文档及适用revision/历史
        E-->>A: 执行资格和正式ack事实分别返回
    end
```

## ④ 对照矩阵：按实际配置流程选，不按同名状态

| 路径/证据 | 适配场景 | 集成 | 风险/前提 | 生态边界 | 成本基础 |
|---|---|---|---|---|---|
| Oracle对外变更 | 排期/价格/条款变化 | 原/新值、批准、回复及重验证 | 草稿/批准不是实施；过时变更可取消 | 生效采购文档，不是草稿下游事实 | Workflow、供应商集成与对账 |
| Oracle内部变更 | 仅内部控制/资金 | 原生批准和变更历史 | 外部revision可不增；不得隐藏对外条款 | 内部控制，不是供应商同意 | 内部审核、核算和审计 |
| Oracle ack前交付opt-in | 获准PO无需等正式回复执行 | 真实opt-in、切换状态、PO及ack路径 | 既有pending不同；执行不代表正式接受 | 仅PO特性，不泛化协议 | 配置治理、监测与例外 |
| 供应商/线下/代录ack | 记录真实供应商回复 | 动作人/渠道/时间、原证据和最新版本 | 状态不是独立接受证明；infolet为派生视图 | 商业回复来源，不是出货/付款 | 供应商运营和证据处理 |
| D365变更管理/确认 | 既有D365采购 | Request change、重审、外部review及确认历史 | Pro-forma无journal；部分剩余量受限 | 自身ERP语义，不等Oracle状态 | ERP/workflow、版本审核与恢复 |

## ⑤ 成本与收益：订单变更金额不是已实现节省

[七卡就绪报告](../reports/2026-12-22-commerce-selection/po-revision-acknowledgment/index.html)中`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。没有真实变更/确认测试。

- `拟议差额 = 拟议商业金额 - 当前生效商业金额`，仅限可比币种/范围；它是提案，不是已批准节省或现金。
- `生效差额 = 实际已实施版本差异`，结合原收货/发票及剩余义务对账；内部核算变化不自动改变供应商应收。
- `C_total = 适用ERP条款 + 变更验证 + 审批与供应商回复 + 版本剩余量对账 + 例外支持 + 审计`。
- `B_net = 已验证人工与错误节省 - 增量成本 - 已验证损失`；未实测采购节省、确认耗时、模型准确率或ROI。

**官方价目表单列：** 未验证ERP/变更/沟通数字费率。需另取真实应用、集成及供应商服务合同。合成变更数量/价格/时长未指定，未知不为零。

## ⑥ 上线清单与官方来源

- [ ] 固定实际ERP版本、opt-in及审批/ack配置。
- [ ] 提案前读取生效原PO及下游数量。
- [ ] 保留旧/新字段值和准确change-order身份。
- [ ] 正确分类内部控制与供应商可见变更。
- [ ] 原生应用前，不用草稿条款收货/开票。
- [ ] 批准、沟通、回复和实施证据分开。
- [ ] 核实施重验证失败和未知结果。
- [ ] 外部revision不变时仍保留内部历史。
- [ ] 核opt-in对既有pending及新单不同处理。
- [ ] 分开运营资格与正式供应商ack。
- [ ] 代录/线下ack保留动作人与真实底层证据。
- [ ] 不将infolet消失当供应商接受证书。
- [ ] 查真实promised日期，不推定ack自动改日期。
- [ ] 区分D365 pro-forma报告与确认journal。
- [ ] 尊重已登记/收货/开票量及原生剩余量控制。
- [ ] 不关闭reapproval或伪造回复来完成变更。

官方一手正文，访问于**2026-12-23 BJT**：

- **S1** [Oracle 26D Change Orders](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/change-orders.html)：批准版本保留及下游事实。
- **S2** [变更生命周期](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/change-order-life-cycle.html)：提案、批准、发送、ack来源、重验证与历史。
- **S3** [内部/对外变更](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/Chunk1641134606.html#s20030588)：供应商属性、内部控制及revision行为。
- **S4** [待ack允许交付](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/how-you-allow-delivery-on-purchase-orders-that-are-pending-supplier-acknowledgment.html)：仅PO的opt-in、切换注意、回复路径及infolet谓词。
- **S5** [D365批准及确认PO](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-order-approval-confirmation)：配置、pro-forma/确认、重审及剩余量限制。

AI辅助原创架构综合。真实合同效力与外部沟通由采购/法律/财务责任人判断并批准。
