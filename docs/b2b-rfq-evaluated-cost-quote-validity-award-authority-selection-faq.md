# B2B 询报价：评估到岸成本、报价有效期与采购权限分别取证

[English](b2b-rfq-evaluated-cost-quote-validity-award-authority-selection-faq.en.md) · [研究目录](research/2026-12-22-commercial-agent-selection-index.md) · [七卡就绪报告](../reports/2026-12-22-commerce-selection/rfq-evaluated-validity/index.html)

## ① 摘要：评估排名最好，不等于供应商应收价或当前有效承诺

**可比成本、供应商条款与可执行采购权限分别管理。** Oracle cost factor 区分外部商业成本与买方自设内部评估调整；award date 仅参考，系统不强制。D365 接受报价后按 RFQ purchase type 生成 PO、采购协议或更新请购；甚至 PO `Approved` 也可能没有人工审批工作流而自动出现。低排名或熟悉状态不建立当前、完整授权的供应商承诺。[S1–S7]

**合成场景**：零售企业比较销售包装和办公耗材报价；某单价低，但供货数量、运费责任及交期不同，审批也可能晚于供应商声明的有效期。

本主题研究**保留证据的报价归一与授标门禁**，不重复采购平台排行、拍卖优化或数量/包装资格。未操作 RFQ、供应商联系、订单、消息或付款。`provenance=synthetic`、`independently_reproduced=false`、`measurement_status=not_measured`；商业指标显式为 `null`，不是模型实测 benchmark。

官方正文访问日 **2026-12-23 BJT**。Oracle 资料固定发布标签 **26D**，仍须核租户 rollout、Sourcing/Procurement 许可、BU 权限及 negotiation style。D365 受采购类型、vendor collaboration 和变更管理设置影响。文档不是新GA、合同价格有效性、供应商同意或法律意见。

## ② Q1 / Q2 / Q3：归一已报、已估与获准的内容

### Q1：真正可比的到岸成本应包含什么？

先对齐产品/服务范围、可接受替代品、供应数量、单位、目的地及交付条件。D365 比较指南明确说供应商报价数量可不同于 RFQ；net amount 为报价行价格减折扣，收货日期偏差另列。不能把供不全需求的报价当成完整方案排名。[S2]

要求运费等附加费用与相关付款/折扣条款。每项运费、保险、关税、操作费和不可抵扣税，标为已包含、单列报价、买方估计、不适用或未知；未知不为零。已包交付价的费用不能重复加，税能否抵扣按财务政策。这里是比较控制，不是通用税务/Incoterms意见。[S1]

Oracle external cost factor 可以是固定、每单位或比例；internal factor 是买方评估调整，可正可负，transformed rank 不自动成为应付供应商金额。原报价、外部费用和内部分析假设分别显示。部分/受限回复的 overall rank 不计算，不能把缺排名解释为便宜或免费。[S4][S5]

### Q2：哪个截止日期能证明报价仍有效？

单个工作流日期都不能。D365 vendor collaboration 允许在 RFQ expiration date/time 前保存或recall报价，描述的是提交工作流；Oracle close date 限制供应商portal继续回复，但买方仍可建surrogate response。Oracle award date 明确**仅参考，不强制执行**。不能把这些日期写成供应商保证价格期限。[S2][S6]

从实际提交报价/批准合同证据提取供应商有效期、条件、库存/交付假设和币种条款。建议应用字段 `supplier_quote_valid_until` 要有来源、时区、版本和未决条件；不宣称它是所有厂商原生API字段。没有有效期证据就写未知，通过授权流程澄清，不自设默认天数。

Oracle negotiation 概览支持配置币种和汇率。保存比较汇率、来源/日期与评估币种，独立于供应商开票币种和真实结算FX。归一比较不是锁汇或全包报价保证。授标与释放订单时重新校验准确供应商版本、数量、条款和允许承诺窗口；过期/改范围需授权重新确认/审批，不能自动接受缓存结果。[S7]

### Q3：排名或授标何时变成有权限的采购承诺？

D365 接受结果受purchase type决定：PO、purchase agreement或requisition更新。采购协议不等于每笔未来release order；更新请购不等于已发PO。保留真实生成单据和后续政策。RFQ lowest/highest状态还会聚合不同阶段的行，不能以header最高状态批准全单。[S1]

