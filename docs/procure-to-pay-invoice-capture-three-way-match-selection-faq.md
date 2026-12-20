# 企业采购付款 Agent：发票识别、三单匹配与批准选型 FAQ

**语言**：中文 | [English](procure-to-pay-invoice-capture-three-way-match-selection-faq.en.md)  
**当班**：2026-12-20 → 2026-12-21 BJT · Round 22  
[当班目录](research/2026-12-20-commercial-agent-selection-index.md) · [7-Card](../reports/2026-12-20-commerce-selection/invoice-match/index.html)  
**口径**：官方流程 + `synthetic` 办公采购；识别准确率、付款、节省和TCO `not_measured`。

## ① 📌 核心选型结论速览

**识别完成不等于匹配通过，匹配通过也不等于付款已获授权。** 三单指采购订单、验收/收货和供应商发票；服务、预付与两单政策另有合法例外。

- **Dynamics Invoice capture + Finance**：AI Builder负责提取/派生，Finance处理收货匹配、工作流、posting与付款提案；详细automation范围不能由旧演示笼统推导。[S1][S2]
- **SAP Ariba**：把invoice与PO/contract/receipt差异作为reconciliation exceptions处理；当地规则可能不允许short pay。[S3]
- **Odoo19.0**：Should Be Paid=Exception是差异提示，不是硬阻断；字段还能手动修改，需另设权限/支付控制。[S4]
- **Document Intelligence + 自建流程**：提供字段/行项提取，不替代ERP匹配、批准和资金执行。[S5]

**当前能力追踪**：Finance详细指南区分10.0.45/46与10.0.47及之后的导入税额override可用性；available仍需参数配置，不自动启用。本轮不把旧TechTalk roadmap当今夜发布。[S1][S2]

## ② 🎯 业务方与架构师 Q&A

### Q1：OCR置信度高，能否自动付供应商发票？

不能单凭OCR。核验legal entity、供应商主数据、币种、原invoice identity、PO/receipt与税/费用；置信度只描述提取，不是商业批准。发票正文的新收款账户不能自动覆盖已核验主数据。

合成办公采购：PO10件、收货8件、发票10件。在预注册三单与零数量差异政策下，缺口2件需处理；不是模型可以自行补成已收。预付款/服务或其他政策允许例外时，也要有对应批准。

### Q2：既然ERP有matching，会不会天然阻止错误付款？

不能这样假设。Dynamics自动match status有Waiting/Failed/Complete/Not applicable。关闭 **Check Match product receipt status before workflow submission** 后，Failed仍可进入workflow；workflow submission不是approval。[S1]

Dynamics允许根据配置批准posting with discrepancies；没有该批准要求时，处理也可能继续。[S6] Odoo编辑draft bill可触发Exception，但文档明确不阻止编辑、不报错，且Should Be Paid可手改。[S4]

因此在付款服务处校验真实政策、调整权限和批准记录，不只看UI绿色状态，也不无条件取消合法自动化。

### Q3：发现差异就只付已收的8件，是否总是正确？

不一定。SAP官方exception说明指出部分地区要求整张拒绝或全额支付，short pay可能违规。[S3] 系统能改变数量/金额，不等于企业或当地规则允许。

选择供应商更正、等待收货、批准例外或合法部分处理；保留原发票和决策。Dynamics posting simulation只验证，不更新账户；自动付款提案也不等于银行实际付款。[S1][S2] 原支付、发票和调整各自回读，防止重复扣款/记账。

## ③ 🧭 可视化图解

按现有ERP和控制复杂度选择。

```mermaid
flowchart TD
    A["采购发票自动化"] --> B{"主要财务生态"}
    B -->|Dynamics| C["Invoice capture + Finance规则"]
    B -->|SAP采购| D["Ariba reconciliation/批准"]
    B -->|Odoo| E["匹配提示 + 独立支付门禁"]
    B -->|多ERP/定制| F["提取服务 + 确定性匹配"]
    C --> G["匹配、例外批准与资金权限"]
    D --> G
    E --> G
    F --> G
```

提取、业务权威和资金执行分层。

```mermaid
flowchart LR
    I["供应商发票"] --> O["AI提取与人工校正"]
    O --> M["供应商/实体/币种主数据"]
    P["PO/合同"] --> R["确定性匹配服务"]
    G["收货/验收"] --> R
    M --> R
    R --> E["差异与合法处理提案"]
    E --> H["财务/采购批准"]
    H --> B["posting与付款门禁"]
    B --> F["银行/PSP实际资金回读"]
```

匹配失败和批准例外分别记录。

