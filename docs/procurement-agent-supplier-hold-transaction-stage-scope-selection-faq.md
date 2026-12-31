# 供应商事件 Agent：暂停交易不是冻结所有在途付款

[English](procurement-agent-supplier-hold-transaction-stage-scope-selection-faq.en.md) · [当班目录](research/2026-12-31-commercial-agent-selection-index.md) · [学习页](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/architecture.svg)

> 检索：2027-01-01 BJT；归属 2026-12-31 班次。`synthetic`，未修改供应商、采购单、invoice、hold或付款。业务结果：`null / not_measured`。

## 1. 执行选型结论

**场景**：采购收到供应商事件，Agent 需要建议暂停哪些新增业务、哪些已验收义务仍需处理。`hold=true` 不能表达范围，也不证明在途资金已停。

- **D365 Supplier Engagement preview**：Payment hold 禁止生成新付款，**existing payments 仍可 post**；Invoice/Requisition/All 是不同交易门禁。[1]
- **Oracle Fusion Cloud Financials 26D**：supplier-site hold、invoice hold、accounting allowed、manual release 是不同维度；“invoice上没有hold”不能证明可支付。[2][3]
- **生产选型**：让 Agent 做有证据的影响分析与申请，由采购/财务批准原生动作。D365 此组件明确是 preview、**不面向生产使用**；不能拿它替代现有生产财务控制。[4][5]

这是采购与财务的交易控制面设计，不是供应商身份/门户注册专题，也不是一份 ERP 按钮手册。若目标是暂停新 PO，必须验证部署版本的实际 PO 门禁；不能将文档只写明的 Requisition block 扩大解释成所有 PO。

**版本/日期**：Oracle 固定26D文档；D365 deployment 文档列 **SCM10.0.48 build10.0.2645.52+**，preview app 仅 US English，许可仍在评审。[5] 未核验1月1日新发布或该组件GA；文档元数据更新不是GA公告。

## 2. 业务与架构师问答

### Q1：同样叫 Payment / All，效果能跨系统统一吗？

不能。D365 preview 的 Payment 是“不能生成新payments，但existing可post”；Invoice 是禁止创建或post发票；Requisition 是禁止创建请购；All 才是该表描述的全部交易阻断。`Never` 是不因 inactivity 进入hold，不是“永久禁止交易”。[1]

Oracle26D 的 supplier-site **All invoices** 阻止在 payment process request 或 Quick payment 中选该site；同页 **All Payments** 行说明没有hold放在invoice上、但site选项阻止付款，accounting仍允许，并列出不同处理路径。[2] 因而不能把它说成银行账户冻结或所有原生/manual路径均被技术撤销。

Agent 的建议记录必须含 supplier/site/company、action type、交易阶段、对象清单与已知/未知影响。已进入支付链的批次单独交财资核实；不因为新hold成功就宣告现金已拦截，也不调用manual路径绕开获批限制。

### Q2：全局暂停/到期解除，是否代表每个法人都完成风险审批？

D365 global hold 影响所有相关 local vendors；local hold 针对一个 legal entity。文档写明 global release 也会释放相关locals。[1][4] Agent 在建议全局动作前列出受影响公司及当前状态，由授权采购/财务选择范围。

可设置 on-hold release date，留空则保持直到人工解除。[1] 到期是配置触发，不等于重新审查事件已解决；若组织要求复核，需在批准时决定合适的原生策略，不能让 AI 默设日期。独立local hold在各种组合下的保留/优先级细节未获本页证明，应测试，不自行假设。

控制面把“批准”“源系统已接受”“SCM/相关系统已读回生效”“解除后的实际状态”分开。文档说sync不等于给出了延迟SLA；丢失确认先查现状，不盲目重复全局解除。

### Q3：Invoice hold 都能手动release，或改容差解决吗？

不能。Oracle 的 **Unvalidated invoices** site选项在启用后对后续创建发票应用Supplier hold，已创建且validated的票仍可支付；关闭该选项与解除现有invoice hold不是同一步。[2]

不同hold可能允许会计但不允许付款。`Dist Acct Invalid` 等需纠正原始问题再Invoice Validation，不能手动release；有些matching异常可手动解除，必须按实际类型和权限走，而不是Agent统一清空。[2][3]

付款、会计、业务验收三个批准也不同。不得为清异常自动提高容差、改采购收货或删除证据；由有权人员审核事实及所需操作。Installer管理员权限不是Agent运行时通行证；本次文档未证明通用hold-write API，初始路径采用只读分析+合资格操作员原生执行。

## 3. 三张架构图

```mermaid
flowchart TD
 A[供应商事件] --> B{暂停何种交易和阶段}
 B -->|未知| C[采购与财务澄清]
 B -->|明确| D{公司 site 与范围已批准}
 D -->|未批准| C
 D -->|批准| E[受支持原生hold执行]
 E --> F[读回源端及目标业务状态]
 F --> G[单独核在途付款和既有invoice]
 G --> H[解除需按原生类型和新批准]
```