未开change management的D365 PO可创建即`Approved`，firmed planned PO也可自动批准。因此状态不证明特定人批准此次采购。Confirmation在供应商同意后生成journal，并执行适用会计/预算检查；**pro-forma confirmation只生成报告，不生成journal**。检查实际配置、批准证据、供应商响应和confirmation版本。[S3]

Agent提出比较并标出陈旧/缺失证据；确定性门禁核查委托权限、预算、当前报价、供应商/site、选中行及目标单据。保存唯一业务身份，未知响应先查生成单据再重试；不能重复创建承诺，也不通过未批准路径联系供应商。

## ③ 三幅图：成本决策、架构与授权/订单顺序

图中使用文字逻辑角色，不用自造产品图标。

### 报价与承诺决策树

```mermaid
flowchart TD
    A["合成RFQ比较"] --> B["归一范围、数量、单位和目的地"]
    B --> C{"重要成本与条件均分类？"}
    C -->|否| D["比较不完整，未知不是零"]
    C -->|是| E["供应商应付与内部调整分开"]
    E --> F{"有当前有效期及条款证据？"}
    F -->|无或过期| G["授权澄清或重新确认"]
    F -->|有| H{"预算、权限和目标单据获准？"}
    H -->|否| I["建议不产生约束性承诺"]
    H -->|是| J["唯一业务身份授予准确行"]
    J --> K["读实际PO、协议或请购结果"]
    K --> L["核实后续供应商确认及释放"]
```

### 端到端架构

```mermaid
flowchart LR
    subgraph CP["控制平面"]
        U["采购及财务负责人"] --> A["Agent比较建议"]
        P["批准采购及税务政策"] --> V["授标权限校验"]
        A --> V
    end
    subgraph DP["采购数据平面"]
        Q["版本化供应商报价及附件"] --> N["范围、成本、币种和日期归一"]
        X["有日期的汇率及买方假设"] --> N
        N --> L["原始、可比及评估成本台账"]
        L --> V
        V --> O["唯一获准授标outbox"]
        O --> E["D365或Oracle采购适配器"]
        E --> D["真实采购单据及版本"]
        D --> R["供应商确认及承诺核对"]
        R --> L
    end
```

### 授权、授标与订单顺序

```mermaid
sequenceDiagram
    participant B as 采购人
    participant A as Agent
    participant P as 权限及成本服务
    participant Q as 批准供应商证据
    participant E as 采购适配器
    participant L as 承诺台账
    B->>A: 比较当前RFQ回复
    A->>P: 原报价、成本分类及假设
    P->>Q: 验证报价版本及有效期证据
    Q-->>P: 条款、条件或未决缺口
    alt 缺费用、报价过期或范围变更
        P-->>B: 非约束比较与授权澄清
    else 可比、当前且获准
        B->>P: 授权批准准确授标行
        P->>E: 唯一厂商专属接受动作
        E-->>L: 实际生成单据引用
        L->>E: 读类型、批准及confirmation版本
        E-->>B: 凭证说明PO、协议或请购状态
    end
```

## ④ 比较矩阵：选择单据及解释，不只看价格列

| 路径/单据 | 适配 | 集成 | 风险及前提 | 生态边界 | 成本口径 |
|---|---|---|---|---|---|
| D365 RFQ比较 | ERP报价数量、日期、附加费与选行授标 | 已提交回复、行、偏差、purchase type及结果 | Header聚合；数量可不同；接受并非总是PO | RFQ到采购流程，不是供应商保价 | ERP许可、归一、审核及后续单据 |
| Oracle 26D Sourcing factors | 外部谈判成本加明确内部评估 | 固定/单位/比例、transformed值、币种和style | 内部正负调整非供应商发票；部分排名受限 | 评估模型不同于合同应付及真实到岸发票 | Sourcing范围、配置、集成及假设维护 |
| 供应商有效期证据 | 确认报价窗口与条件 | 提交版本、明确条款、来源/时区和重确认 | RFQ截止/close/award不保证报价有效 | 真实商业报价/合同，不从工作流日期推导 | 澄清、审批及已核实重新定价敞口 |
| 协议/请购输出 | 框架或审批阶段结果 | 准确输出类型、release/请购流程及引用 | 不是已发且获供应商确认PO | 中间采购单据，不证明全部需求已下单 | 协议/请购处理及后续授权release |
| 有政策证据的Confirmed PO | 记录批准承诺及供应商同意 | 配置、准确journal及预算检查 | Auto-Approved非人工批准；pro-forma不是journal | 采购承诺记录；履约/开票仍独立 | 合同货物、费用、运营与例外 |

