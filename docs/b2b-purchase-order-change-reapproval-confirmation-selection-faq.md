# 企业PO变更Agent：内部重审批、供应商确认和当前生效版本怎么衔接？

**语言**：中文 | [English](b2b-purchase-order-change-reapproval-confirmation-selection-faq.en.md)  
**研究班次**：2026-12-21 · Round 27  
[交互H5](../reports/2026-12-21-commerce-selection/po-changes/workbench.html) · [七卡](../reports/2026-12-21-commerce-selection/po-changes/index.html)

## ① 📌 核心选型结论速览

**内部Approved、供应商表示接受、ERP Confirmed和change order已实施不是同一状态。** 零售补货交期/数量/价格变更会影响后续交付承诺、收货与发票；Agent只应在获批范围提出/执行原流程，不拿旧PO批准覆盖新版本。

| 路径 | 优先考虑 | 核心门禁 |
|---|---|---|
| Dynamics365 SCM | 既有采购/供应商collaboration | Request change、重审批规则、供应商响应与实际confirmation journal |
| Oracle Procurement26D | 既有change order流程 | 创建→批准→适用dispatch/ack→implementation再次验证，之后改active |
| SAP S/4HANA flexible workflow | 既有SAP审批配置 | 当前文档对应2025 FPS1；后端Customizing/实际变更触发与接收方分别验 |

没有真实PO/供应商联系/审批/取消/收货/支付操作；节省、交付改善、p95、费用 `not_measured`。

## ② 🎯 业务方与架构师灵魂拷问 Q&A

### Q1：PO已Approved，或供应商门户点了接受，是否可以向客户承诺新交期？

不能只看一处。SCM启用change management的已批PO修改要Request change，回Draft；哪些变更要再批由Re-approval policy决定。原生workflow也可配置自动审批，不要求无意义地把每个低风险动作再给人。[S1]

供应商协作可配置accept后自动confirm，但要调度**Confirm accepted purchase orders from vendor collaboration** batch；否则按适用流程人工confirm。供应商reject可仍留In external review。Pro-forma confirmation只生成报告，不产生confirmation journal。[S1]

实际确认会封存该次journal版本，并在已启用时执行预算/订单检查。因此发给下游可承诺的日期必须对应当前有效原系统版本与供应商约定，不是新邮件或一个“接受”词。

### Q2：Oracle change order已获批，是不是原PO马上已改，所有更改都要供应商重签？

不必然。Oracle26D分creation/approval/dispatch/implementation；implementation还会校验当前有效性，成功才改active document，失效则cancel change order并通知发起者。[S2]

外部change order的supplier acknowledgment是可配置要求，不能把所有内部/外部字段都强制当同一种重签。工作区决定可提议范围，例如buyer合同条款、supplier portal的适用ack场景；“procurement agent”是采购业务角色，不是大模型自动获得的权限。[S2]

原值/新值、发起者、金额变化和条款偏离可供审批。Agent不在无权工作区或借“集成方便”绕过原批准；实际communication/ack/实施历史分别回读。

### Q3：把数量改成零或取消PO，能否一并消除已经收货、开票或付款的责任？

不能。SCM说明已confirmed PO不能删除；可取消适用未registered/received/invoiced的余量。受change management控制的取消也要workflow批准；已发生的收货、发票、资金需其各自合法更正流程。[S1]

不要把不同产品/对象的同名状态混用：本篇SCM PO的Finalized表示财务关闭、不能再改；上一轮BC purchase draft Finalize只是创建unposted document。[S1]

SAP当前采购指南说明flexible workflow用于配置审批，并明确Customizing页面只是overview，具体后端配置要实核。[S3][S4] 本研究不从总览推断每类变更都默认重新审批，也不把SAP采购指南版本与MDG版本混为一谈。

## ③ 🧭 直观可视化图解

按原采购权威选择，不强行用统一status覆盖不同流程。

```mermaid
flowchart TD
    A["零售/B2B PO变更"] --> B{"原采购权威"}
    B --> D["SCM Request change/原重审批"]
    B --> O["Oracle change order/实施"]
    B --> S["SAP实际flexible workflow配置"]
    D --> V["旧/新版本与范围、原收货/开票状态"]
    O --> V
    S --> V
    V --> R["配置允许的自动或人工审批"]
    R --> C["适用供应商确认与实际生效版本"]
    C --> P["更新可支持的下游承诺，不自动退款"]
```

建议、内部授权、供应商协作与履约分层。

```mermaid
flowchart LR
    Intent["采购变更需求"] --> Agent["范围内提案/差异"]
    PO["原PO/版本/收货发票"] --> Agent
    Agent --> Native["原ERP变更工作流"]
    Policy["字段/金额/类别/角色政策"] --> Native
    Native --> Supplier["适用communication/ack"]
    Supplier --> Active["实际confirmation/implementation"]
    Active --> Down["销售/库存/交付承诺重评"]
    Active --> Evidence["原确认版本/历史/错误"]
    Receipt["已发生收货/发票/资金"] --> Separate["独立更正/补偿流程"]
```

提交和批准后仍须确认实际生效结果。