```mermaid
sequenceDiagram
    participant Capture
    participant ERP
    participant Review as 财务/采购
    participant Pay
    Capture->>ERP: 提取字段、原文件引用与置信度
    ERP->>ERP: 验证主数据、PO/receipt与政策
    alt 差异或资料未知
        ERP->>Review: 差异证据与合法选项
        Review-->>ERP: 等待/更正/批准例外
    else 条件匹配
        ERP->>Review: 配置允许的workflow/规则批准
    end
    ERP->>Pay: 原invoice/已获批准范围
    Pay->>Pay: 权限、幂等与实际资金核验
    Pay-->>ERP: 实际支付/失败，不以proposal作到账
```

## ④ 📊 平台矩阵

| 路径 | 场景/生态 | 接入成本 | 风控与版本边界 | TCO |
|---|---|---|---|---|
| Dynamics Invoice capture/Finance | 企业AP | Power Platform、主数据、配置、workflow | Capture/process/pay分层；详细automation不适用所有journal | 许可/提取、ERP、人工与错账；未测 |
| SAP Ariba | 采购/供应商协作 | PO/receipt/contract、exceptions、批准 | Reconciliation差异需决策；short pay有法规限制 | SAP/集成/运营报价，未测 |
| Odoo19.0 | 中型企业采购 | Product bill policy、journal与角色 | Exception不是hard block；字段可手改 | 版本/部署/支付/运营，未测 |
| Azure Document Intelligence | 自定义提取 | 模型/文件、验证与ERP服务 | 提取不是match/approval；API/schema版本核验 | 页计费/hosting/运维，未测当前报价 |
| 专业代码 + 多ERP | 异构合同/策略 | 最大；持久匹配/例外/支付门禁 | 不凭框架自动获取财务权限 | 模型/工具/事件/存储/人工，未测 |

Finance详细automated vendor invoice指南不适用于Invoice journal/register journal；不得把其他capture framework与全部automation规则强等价。[S1]

## ⑤ 🧪 合成业务与成本算例

**合成**：办公用品10件×$100=$1000，实际收货8件；在声明的零数量差异三单政策下，2件/$200对应未验收差异。不是已经节省$200，不自动认定欺诈或强制short pay。

```text
差异 = 发票数量 - 对应已验收数量（同单位、同line/政策）
TCO = 提取/许可 + ERP/集成 + 人工审核 + 失败/调整/支付
每有效批准成本需真实批准数作分母
识别confidence ≠ 业务match ≠ approval ≠ cash
```

[七卡](../reports/2026-12-20-commerce-selection/invoice-match/index.html)只封存合成差异和计划。SAP正文直取本次为页面骨架，相关结论仅采用官方索引，实际配置/法规必须另外核验。[S3]

## ⑥ 🛠️ 上线 Checklist

- [ ] 原发票文件、唯一identity与提取错误可审。
- [ ] 供应商/实体/币种/收款主数据真实核验。
- [ ] 三单、两单、服务和预付政策区分。
- [ ] Receipt/PO同line、单位和版本匹配。
- [ ] Tolerance、workflow与posting override明确定义。
- [ ] UI Exception/Complete不当作付款授权。
- [ ] 手工字段修改和例外有分级权限。
- [ ] Short pay符合合同与当地规则。
- [ ] 导入税额override按版本/配置核验。
- [ ] Simulation、proposal与实际posting/付款分层。
- [ ] 重复invoice/资金事件有幂等与回读。
- [ ] 未测识别/节省/速度不虚构排行榜。

**官方来源（检索于 2026-12-21 BJT）**

- [S1 Vendor automation](https://learn.microsoft.com/dynamics365/finance/accounts-payable/auto-vendr-invc-process)。
- [S2 Invoice capture TechTalk](https://learn.microsoft.com/dynamics365/guidance/techtalks/finance-invoice-capture-ga-features-functionality)，历史GA讲解，不作为今夜发布。
- [S3 Ariba reconciliation](https://help.sap.com/docs/ARIBA_PROCUREMENT/3d7b732e8f5a46f58bc6abe3d5f4dbce) 与 [exception actions](https://help.sap.com/docs/buying-invoicing/reconciling-invoices/invoice-exception-handling-actions?locale=ja-jp)，官方索引证据。
- [S4 Odoo control policies](https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/purchase/manage_deals/control_bills.html)。
- [S5 Invoice extraction](https://learn.microsoft.com/azure/ai-services/document-intelligence/prebuilt/invoice?view=doc-intel-4.0.0)。
- [S6 Finance matching](https://learn.microsoft.com/dynamics365/finance/accounts-payable/three-way-matching-policies)，只采用通用匹配/批准规则，不沿用其工业示例。

**证据置信度中等**：官方源，未部署流程/许可证；AI辅助研究，非实际AP/法律验收。承诺前核验[Azure提取成本](https://azure.microsoft.com/pricing/calculator/)与ERP合同。