## ⑤ 成本与收益：报价、经济与评估总额分别保留

[七卡就绪报告](../reports/2026-12-22-commerce-selection/rfq-evaluated-validity/index.html)为合成研究；`conversion_lift_pct=null`、`p95_latency_ms=null`、`payment_success_pct=null`。过期/缺费用用例未执行。

- `Quoted_payable = 报价行对价 - 报价折扣 + 适用外部报价费用 + 适用发票税`，按真实供应商币种及合同。
- `Comparable_economic_cost = 归一报价成本 + 买方承担运费保险关税 + 其他适用不可抵扣成本`，已含费用不重复加；重要未知令结果不完整，不归零。
- `Evaluated_cost = 可比经济成本 + 批准内部调整`。内部风险/物流假设是披露的估计，不是供应商收费或实测损失。
- `C_process = 平台范围 + 集成 + 归一 + FX及条款证据 + 审核 + 重确认 + 对账 + 例外`。
- `B_net = 已核实实现的成本差异 - 增量流程成本 - 已核实损失`；页面显示比较节省不是已实现商业节省。

**官方价目表单列**：未核实/引用任何数值 ERP/Sourcing许可、运费、关税、税、FX或供应商价格。实际合同及适用官方税费另取，和合成用量/评估假设分开。未知费用非零，报价有效期不是产品SLA。

## ⑥ 上线清单与官方来源

- [ ] 排名前匹配范围、供应数量、单位、替代品和目的地。
- [ ] 各成本标已含、报价、估计、不适用或未知。
- [ ] 分离可抵扣税，避免重复加交付价已含费用。
- [ ] 原供应商应付与买方内部调整独立可见。
- [ ] 识别部分回复与缺排名，不发明低总额。
- [ ] 保存比较FX来源/日期，区别开票及结算币种。
- [ ] 分离RFQ提交截止、close、award和报价真实有效期。
- [ ] 取得有来源的有效期及条件，未知保持未知。
- [ ] 授标及release时重核报价版本和范围。
- [ ] 核实采购委托权限、预算、供应商/site和选中行。
- [ ] 检查D365 purchase type及真实PO/协议/请购输出。
- [ ] 不把自动Approved或header最高状态当人工/全行批准。
- [ ] 要求真实供应商同意及confirmation证据，不用pro-forma替代。
- [ ] 未知响应先核对，再重试授标/创建承诺。
- [ ] 规划费用变化、报价过期、部分数量和不同输出；未执行不写通过。

官方一手资料，访问日 **2026-12-23 BJT**：

- **S1** [D365 RFQ概览](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/request-quotations)：附加费、purchase type、接受输出及行聚合状态。
- **S2** [D365录入/比较报价并授标](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/tasks/enter-compare-rfq-bids-award-contracts)：供应数量、净额、交期偏差、recall截止及选行接受。
- **S3** [D365 PO批准/确认](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-order-approval-confirmation)：自动批准、供应商同意、journal和pro-forma。
- **S4** [Oracle 26D negotiation lines](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/negotiation-lines.html)：行范围、cost factor、输出及替代。
- **S5** [Oracle 26D cost factors](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/cost-factors-and-cost-factor-lists.html)：内外部factor、transformed排名及部分回复限制。
- **S6** [Oracle 26D negotiation controls](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/negotiation-controls.html)：供应商close、surrogate回复及仅参考award date。
- **S7** [Oracle 26D supplier negotiations](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/oracle-supplier-negotiations.html)：币种/汇率、BU范围和另行配置合同集成。

AI 辅助原创综合，无源文批量复制或供应商/订单操作。采购、税务及约束性承诺需责任人复核。