```mermaid
sequenceDiagram
    participant Agent
    participant ERP
    participant Approver
    participant Supplier
    participant Downstream
    Agent->>ERP: 原PO版本/范围内变更提案
    ERP->>Approver: 配置要求的重审批/规则
    Approver-->>ERP: 正确版本与范围批准
    ERP->>Supplier: 适用外部变更与ack要求
    Supplier-->>ERP: 接受/拒绝/新提议
    ERP->>ERP: 当前校验/实际confirm或implement
    alt 未生效或版本/校验不符
        ERP-->>Agent: 明确待处理/失败，不冒充完成
    else 原系统版本生效
        ERP-->>Downstream: 真实新版本与可承诺事实
    end
```

## ④ 📊 平台横向选型矩阵

| 平台/路径 | 场景/生态 | 接入成本 | 关键边界 | TCO |
|---|---|---|---|---|
| SCM | 原Dynamics采购与vendor portal | Change management/policy/roles/确认batch与事件 | Approved/accepted/Confirmed不同；pro-forma无journal | ERP/门户/规则/批处理/例外，未测 |
| Oracle26D | 原采购change order | 工作区/approval/communication/可选ack/implementation | 获批未必已实施；实施前再验证，外部版本归档 | 模块/集成/协作/历史与恢复，未测 |
| SAP已读2025 FPS1 | 原SAP采购flexible workflow | 后端Customizing/任务/接收人、字段变化验收 | 配置总览不是所有change defaults或Cloud版承诺 | ERP/workflow配置/集成/运营，未测 |
| 多ERP协调层 | 统一变更入口与客户承诺 | Provider/object/status/version映射、持久结果核验 | 不替代原审批/供应商义务；未知不发布新承诺 | 工具/状态/事件/对账与人工，未测 |

按预先批准的低风险范围使用原生自动审批；超范围/关键条款/状态未知转适当人，不把模型判断变成自批授权。

## ⑤ 🧪 交付与成本验收、7-Card

```text
计划：已批未confirm/供应商accept但batch未完成/pro-forma
      /已批change实施时失效/内部字段变更/部分收货开票/重复请求/乱序ack
绑定 = provider + object_type + PO + 原版本 + 变更版本 + 批准范围 + 实际生效结果
TCO = ERP/门户/配置 + 原审批/供应商协作 + 事件/状态 + 下游重评/例外恢复
真实交付改善/节省/重复变更率/p95/费用：not_measured
```

逐请求记录未知/失败与原系统结果；未知提交不盲建第二个change order。新的PO交期不是消费者退款或取消客户订单授权，需独立客户/合同与支付流程。

[H5三场景](../reports/2026-12-21-commerce-selection/po-changes/workbench.html)演示Oracle未实施、SCM接受待确认和已发生收货的取消边界；[七卡](../reports/2026-12-21-commerce-selection/po-changes/index.html)为准备度，非采购/资金实测。图标仅表示本轮真实比较的SCM产品。

**当前能力跟踪**：已读SCM详细change/cancel/confirm规则、Oracle26D生命周期及SAP实显2025 FPS1总览/Customizing，不把页面更新或版本日期当本班新发布。

## ⑥ 🛠️ 商业上线风控与架构评审Checklist

- [ ] 原PO、对象类型、版本与批准范围稳定关联。
- [ ] 请求询价/改期与正式change order分开。
- [ ] SCM change management/reapproval policy按组织配置核验。
- [ ] 合法自动审批与必须人审范围明确。
- [ ] Vendor accept、batch结果、实际confirmation分别回读。
- [ ] Pro-forma报告不当confirmation journal。
- [ ] Oracle approval/dispatch/可选ack/implementation分开。
- [ ] 实施时再次失败/取消change order不伪造active新版本。
- [ ] 工作区/采购角色不自动变成LLM权限。
- [ ] SAP版本/后端Customizing/实际字段变更触发逐项验收。
- [ ] 已registered/received/invoiced数量不靠取消抹除。
- [ ] 不同provider/object的同名Finalize等状态不混用。
- [ ] 重复/乱序/未知请求先核原结果，不重复变更。
- [ ] 下游承诺与客户退款/取消需独立事实与授权。
- [ ] 真实供应商联系/变更/批准/收货/资金测试另行批准。

**官方来源，访问于2026-12-22 BJT**

- [S1 SCM批准、确认、变更与取消](https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/purchase-order-approval-confirmation)
- [S2 Oracle26D change order life cycle](https://docs.oracle.com/en/cloud/saas/procurement/26d/oaprc/change-order-life-cycle.html)
- [S3 SAP flexible workflow配置总览](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE_UPA/864aed6a14ab4ef4af3c5c3b4110c6ad/c1acc9fa4c2041be952bb7c1c8f902ae.html?locale=en-US)
- [S4 SAP Customizing总览](https://help.sap.com/docs/SAP_S4HANA_ON-PREMISE_UPA/864aed6a14ab4ef4af3c5c3b4110c6ad/7921e8c7ef4b4722b54b997639a6a0ad.html?locale=en-US)，两页浏览器实读，显示2025 FPS1 (February2026)。

AI辅助架构研究，无真实采购/财务操作；平台配置和商业义务须项目核验。