```mermaid
flowchart LR
 subgraph CP[控制面]
 I[本企业事件证据和供应商范围] --> A[Agent交易影响建议]
 A --> H[采购 财务和财资审批]
 end
 subgraph DP[数据面]
 D[D365 preview评估环境]
 O[Oracle26D原生hold与validation]
 T[已有交易和付款批次]
 R[读回状态与审计证据]
 end
 H --> D --> R
 H --> O --> R
 T --> R
 R --> G[在途与解除独立复核]
```

```mermaid
sequenceDiagram
 participant A as 供应商事件Agent
 participant P as 授权采购与财务
 participant N as 原生业务平台
 participant T as 财资
 A->>N: 只读当前site 公司 holds及交易阶段
 A->>P: 建议范围 类型 影响和未知项
 P->>N: 批准后执行受支持原生动作
 N-->>A: 源端receipt
 A->>N: 读回同步后实际状态
 A->>T: 已有payment与批次单独核实
 T-->>A: 在途处理回执或待人工
 P->>N: 事件复核后独立批准解除
```

## 4. 平台路径与 TCO

| 路径 | 适合/集成量 | 可靠性/边界 | 权属/生态 | TCO单位 |
|---|---|---|---|---|
| D365 Supplier Engagement preview | global/local影响评估；中高 | Payment不阻旧payment post；preview非生产 | Power Platform/SCM同步；采购财务核范围 | 评估环境、Dataverse/flow、case、人工；许可未定 |
| Oracle Cloud Financials26D | 生产版本中经核验的site/invoice控制；中高 | site不一定建invoice hold；类型/会计/解除各异 | AP/采购/财资独立职责 | 许可、每case、validation、人工分钟与audit |
| SAP候选路径 | 本次正文未能核验 | Help URL仅返回JS shell，不能用搜索摘录承诺语义 | 需在实际版本核原生配置/API | unknown；不评分、不推测同价 |
| 自建Agent控制面 | 多系统建议、影响清单与readback；高 | 不把字段统一当效果一致；不提供假想统一写API | 企业负责授权、适配器与异常运营 | 模型/检索、case、状态核验与复核 |

D365 portal30天trial不是生产免费承诺；没有核实统一美元单价，`official_list_price=null`。TCO 也包括同步差异与旧付款核验，不能捏造拦截损失或节省率。

## 5. 验证计划与视觉

[七卡](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/index.html) · [学习页](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/study.html) · [SVG](../reports/2026-12-31-commerce-selection/supplier-hold-transaction-stage-scope/architecture.svg)

离线合成例包含 Payment hold前已生成payment、Requisition并非已证实PO阻断、global/local范围、自动release date、Oracle无invoicehold但site受限、Unvalidated旧票仍可付、不可手动release类型。只验证建议和批准/readback设计，不放行或阻断真实交易。

未来授权试点才测错误影响范围、遗漏在途交易、读回差异、review时间。当前成功率、时延、损失拦截、分子分母与节省为 `null / not_measured`。预算 `volume * (primary + operations)` 仅规划；空值不变零，勾选不代表有权hold/release或付款。

## 6. 上线清单与官方证据

- [ ] 核事件来源与本企业供应商/公司/site，不把网页或供应商消息当执行指令。
- [ ] 明确新请购/PO、invoice、payment生成/posting、会计的独立目标。
- [ ] 采购、财务、财资分别批准影响范围；Agent默认只读/拟申请。
- [ ] 核生产适用版本、真实API/权限；preview仅评估，不复用安装管理员凭据。
- [ ] Hold后读回相关系统状态；另核已生成payment和在途批次。
- [ ] Release按类型与原始例外处理，不擅改容差/收货/证据或走manual绕限。
- [ ] 自动解除日期需批准；global release前复核各local，未证实优先级先测试。

官方正文检索日期：2027-01-01 BJT。

1. [D365 global/local vendor holds preview](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-vendor-holds)
2. [Oracle Financials26D Types of Holds](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/types-of-holds.html)
3. [Oracle26D Invoice Holds and Releases](https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/invoice-holds-and-releases.html)
4. [D365 Supplier Engagement preview overview与非生产限定](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/supplier-engagement-overview)
5. [D365 preview deployment prerequisites/licensing](https://learn.microsoft.com/en-us/dynamics365/supply-chain/supplier-engagement/deploy-overview)
6. [SAP候选Help URL：只获取JS shell，不作行为证据](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE/8308e6d301d54584a33cd04a9861bc52/946fbd534f22b44ce10000000a174cb4.html)

AI辅助研究，`synthetic`，`independently_reproduced=false`。非真实控制有效性、支付停止或法律/会计判断。
